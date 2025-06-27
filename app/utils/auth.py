import base64
import calendar
import json
import logging
import uuid
from datetime import datetime, timedelta

from authlib.jose import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.x509 import Certificate, load_pem_x509_certificate
from fastapi import HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.security.utils import get_authorization_scheme_param

from app.config.settings import settings
from app.utils.files import load_file

logger = logging.getLogger(__name__)


def base64url_decode(input_str: str) -> bytes:
    """Decode base 64

    Args:
        input_str (str): input string

    Returns:
        decoded string
    """
    rem = len(input_str) % 4
    if rem > 0:
        input_str += "=" * (4 - rem)
    return base64.urlsafe_b64decode(input_str)


class Auth:

    def __init__(self):
        self.service = settings.service_name
        self.expiration_days = settings.jwt_expires_days
        self.private_key = load_file(settings.pem_path)

    def generate_jwt(self, intent: str) -> str:
        """Generates a JWT signed with the certificate

        Args:
            intent (str): Token intent

        Returns:
            str: jwt signed
        """
        now = calendar.timegm(datetime.utcnow().timetuple())
        next_year = calendar.timegm(
            (
                datetime.utcnow() + timedelta(days=self.expiration_days)
            ).timetuple()
        )
        uuid_id = str(uuid.uuid4())
        header = {"alg": "ES256", "typ": "JWT", "service": self.service}
        payload = {
            "tokenId": uuid_id,
            "intent": intent,
            "iat": now,
            "exp": next_year,
            "sub": intent,
            "jti": uuid_id,
            "nbf": now,
        }
        token = jwt.encode(header, payload, self.private_key)
        return token.decode()

    @staticmethod
    def validate_token(token: str) -> bool:
        """Validates allowed services and JWT token

        Args:
            token (str): JWT token
        Returns:
            bool: True if token is valid, else False
        """
        service = Auth.get_service_from_jwt(token=token)
        if service not in settings.auth_valid_services:
            logger.error(f"Auth: service {service} not valid")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid service token",
            )

        service_cert = Auth.get_service_cert(service=service)

        try:
            public_key = service_cert.public_key().public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            )
            claims = jwt.decode(token, public_key)
            claims.validate()
        except Exception as e:
            logger.error(
                f"An error occurred validating the jwt claims with error: {e}"
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid service token",
            )
        return True

    @staticmethod
    def get_service_from_jwt(token: str) -> str:
        """
        Get service from JSON Web token header
        NOTE: does not validate JWT

        Args:
            token (str): JWT token

        Returns:
            str: service
        """
        signing_input, _ = token.rsplit(".", 1)
        header_segment, _ = signing_input.split(".", 1)
        header_data = base64url_decode(input_str=header_segment)
        header = json.loads(header_data)
        try:
            return header["service"]
        except KeyError as e:
            logger.error(
                f"An error occurred finding the service in the "
                f"jwt header with error: {e}"
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid service token",
            )

    @staticmethod
    def get_service_cert(service: str) -> Certificate:
        """Load service certificate from file

        Args:
            service (str): service name
        Returns:
            Certificate: Certificate
        """
        cert_path = f"{settings.services_certs}/{service}.crt"
        try:
            cert_data = load_file(cert_path)
            cert = load_pem_x509_certificate(cert_data.encode())
            return cert
        except FileNotFoundError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid service",
            )


class JWTBearer(HTTPBearer):
    def __init__(self, auto_error: bool = True):
        super(JWTBearer, self).__init__(auto_error=auto_error)

    async def __call__(self, request: Request):
        authorization = request.headers.get("X-Service-Token")
        if not authorization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )

        scheme, credentials = get_authorization_scheme_param(authorization)
        credentials = HTTPAuthorizationCredentials(
            scheme=scheme, credentials=credentials
        )

        if credentials:
            if not credentials.scheme == "Bearer":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Invalid authentication scheme.",
                )
            if not Auth.validate_token(token=credentials.credentials):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Invalid token or expired token.",
                )
            return credentials.credentials
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid authorization code.",
            )
