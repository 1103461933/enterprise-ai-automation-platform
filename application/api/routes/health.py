from fastapi import APIRouter, Request

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "enterprise-ai-automation-platform",
    }


@router.get("/ready")
async def readiness(request: Request):
    return {
        "status": "ready",
        "service": "enterprise-ai-automation-platform",
        "correlation_id": request.state.correlation_id,
    }
