from unittest.mock import MagicMock

import pytest
from cryptography.x509 import Certificate
from fastapi import HTTPException
from starlette.requests import Request

from app.config.settings import settings
from app.utils.auth import Auth, JWTBearer


def test_load_certificate(mocker):
    mock_path = mocker.patch("app.utils.auth.load_file")
    mock_path.return_value = "test_private_key"

    auth = Auth()

    assert auth.private_key == "test_private_key"
    mock_path.assert_called_once()


def test_generate_jwt(mocker):
    mock_path = mocker.patch("app.utils.auth.load_file")
    mock_path.return_value = "test_private_key"

    mocker.patch("app.utils.auth.calendar.timegm", return_value=1000)
    mocker.patch("app.utils.auth.uuid.uuid4", return_value="test_uuid")
    mock_encode = mocker.patch("app.utils.auth.jwt.encode")
    mock_encode.return_value = mocker.MagicMock(
        decode=mocker.MagicMock(return_value="test_jwt")
    )

    intent = "test_intent"
    auth = Auth()
    token = auth.generate_jwt(intent)

    assert token == "test_jwt"
    mock_encode.assert_called_once_with(
        {"alg": "ES256", "typ": "JWT", "service": auth.service},
        {
            "tokenId": "test_uuid",
            "intent": "test_intent",
            "iat": 1000,
            "exp": 1000,
            "sub": "test_intent",
            "jti": "test_uuid",
            "nbf": 1000,
        },
        "test_private_key",
    )


def test_validate_token_valid(mocker):
    mocker.patch(
        "app.utils.auth.settings.auth_valid_services", ["test_service"]
    )
    mock_get_service = mocker.patch("app.utils.auth.Auth.get_service_from_jwt")
    mock_get_service.return_value = "test_service"

    mock_get_cert = mocker.patch("app.utils.auth.Auth.get_service_cert")
    mock_cert = MagicMock(spec=Certificate)
    mock_cert.public_key.return_value.public_bytes.return_value = (
        b"test_public_key"
    )
    mock_get_cert.return_value = mock_cert

    mock_decode = mocker.patch("app.utils.auth.jwt.decode")
    mock_claims = MagicMock()
    mock_decode.return_value = mock_claims

    token = "valid_test_token"
    result = Auth.validate_token(token)

    assert result is True
    mock_get_service.assert_called_once_with(token=token)
    mock_get_cert.assert_called_once_with(service="test_service")
    mock_decode.assert_called_once_with(token, b"test_public_key")
    mock_claims.validate.assert_called_once()


def test_validate_token_invalid_service(mocker):
    mock_get_service = mocker.patch("app.utils.auth.Auth.get_service_from_jwt")
    mock_get_service.return_value = "invalid_service"

    mocker.patch(
        "app.utils.auth.settings.auth_valid_services", ["valid_service"]
    )

    token = "invalid_service_token"
    with pytest.raises(HTTPException) as exc:
        Auth.validate_token(token)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid service token"


def test_validate_token_invalid_jwt(mocker):
    mock_get_service = mocker.patch("app.utils.auth.Auth.get_service_from_jwt")
    mock_get_service.return_value = "test_service"

    mock_get_cert = mocker.patch("app.utils.auth.Auth.get_service_cert")
    mock_cert = MagicMock(spec=Certificate)
    mock_cert.public_key.return_value.public_bytes.return_value = (
        b"test_public_key"
    )
    mock_get_cert.return_value = mock_cert

    mock_decode = mocker.patch("app.utils.auth.jwt.decode")
    mock_decode.side_effect = Exception("Invalid JWT")

    token = "invalid_jwt_token"
    with pytest.raises(HTTPException) as exc:
        Auth.validate_token(token)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid service token"


def test_get_service_from_jwt_valid():
    token = (
        "eyJhbGciOiAiRVMyNTYiLCAic2VydmljZSI6ICJ0ZXN0X3NlcnZpY2UifQ=="
        ".eyJkYXRhIjogInRlc3QifQ==.signature"
    )
    service = Auth.get_service_from_jwt(token=token)

    assert service == "test_service"


def test_get_service_from_jwt_invalid():
    token = "eyJhbGciOiAiRVMyNTYifQ==.eyJkYXRhIjogInRlc3QifQ==.signature"

    with pytest.raises(HTTPException) as exc:
        Auth.get_service_from_jwt(token=token)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid service token"


def test_get_service_cert_valid(mocker):
    mock_load_file = mocker.patch("app.utils.auth.load_file")
    mock_load_file.return_value = (
        "-----BEGIN CERTIFICATE-----\n...\n-----END CERTIFICATE-----"
    )

    mock_cert = mocker.patch("app.utils.auth.load_pem_x509_certificate")
    mock_cert.return_value = MagicMock(spec=Certificate)

    service = "test_service"
    cert = Auth.get_service_cert(service=service)

    assert cert == mock_cert.return_value
    mock_load_file.assert_called_once_with(
        f"{settings.services_certs}/{service}.crt"
    )
    mock_cert.assert_called_once()


def test_get_service_cert_invalid(mocker):
    mock_load_file = mocker.patch("app.utils.auth.load_file")
    mock_load_file.side_effect = FileNotFoundError

    service = "invalid_service"
    with pytest.raises(HTTPException) as exc:
        Auth.get_service_cert(service=service)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Invalid service"


@pytest.mark.asyncio
async def test_jwt_bearer_no_authorization_header():
    jwt_bearer = JWTBearer()
    mock_request = MagicMock(spec=Request)
    mock_request.headers = {}

    with pytest.raises(HTTPException) as exc:
        await jwt_bearer.__call__(mock_request)

    assert exc.value.status_code == 401
    assert exc.value.detail == "Not authenticated"


@pytest.mark.asyncio
async def test_jwt_bearer_invalid_scheme(mocker):
    jwt_bearer = JWTBearer()
    mock_request = MagicMock(spec=Request)
    mock_request.headers = {"X-Service-Token": "Basic invalid_token"}

    with pytest.raises(HTTPException) as exc:
        await jwt_bearer.__call__(mock_request)

    assert exc.value.status_code == 403
    assert exc.value.detail == "Invalid authentication scheme."


@pytest.mark.asyncio
async def test_jwt_bearer_invalid_token(mocker):
    mock_validate_token = mocker.patch("app.utils.auth.Auth.validate_token")
    mock_validate_token.return_value = False

    jwt_bearer = JWTBearer()
    mock_request = MagicMock(spec=Request)
    mock_request.headers = {"X-Service-Token": "Bearer invalid_token"}

    with pytest.raises(HTTPException) as exc:
        await jwt_bearer.__call__(mock_request)

    assert exc.value.status_code == 403
    assert exc.value.detail == "Invalid token or expired token."


@pytest.mark.asyncio
async def test_jwt_bearer_valid_token(mocker):
    mock_validate_token = mocker.patch("app.utils.auth.Auth.validate_token")
    mock_validate_token.return_value = True

    jwt_bearer = JWTBearer()
    mock_request = MagicMock(spec=Request)
    mock_request.headers = {"X-Service-Token": "Bearer valid_token"}

    result = await jwt_bearer.__call__(mock_request)

    assert result == "valid_token"
    mock_validate_token.assert_called_once_with(token="valid_token")
