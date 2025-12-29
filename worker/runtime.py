# worker/runtime.py
"""
Manages the main execution loop for the worker service.

Core functions:
- Polling Redis for new jobs.
- Managing local concurrency limits.
- Executing jobs via the backend adapter.
- Storing results and handling failures.

Architectural constraints:
- Worker does NOT do routing.
- Worker does NOT retry jobs.
- Worker does NOT deduplicate.
"""

import time
from concurrent.futures import ThreadPoolExecutor

from worker.observability.metrics import init_metrics
from worker.queue.dequeue import dequeue_job
from queues.redis_client import RedisContainer, job_key, result_key
from worker.backends.base import BaseBackend

from utils.logger import get_logger

logger = get_logger(__name__)


class WorkerRuntime:
    def __init__(
        self,
        worker_id: str,
        queue: str,
        backend: BaseBackend,
        max_concurrency: int = 1,
        poll_timeout: int = 5,
    ):
        """
        Initialize the worker runtime.
        
        Args:
            worker_id (str): Unique identifier (hostname or pod name).
            queue (str): The Redis queue name (priority) to consume from.
            backend (BaseBackend): Backend adapter implementation.
            max_concurrency (int): Maximum active parallel jobs.
            poll_timeout (int): BLPOP timeout in seconds.
        """
        self.worker_id = worker_id
        self.queue = queue
        self.redis_container = RedisContainer()
        self.backend = backend
        self.max_concurrency = max_concurrency
        self.poll_timeout = poll_timeout

        self.executor = ThreadPoolExecutor(max_workers=max_concurrency)
        self._shutdown = False

    def start(self):
        logger.info(
            "Worker %s started | queue=%s | concurrency=%d",
            self.worker_id,
            self.queue,
            self.max_concurrency,
        )
        self.redis_container.init_redis_from_env()
        init_metrics("worker", self.redis_container.get_redis())

        while not self._shutdown:
            try:
                # Do not dequeue if all slots are busy
                if self._active_jobs() >= self.max_concurrency:
                    time.sleep(0.1)
                    continue

                job_id = dequeue_job(self.redis_container, self.queue, timeout=self.poll_timeout)
                if job_id is None:
                    continue

                self.executor.submit(self._process_job, job_id)

            except Exception:
                logger.exception("Worker loop error")
                time.sleep(1)

    def _active_jobs(self) -> int:
        return self.executor._work_queue.qsize()

    def _process_job(self, job_id: str):
        """
        Executes a single job.
        
        Captures execution failures and records them to the job's result key in Redis.
        Note: The worker does NOT re-enqueue failed jobs.
        """
        r = self.redis_container.get_redis()
        job_data = r.hgetall(job_key(job_id))

        if not job_data:
            logger.warning("Job %s not found in Redis", job_id)
            return

        logger.info("Worker %s processing job %s", self.worker_id, job_id)

        try:
            result = self.backend.run(job_data)

            r.set(result_key(job_id), result)
            r.hset(job_key(job_id), "status", "completed")
            logger.info("job completed: %s", job_id, extra={"event": "job_completed",
                                                            "latency": time.time() - float(job_data["created_at"])})

        except Exception as e:
            logger.exception("Job %s failed, exception: %s", job_id, str(e), extra={"event": "job_failed"})

            r.hset(job_key(job_id), mapping={
                "status": "failed",
                "error": str(e),
            })

    def shutdown(self):
        self._shutdown = True
        self.executor.shutdown(wait=True)
        self.redis_container.close_redis()
