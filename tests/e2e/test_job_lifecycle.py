# tests/e2e/test_job_lifecycle.py
import os
import time
import requests
import pytest


BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
POLL_INTERVAL = 1.0
TIMEOUT_SECONDS = 30


@pytest.mark.e2e
def test_job_lifecycle_happy_path():
    """
    End-to-end test:
    - submit job
    - poll until completion
    - verify result
    """

    payload = {
        "prompt": "Hello world",
        "priority": "normal",
        "required_backend_features": ["gpu"],
        "model_id": "test-model-v1",
    }

    # --- Submit job ---
    submit_resp = requests.post(
        f"{BASE_URL}/jobs",
        json=payload,
        timeout=5,
    )

    assert submit_resp.status_code == 200, submit_resp.text

    job_data = submit_resp.json()
    assert "job_id" in job_data, job_data

    job_id = job_data["job_id"]

    # --- Poll for result ---
    deadline = time.time() + TIMEOUT_SECONDS
    last_status = None

    while time.time() < deadline:
        res = requests.get(
            f"{BASE_URL}/jobs/{job_id}/result",
            timeout=5,
        )
        assert res.status_code == 200, res.text

        data = res.json()
        status = data.get("status")
        last_status = status

        if status == "completed":
            result = data.get("result")

            expected = (
                "Echo, got prompt 'Hello world' "
                "for model_id 'test-model-v1'"
            )

            assert result == expected
            return

        elif status in {"pending", "running"}:
            time.sleep(POLL_INTERVAL)
            continue

        else:
            pytest.fail(f"Unexpected job status: {status}")

    pytest.fail(
        f"Job did not complete within {TIMEOUT_SECONDS}s "
        f"(last status={last_status})"
    )
