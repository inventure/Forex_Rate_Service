from fastapi import APIRouter

from app.api.v1.routers import example_router

router = APIRouter(prefix="/v1")
router.include_router(
    example_router.router, prefix="/example", tags=["example"]
)
