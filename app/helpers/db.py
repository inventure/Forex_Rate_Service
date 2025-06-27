from sqlalchemy.ext.asyncio import AsyncSession

from app.db.mysql import AsyncSessionLocal


async def get_mysql_db() -> AsyncSession:
    """Dependency used to get DB async session"""
    async with AsyncSessionLocal() as session:
        yield session
