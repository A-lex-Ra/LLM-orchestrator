
from queues.schemas.job import JobCreate
from abc import ABC, abstractmethod


class RoutingPolicy(ABC):
    @abstractmethod
    def submit(self, job: JobCreate) -> str:
        """
        Determine the appropriate queue for the job.
        
        Args:
            job (JobCreate): The job submission payload.
            
        Returns:
            str: The name of the queue where the job should be scheduled.
        """
