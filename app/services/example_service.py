from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.example_repository import ExampleRepository
from app.services.interfaces.feature_group import FeatureGroup


class ExampleService(FeatureGroup):
    def __init__(self, db: AsyncSession) -> None:
        self.db: AsyncSession = db

    async def make_features(self):
        data = await ExampleRepository.get_all(db=self.db)
        return data
