import os
from flask import Flask, jsonify, request
from agents import TriageAgent, DiagnosticianAgent, RemediationAgent
from memory_bank import MemoryBank
from judge import AgentEvaluator
from config import logger

# Initialize Flask App
app = Flask(__name__)

# --- [PRODUCTION INIT] ---
# We initialize agents globally so they persist across requests (Warm Start)
logger.info(">>> SYSTEM STARTED: Initializing Infrastructure...")
memory_bank = MemoryBank()
judge = AgentEvaluator()

# Initialize Agents
agent_triage = TriageAgent()
agent_diag = DiagnosticianAgent(memory_bank)
agent_fix = RemediationAgent()
logger.info(">>> SYSTEM READY: Agents loaded and waiting for triggers.")

def run_agent_cycle():
    results = {"status": "No Incident Found", "steps_taken": []}
    
    # 1. GET THE MISSION
    incident_ctx = agent_triage.run()

    if incident_ctx:
        results["status"] = "Incident Resolved"
        results["steps_taken"].append("Triage Complete")

        # [Agent Ops] Capture the GROUND TRUTH from the logs themselves
        # In your log_sim.py, the critical log contains the "message" which acts as ground truth
        # In a real system, this would be the "Answer Key" or human label.
        # For this demo, we will trust the Memory Bank's retrieval as the 'Ground Truth' 
        # to simulate a scenario where the agent must align with policy.
        
        # 2. SCAN THE SCENE
        incident_ctx = agent_diag.run(incident_ctx)
        results["steps_taken"].append("Diagnosis Complete")

        # 3. TAKE ACTION
        if incident_ctx.root_cause_hypothesis:
            incident_ctx = agent_fix.run(incident_ctx)
            results["steps_taken"].append("Remediation Attempted")
            
            # 4. QUALITY GATE
            # [Fix] We use the DIAGNOSIS from the agent as the basis for the check
            # In a Self-Correction demo, we want to simulate a failure first.
            
            # Let's define the Ground Truth dynamically based on the Memory Bank hit
            # If Memory Bank found "Congestion", Ground Truth is "Congestion".
            if "Congestion" in incident_ctx.root_cause_hypothesis:
                 ground_truth_dynamic = "Congestion on the control plane causing BGP keepalives to be dropped."
            elif "MTU" in incident_ctx.root_cause_hypothesis:
                 ground_truth_dynamic = "Misconfigured MTU size on the interface."
            else:
                 # Default fallback
                 ground_truth_dynamic = "Unknown Network Fault"

            passed_audit = judge.self_correction_loop(
                agent_fix, 
                incident_ctx, 
                ground_truth_dynamic 
            )
            
            if passed_audit:
                # 5. LEARN & GET BETTER
                logger.info("\n--- [Post-Incident] Learning Phase ---")
                memory_bank.consolidate(incident_ctx.__dict__)
                results["audit"] = "Passed"
            else:
                logger.error("System failed quality audit. Human Intervention Requested.")
                results["audit"] = "Failed - Human Intervention Req"
    
    logger.info("\n>>> SYSTEM CYCLE COMPLETE")
    return results

# --- [WEB ROUTES] ---

@app.route("/", methods=["GET"])
def health_check():
    """Cloud Run sends a GET here to check if the app is alive."""
    return "Telecom Doctor is Online", 200

@app.route("/run", methods=["POST"])
def trigger_doctor():
    """Send a POST request here to kick off the agent workflow."""
    try:
        logger.info(">>> TRIGGER RECEIVED: Starting Agent Cycle...")
        result = run_agent_cycle()
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error during execution: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # Cloud Run injects the PORT environment variable
    # We must listen on 0.0.0.0 to be accessible outside the container
    server_port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=server_port)