import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.example_service import ExampleService


@pytest.mark.anyio
async def test_example_service_get_all(mocker):
    mock_db = mocker.MagicMock(spec=AsyncSession)

    mock_result = mocker.MagicMock()
    mock_result.fetchall.return_value = [("table1",), ("table2",)]
    mock_db.execute.return_value = mock_result

    service = ExampleService(mock_db)
    result = await service.make_features()

    assert result == ["table1", "table2"]
    mock_db.execute.assert_called_once()
