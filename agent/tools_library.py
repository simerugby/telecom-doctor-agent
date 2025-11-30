import logging
import re
from typing import List

logger = logging.getLogger("TelecomNetworkDoctor")

class CommandGuardrail:
    """
    [Course Concept: Security & Guardrails]
    Deterministic Policy Engine to prevent destructive actions.
    """
    
    # [Security] Allowlist: Expanded based on Production Observation
    ALLOWLIST_PATTERNS = [
        # 1. Navigation & Status
        r"^(configure\s+terminal|conf\s+t)$",
        r"^(exit|end|quit|write\s+memory)$",
        r"^show\s+.*",
        r"^ping\s+.*",
        r"^traceroute\s+.*",
        
        # 2. Global Configuration & Reset
        r"^no\s+.*",                       # Allow negation (e.g., "no shutdown")
        r"^clear\s+.*",                    # Allow clearing sessions/counters
        r"^default\s+.*",
        
        # 3. Interface Configuration
        r"^interface\s+.*",
        r"^ip\s+address\s+.*",
        r"^mtu\s+\d+$",
        
        # 4. Routing & BGP
        r"^router\s+bgp\s+.*",
        r"^neighbor\s+.*",                 # Allow ALL neighbor subcommands
        r"^network\s+.*",
        r"^bgp\s+.*",
        
        # 5. Traffic Policing (CoPP) - The specific fix for your scenario
        r"^control-plane.*",               # <--- THIS WAS MISSING
        r"^service-policy\s+.*",
        r"^policy-map\s+.*",
        r"^class-map\s+.*",
        r"^class\s+.*",
        r"^police\s+.*",
        r"^conform-action\s+.*",
        r"^exceed-action\s+.*",
        r"^drop",
        
        # 6. Access Control Lists (ACLs)
        r"^ip\s+access-list\s+.*",
        r"^permit\s+.*",
        r"^deny\s+.*",
        r"^match\s+.*",
        r"^set\s+.*",
        
        # 7. Metadata
        r"^description\s+.*",
        r"^remark\s+.*"
    ]

    # [Security] Blocklist: The "Hard No" list.
    # This protects you even if the Allowlist is broad.
    BLOCKLIST_PATTERNS = [
        r"erase\s+startup-config", 
        r"reload", 
        r"format\s+flash", 
        r"delete\s+flash",
        r"no\s+router\s+bgp" # Prevent deleting the whole routing process
    ]

    @staticmethod
    def validate_plan(commands: List[str]) -> bool:
        for raw_cmd in commands:
            # 1. Sanitize
            cmd = raw_cmd.strip()
            
            # 2. Check Blocklist
            if any(b in cmd for b in CommandGuardrail.BLOCKLIST_PATTERNS):
                logger.critical(f"[Security Breach Attempt] Blocked command: {cmd}")
                return False
            
            # 3. Check Allowlist
            is_allowed = False
            for pattern in CommandGuardrail.ALLOWLIST_PATTERNS:
                # Use IGNORECASE to handle "Interface" vs "interface"
                if re.match(pattern, cmd, re.IGNORECASE):
                    is_allowed = True
                    break
            
            if not is_allowed:
                logger.warning(f"[Security Warning] Unknown command rejected: '{cmd}'")
                return False
        
        return True

# --- Network Investigation Tools ---
class NetworkTools:
    @staticmethod
    def run_traceroute(target: str) -> str:
        logger.info(f"[Tool] Executing: run_traceroute(target='{target}')")
        return f"Traceroute to {target}: 1. 10.0.0.1 (1ms) 2. 10.0.0.254 (2ms) 3. {target} (150ms - HIGH)"

    @staticmethod
    def check_bgp_status(neighbor_ip: str) -> str:
        logger.info(f"[Tool] Executing: check_bgp_status(neighbor='{neighbor_ip}')")
        return "BGP State: Idle (Admin)"