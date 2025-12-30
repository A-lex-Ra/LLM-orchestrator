# utils/otel.py
import os

from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource


def init_metrics(service_name: str):
    """Initialize OpenTelemetry metrics with configurable OTLP endpoint.

    Reads `OTEL_EXPORTER_OTLP_ENDPOINT` from the environment and falls back to
    the default `otel-collector:4317` used in local docker-compose.
    """
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "otel-collector:4317")

    exporter = OTLPMetricExporter(endpoint=endpoint, insecure=True)
    reader = PeriodicExportingMetricReader(exporter)

    provider = MeterProvider(
        metric_readers=[reader],
        resource=Resource.create({"service.name": service_name}),
    )

    metrics.set_meter_provider(provider)
    return metrics.get_meter(service_name)
