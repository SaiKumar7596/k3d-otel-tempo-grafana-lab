import time

from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


# Identify our application in the tracing backend.
resource = Resource.create(
    {
        "service.name": "python-demo-api",
        "service.version": "1.0.0",
        "deployment.environment": "k3d-lab",
    }
)

# Create the OpenTelemetry tracing provider.
tracer_provider = TracerProvider(resource=resource)

# Export spans to the local Collector port-forward.
otlp_exporter = OTLPSpanExporter(
    endpoint="http://localhost:4317",
    insecure=True,
)

# Batch spans before sending them to the Collector.
span_processor = BatchSpanProcessor(otlp_exporter)
tracer_provider.add_span_processor(span_processor)

# Register the provider globally.
trace.set_tracer_provider(tracer_provider)

# Create a tracer for our custom application operations.
tracer = trace.get_tracer("python-demo-api")

# Create the FastAPI application.
app = FastAPI(title="OpenTelemetry Demo API")

# Automatically generate spans for incoming HTTP requests.
FastAPIInstrumentor.instrument_app(
    app,
    tracer_provider=tracer_provider,
)


@app.get("/")
def home():
    return {
        "message": "OpenTelemetry Python application is running"
    }


@app.get("/hello")
def hello():
    # Create a custom span inside the HTTP request.
    with tracer.start_as_current_span("hello-business-logic") as span:
        span.set_attribute("operation", "hello")

        time.sleep(0.1)

        return {
            "message": "Hello from the instrumented Python application"
        }


@app.get("/orders/{order_id}")
def get_order(order_id: int):

    # Parent span for the order-processing operation.
    with tracer.start_as_current_span("process-order") as parent_span:
        parent_span.set_attribute("order.id", order_id)

        # Simulate order validation.
        with tracer.start_as_current_span("validate-order") as span:
            span.set_attribute("order.id", order_id)
            time.sleep(0.05)

        # Simulate fetching order details.
        with tracer.start_as_current_span("fetch-order-details") as span:
            span.set_attribute("order.id", order_id)
            time.sleep(0.1)

        return {
            "order_id": order_id,
            "status": "processed",
            "message": "Order processed successfully"
        }


@app.get("/health")
def health():
    return {"status": "healthy"}
