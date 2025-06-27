import logging

from pythonjsonlogger.json import JsonFormatter

from app.config.settings import settings


class CustomJsonFormatter(JsonFormatter):
    def add_fields(self, log_record, record, message_dict):
        super().add_fields(log_record, record, message_dict)

        extra_fields = {
            key: value
            for key, value in record.__dict__.items()
            if key not in log_record and not key.startswith("_")
        }
        if extra_fields:
            log_record["extra"] = extra_fields


def setup_logging():
    json_formatter = settings.log_json_formatter
    log_format = (
        "%(asctime)s %(name)s %(levelname)s "
        "%(lineno)s %(funcName)s %(message)s"
    )

    loggers = ["error", "access", "asgi"]
    console_handler = logging.StreamHandler()
    formatter = (
        CustomJsonFormatter(log_format)
        if json_formatter
        else logging.Formatter(log_format)
    )
    console_handler.setFormatter(formatter)

    for logger_name in loggers:
        logger = logging.getLogger(f"uvicorn.{logger_name}")
        logger.handlers.clear()
        logger.propagate = False
        logger.addHandler(console_handler)

    root_logger = logging.getLogger()
    root_logger.setLevel(settings.log_level)
    root_logger.handlers.clear()
    root_logger.addHandler(console_handler)
