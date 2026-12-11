"""Repair route endpoint integrated with JobStore."""

from fastapi import APIRouter, status

from backend.app.jobs import JobModel, job_store

router = APIRouter(tags=["repair"])


@router.post("/repair", response_model=JobModel, status_code=status.HTTP_202_ACCEPTED)
async def repair_code(payload: dict):
    """Trigger a repair job."""
    job = await job_store.create_job_async(job_type="repair")
    return job
