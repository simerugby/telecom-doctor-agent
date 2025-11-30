import logging
import os
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor
from config import PRODUCTION_MODE

logger = logging.getLogger("TelecomNetworkDoctor")

def setup_telemetry():
    """
    [Agent Quality: Observability]
    Configures OpenTelemetry. 
    PROD: Sends to Cloud Trace ONLY.
    DEV: Prints to Console.
    """
    trace.set_tracer_provider(TracerProvider())
    tracer = trace.get_tracer("TelecomNetworkDoctor")
    
    if PRODUCTION_MODE:
        try:
            from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter
            # [Agent Ops] Export ONLY to Google Cloud Trace API
            cloud_exporter = CloudTraceSpanExporter()
            span_processor = BatchSpanProcessor(cloud_exporter)
            trace.get_tracer_provider().add_span_processor(span_processor)
            logger.info("[Telemetry] 📡 Connected to Google Cloud Trace (Console Output Disabled)")
        except ImportError:
            logger.error("[Telemetry] opentelemetry-exporter-gcp-trace not installed.")
        except Exception as e:
            logger.error(f"[Telemetry] Failed to initialize Cloud Trace: {e}")
    else:
        # [Dev Mode] Print to console
        span_processor = SimpleSpanProcessor(ConsoleSpanExporter())
        trace.get_tracer_provider().add_span_processor(span_processor)
        logger.info("[Telemetry] 🛠️ Simulation Mode: Printing traces to console")
    
    return tracer