import numpy as np
import os
from typing import List, Dict
from config import PRODUCTION_MODE, VERTEX_INDEX_ENDPOINT, DEPLOYED_INDEX_ID, logger

if PRODUCTION_MODE:
    from vertexai.language_models import TextEmbeddingModel
    from google.cloud import aiplatform

class MemoryBank:
    def __init__(self):
        # [Context Engineering] The "DocStore" - Canonical Source of Truth
        # Derived from seed_data.py to ensure alignment with Vector Index
        self.doc_store = [
            {
                "incident_id": "INC-1001",
                "symptom_signature": "High latency (200ms+) observed on distribution switch DS-04 interface TenGigE0/1. CRC errors incrementing.",
                "root_cause": "Fiber patch cord bend radius violation causing signal attenuation.",
                "successful_remediation_steps": ["Replaced fiber patch cord", "Verified optical light levels returned to -4dBm"],
                "avoid_strategies": ["Do not ignore CRC errors on fiber links."]
            },
            {
                "incident_id": "INC-1002",
                "symptom_signature": "OSPF Neighbor Adjacency Down between Core-A and Edge-B. State stuck in EXSTART.",
                "root_cause": "MTU Mismatch. Core-A set to 9000 (Jumbo), Edge-B set to 1500.",
                "successful_remediation_steps": ["Standardized MTU to 9000 on Edge-B interface", "Verified OSPF state -> FULL."],
                "avoid_strategies": ["Ensure MTU matches on both sides of the link."]
            },
            {
                "incident_id": "INC-1003",
                "symptom_signature": "BGP Flapping with peer AS 65001. Logs show 'Hold Timer Expired'.",
                "root_cause": "Congestion on the control plane causing BGP keepalives to be dropped.",
                "successful_remediation_steps": ["Applied Control Plane Policing (CoPP) policy"],
                "avoid_strategies": ["Do not increase hold timers without addressing congestion."]
            }
        ]
        
        if PRODUCTION_MODE:
            try:
                logger.info("[Memory] Initializing Production Vertex AI Clients...")
                self.embedding_model = TextEmbeddingModel.from_pretrained("text-embedding-004")
                self.index_endpoint = aiplatform.MatchingEngineIndexEndpoint(
                    index_endpoint_name=VERTEX_INDEX_ENDPOINT
                )
            except Exception as e:
                logger.error(f"[Memory] Failed to initialize Vertex AI: {e}")
                # Fallback to avoid crash loop if creds are missing
                self.index_endpoint = None 

    def _get_embedding(self, text: str) -> List[float]:
        if PRODUCTION_MODE and hasattr(self, 'embedding_model'):
            try:
                embeddings = self.embedding_model.get_embeddings([text])
                return embeddings[0].values
            except Exception as e:
                logger.error(f"[Memory] Embedding failed: {e}")
                return []
        return np.random.rand(768).tolist()

    def query(self, symptom_description: str) -> List[Dict]:
        logger.info(f"[Memory] Vectorizing symptom: '{symptom_description}'")
        query_vector = self._get_embedding(symptom_description)

        if PRODUCTION_MODE and self.index_endpoint:
            try:
                # [Production] Real Vector Search
                # response returns a list of neighbors. We take the first (nearest) neighbor.
                response = self.index_endpoint.find_neighbors(
                    deployed_index_id=DEPLOYED_INDEX_ID,
                    queries=[query_vector],
                    num_neighbors=1
                )
                
                if response and response[0]:
                    # Vertex returns the ID we uploaded (e.g., "INC-1001-c453")
                    scanned_id = response[0][0].id
                    distance = response[0][0].distance
                    logger.info(f"[Memory] Vertex Hit: {scanned_id} (Distance: {distance:.4f})")
                    
                    # [Logic] Extract the Canonical ID ("INC-1001") from the Randomized ID ("INC-1001-c453")
                    # The schema in seed_data.py was f"{item['incident_id']}-{uuid...}"
                    canonical_id = "-".join(scanned_id.split("-")[:2]) # Recombines INC-1001
                    
                    # Fetch full context from DocStore
                    match = next((item for item in self.doc_store if item["incident_id"] == canonical_id), None)
                    if match:
                        return [match]
                    else:
                        logger.warning(f"[Memory] ID {canonical_id} found in Index but missing in DocStore.")
            except Exception as e:
                logger.error(f"[Memory] Vector Search failed: {e}")
        
        # Fallback / Simulation Logic
        # Simple keyword matching for resilience
        results = []
        for record in self.doc_store:
            if any(w.lower() in record['symptom_signature'].lower() for w in symptom_description.split()):
                results.append(record)
        return results

    def consolidate(self, incident_context: Dict):
        logger.info(f"[Memory] Consolidating INC-{incident_context.get('id')} into Knowledge Base.")
        new_memory = {
            "incident_id": f"INC-{incident_context.get('id')}",
            "symptom_signature": incident_context.get('symptoms'),
            "root_cause": incident_context.get('root_cause_hypothesis'),
            "successful_remediation_steps": incident_context.get('remediation_plan'),
            "avoid_strategies": []
        }
        self.doc_store.append(new_memory)