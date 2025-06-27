from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import BaseRepository


class ExampleRepository(BaseRepository):

    @staticmethod
    async def get_all(db: AsyncSession):
        query = text("SELECT table_name FROM information_schema.tables;")
        result = await db.execute(query)
        data = result.fetchall()
        return [item[0] for item in data]
