# utils/otel.py
from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource


def init_metrics(service_name: str):
    exporter = OTLPMetricExporter(endpoint="otel-collector:4317", insecure=True)
    reader = PeriodicExportingMetricReader(exporter)

    provider = MeterProvider(
        metric_readers=[reader],
        resource=Resource.create({"service.name": service_name}),
    )

    metrics.set_meter_provider(provider)
    return metrics.get_meter(service_name)
