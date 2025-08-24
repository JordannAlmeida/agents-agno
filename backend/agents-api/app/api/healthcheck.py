from fastapi import APIRouter

router = APIRouter()

@router.get("/health", response_model=dict)
def health_check():
    """
    A simple health check endpoint to verify that the service is up and running.
    """
    return {"status": "ok", "message": "Service is healthy"}
