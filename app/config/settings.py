from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "user"
    mysql_password: str = "password"
    mysql_schema: str = "default"
    mysql_pool_size: int = 10
    mysql_max_overflow: int = 20
    mysql_pool_timeout: int = 30
    mysql_pool_recycle: int = 1800

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    country: str
    environment: str
    log_level: str = "INFO"
    service_name: str = "<app-name>"
    app_prefix: str = ""

    pem_path: str = "/datadir/certs/private/<app-name>.pem"
    services_certs: str = "/datadir/certs/services"
    jwt_expires_days: int = 3650

    auth_valid_services: list = [""]
    log_json_formatter: bool = True

    @property
    def async_mysql_url(self):
        return (
            f"mysql+aiomysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}/{self.mysql_schema}"
        )


settings = Settings()
