import os
import uuid
import json
import logging
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field

# [Agent Ops] Structured Logging Configuration
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("TelecomNetworkDoctor")

# [Production Readiness] Environment Toggles
PRODUCTION_MODE = os.getenv("PROD_MODE", "False").lower() == "true" #SET To "True" when deploying to GCP
VERTEX_PROJECT_ID = os.getenv("VERTEX_PROJECT_ID", "YOUR_PROJECT_ID")
VERTEX_LOCATION = os.getenv("VERTEX_LOCATION", "YOUR_REGION")
VERTEX_INDEX_ENDPOINT = os.getenv("VERTEX_INDEX_ENDPOINT", "projects/PROJECT_NUMBER/locations/YOUR_REGION/indexEndpoints/NUMBERS")
DEPLOYED_INDEX_ID = os.getenv("DEPLOYED_INDEX_ID", "telecom_deployed_v1")
MODEL_NAME = os.getenv("MODEL_NAME", "gemini-2.5-flash")

# [Context Engineering] Schema Definition for "Network Incident Memory"
# [cite_start]Reference: "Context Engineering: Sessions, Memory" [cite: 3453]
MEMORY_SCHEMA = {
    "incident_id": str,
    "symptom_signature": str,
    "root_cause": str,
    "successful_remediation_steps": List[str],
    "avoid_strategies": List[str]
}

@dataclass
class IncidentContext:
    """
    [Course Concept: Session Management] 
    The shared state object passed between agents. 
    It acts as the 'Short-Term Memory' ensuring context is preserved across the trajectory.
    """
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4())) # [Agent Ops: Tracing]
    raw_logs: List[Dict] = field(default_factory=list)
    symptoms: str = ""
    root_cause_hypothesis: Optional[str] = None
    remediation_plan: List[str] = field(default_factory=list)
    status: str = "OPEN"
    feedback_loop_count: int = 0 # For Level 4 Self-Correction logic

    def to_json(self):
        return json.dumps(self.__dict__, default=str)