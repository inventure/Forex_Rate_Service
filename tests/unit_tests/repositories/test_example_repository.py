import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.example_repository import ExampleRepository


@pytest.mark.anyio
async def test_get_all(mocker):
    mock_db = mocker.MagicMock(spec=AsyncSession)

    mock_result = mocker.MagicMock()
    mock_result.fetchall.return_value = [("table1",), ("table2",)]
    mock_db.execute.return_value = mock_result

    result = await ExampleRepository.get_all(mock_db)

    assert result == ["table1", "table2"]
    mock_db.execute.assert_called_once()
