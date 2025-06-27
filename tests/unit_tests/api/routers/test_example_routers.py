import pytest
from fastapi import status
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.example_service import ExampleService


@pytest.fixture
def mock_example_service(mock_db_session, mocker):
    mock_service = mocker.MagicMock(spec=ExampleService)
    mock_service.make_features.return_value = ["feature1", "feature2"]
    return mock_service


@pytest.mark.anyio
async def test_get_examples(
    async_client: AsyncClient,
    mock_db_session: AsyncSession,
    mock_example_service: ExampleService,
    mocker,
):
    mocker.patch(
        "app.api.v1.routers.example_router.get_mysql_db",
        return_value=mock_db_session,
    )

    mocker.patch(
        "app.api.v1.routers.example_router.ExampleService",
        return_value=mock_example_service,
    )

    response = await async_client.get("api/v1/example")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "status_code": status.HTTP_200_OK,
        "data": ["feature1", "feature2"],
    }
    mock_example_service.make_features.assert_awaited_once()  # type: ignore
