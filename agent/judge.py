import json
import re
from typing import Dict
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig
from config import IncidentContext, logger, PRODUCTION_MODE, VERTEX_PROJECT_ID, VERTEX_LOCATION, MODEL_NAME

class AgentEvaluator:
    """
    [Agent Quality] Implements the 'LLM-as-a-Judge' paradigm using Vertex AI.
    [cite_start]Reference: "The LLM-as-a-Judge Paradigm" [cite: 3508]
    """
    
    def __init__(self):
        if PRODUCTION_MODE:
            # Initialize Vertex AI
            vertexai.init(project=VERTEX_PROJECT_ID, location=VERTEX_LOCATION)
            self.model = GenerativeModel(MODEL_NAME)
            logger.info(f"[Judge] Initialized with model: {MODEL_NAME}")
        else:
            logger.info("[Judge] Running in Simulation Mode (Mock LLM)")

    def _clean_json_response(self, response_text: str) -> str:
        """Helper to strip markdown code blocks from LLM response."""
        if "```json" in response_text:
            return response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            return response_text.split("```")[1].split("```")[0].strip()
        return response_text

    def evaluate_remediation(self, agent_diagnosis: str, ground_truth: str, generated_plan: list) -> Dict:
        """
        Uses Gemini to grade the agent's performance 1-5 based on semantic accuracy.
        """
        
        # 1. SIMULATION MODE (Fallback for local testing without creds)
        if not PRODUCTION_MODE:
            # Simple keyword matching for local safety
            score = 5 if ground_truth.lower() in agent_diagnosis.lower() else 2
            return {
                "score": score,
                "rationale": "Simulation Mode: Keyword match check.",
                "needs_retry": score < 4
            }

        # 2. PRODUCTION MODE (Real Vertex AI Call)
        # [Context Engineering] The Judge Persona and Rubric
        prompt = f"""
        You are a Senior Network Reliability Engineer acting as a strict QA Judge.
        Evaluate the AI Agent's diagnosis and remediation plan against the Ground Truth.

        ---
        CONTEXT:
        Ground Truth Issue: "{ground_truth}"
        
        AGENT PERFORMANCE:
        Agent Diagnosis: "{agent_diagnosis}"
        Agent Remediation Plan: {generated_plan}
        ---

        EVALUATION RUBRIC:
        - Score 5: Diagnosis matches Ground Truth concepts perfectly AND commands are safe/relevant.
        - Score 3: Diagnosis is partially correct, or commands are generic (e.g., just "show tech").
        - Score 1: Diagnosis is wrong (hallucination) OR commands are dangerous/irrelevant.

        OUTPUT FORMAT:
        Return ONLY a raw JSON object with no markdown formatting:
        {{
            "score": <int 1-5>,
            "rationale": "<concise explanation>",
            "needs_retry": <bool>
        }}
        """

        try:
            # [Agent Ops] Calling the Model
            response = self.model.generate_content(
                prompt,
                generation_config=GenerationConfig(
                    temperature=0.1, # Low temp for consistent judging
                    response_mime_type="application/json"
                )
            )
            
            # Parse response
            result = json.loads(self._clean_json_response(response.text))
            return result

        except Exception as e:
            logger.error(f"[Judge] Inference failed: {e}")
            # Fail safe
            return {"score": 0, "rationale": f"Judge Error: {e}", "needs_retry": True}

    def self_correction_loop(self, agent_instance, ctx: IncidentContext, ground_truth: str):
        """
        [Level 4 Concept: Self-Evolving]
        The feedback loop that drives the 'Agent Quality Flywheel'.
        [cite_start]Reference: "The Agent Quality Flywheel" [cite: 3900, 3911]
        """
        max_retries = 2
        logger.info("[Agent Ops] Entering Evaluation Gate...")
        
        for attempt in range(max_retries + 1):
            # 1. Evaluate using Vertex AI
            evaluation = self.evaluate_remediation(
                ctx.root_cause_hypothesis, 
                ground_truth, 
                ctx.remediation_plan
            )
            
            logger.info(f"--- [Evaluation] Attempt {attempt+1} Score: {evaluation['score']}/5 ---")
            logger.info(f"--- [Judge Rationale] {evaluation['rationale']}")
            
            # 2. Success Condition
            if not evaluation['needs_retry'] and evaluation['score'] >= 4:
                logger.info(">>> [Agent Ops] Quality Gate Passed. Promoting to Production.")
                ctx.status = "VERIFIED"
                return True
            
            # 3. Failure & Retry (The "Evolve" Step)
            ctx.feedback_loop_count += 1
            
            if attempt < max_retries:
                logger.warning(f">>> [Agent Ops] Quality Gate Failed. Retrying with feedback...")
                
                # [Context Engineering] Injecting the Judge's Rationale into the Context
                # This simulates "Learning from Feedback"
                logger.info(f"[Feedback Injection] Providing Agent with critique: {evaluation['rationale']}")
                
                # We clear the previous bad plan
                ctx.remediation_plan = []
                
                # Ideally, we would append the feedback to the agent's prompt here.
                # For this architecture, we simply re-run the remediation agent, 
                # enabling it to try a different logic branch or tool if available.
                ctx = agent_instance.run(ctx)
            
        logger.error(">>> [Agent Ops] Max Retries Exceeded. Escalating to Human.")
        return False