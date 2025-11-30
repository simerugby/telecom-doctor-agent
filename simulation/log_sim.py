import json
import random
from datetime import datetime
from typing import List, Dict

class NetworkSimulator:
    """
    [Context Engineering] This generates the "Scene" for the agents to scan.
    Simulates a Telecom Network emitting noisy telemetry.
    """
    def __init__(self):
        self.routers = ["Edge-Router-01", "Core-Switch-99", "Dist-Router-04", "Firewall-X"]
        self.event_types = ["INFO", "WARNING", "CRITICAL"]
    
    def generate_log(self, chaos_mode: bool = False) -> Dict:
        """Generates a single log entry."""
        timestamp = datetime.now().isoformat()
        
        if chaos_mode:
            # [Level 3 Concept] A complex scenario requiring multi-agent collaboration
            return {
                "timestamp": timestamp,
                "device": "Dist-Router-04",
                "severity": "CRITICAL",
                "event_id": "BGP_FLAP_DETECTED",
                "message": "BGP Neighbor 10.20.30.40 state changed from Established to Idle. Interface Eth0/1 output errors increasing."
            }
            
        # Normal traffic generation
        device = random.choice(self.routers)
        severity = random.choices(self.event_types, weights=[70, 20, 10])[0]
        
        messages = {
            "INFO": "NTP sync successful.",
            "WARNING": "CPU utilization at 65%.",
            "CRITICAL": "Fan failure detected in module 2."
        }
        
        return {
            "timestamp": timestamp,
            "device": device,
            "severity": severity,
            "message": messages[severity]
        }

    def fetch_batch(self, size=5, chaos=False) -> List[Dict]:
        """Returns a batch of logs to simulate polling intervals."""
        return [self.generate_log(chaos_mode=(chaos and i==0)) for i in range(size)]

if __name__ == "__main__":
    sim = NetworkSimulator()
    print(json.dumps(sim.fetch_batch(chaos=True), indent=2))