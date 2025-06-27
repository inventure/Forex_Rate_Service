import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from app import __version__
from app.api import health_check
from app.api.v1 import api
from app.config.settings import settings
from app.utils.logger import setup_logging

if settings.enable_otel:
    provider = TracerProvider()
    trace.set_tracer_provider(provider)
    otlp_exporter = OTLPSpanExporter()
    span_processor = BatchSpanProcessor(otlp_exporter)
    provider.add_span_processor(span_processor)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logging.getLogger(__name__).info("Starting")
    yield

PRODUCTION = "prod"

app = FastAPI(
    title="Example",
    description="Example",
    version=__version__,
    lifespan=lifespan,
    root_path=f"{settings.app_prefix}/",
    docs_url="/docs" if settings.environment != PRODUCTION else None
)

app.include_router(health_check.router)
app.include_router(api.router, prefix="/api")

FastAPIInstrumentor.instrument_app(app)
