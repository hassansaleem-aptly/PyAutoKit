"""Health check router."""
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str = "2.0.0"
    modules: list[str] = ["email", "pdf", "social", "notion", "scheduler"]


@router.get("", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Service health probe — use for Kubernetes liveness checks."""
    return HealthResponse()
