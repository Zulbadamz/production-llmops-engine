import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
provider=TracerProvider()
provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter() if os.getenv('OTEL_EXPORTER_OTLP_TRACES_ENDPOINT') else ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
tracer=trace.get_tracer('llmops')
