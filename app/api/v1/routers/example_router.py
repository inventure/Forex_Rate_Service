from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from app.helpers.db import get_mysql_db
from app.schemas.example_schemas import ExampleResponseSchema
from app.services.example_service import ExampleService

router = APIRouter()


@router.get("", response_model=ExampleResponseSchema)
async def get_examples(db: AsyncSession = Depends(get_mysql_db)):
    service = ExampleService(db)
    data = await service.make_features()
    return ExampleResponseSchema(
        status_code=status.HTTP_200_OK,
        data=data,
    )
