# File: planner_agent.py
# Component: 04_orchestration
# TODO: Implement logic here.
"""
NeuralPulse 2.0 - Planner Agent (Gemini Powered).

This agent represents the 'Prefrontal Cortex'. It provides Governance and high-level strategy.
It consumes the technical diagnosis from the Analyst and applies business rules.

Role:
1. Safety Check: Prevents dangerous actions (e.g., "Delete Database").
2. Contextual Awareness: Knows if it's "Black Friday" vs "Tuesday Night".
3. Human-Readable Justification: Explains *why* we are taking action.

Model: Gemini 1.5 Flash (Fast, Cheap, Smart).
"""

import os
import logging
import json
from typing import Dict, Any
from dotenv import load_dotenv

# Load API Key from .env
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger("PlannerAgent")

# ==============================================================================
# CONFIGURATION
# ==============================================================================

GEMINI_MODEL = "gemini-2.5-flash"
TEMPERATURE = 0.1  # Low temp for deterministic governance

SYSTEM_PROMPT = """You are the Governance Controller for an Autonomous Cloud SRE System.
Your job is to review technical diagnoses and authorize or modify remediation plans.

CONTEXT:
- Current Event: HIGH_TRAFFIC_EVENT (Black Friday Mode).
- Risk Tolerance: LOW (Stability is prioritized over cost).

INPUT DATA:
1. Metrics: Current CPU, Latency, Error Rate.
2. Diagnosis: Root cause identified by the Analyst AI.

YOUR TASKS:
1. Evaluate the Severity: Is this a false alarm or a critical failure?
2. Define Strategy: Should we be AGGRESSIVE (Scale fast) or CONSERVATIVE (Wait)?
3. Justification: Provide a 1-sentence explanation for the human dashboard.

OUTPUT FORMAT (JSON ONLY):
{
    "severity": "LOW|MEDIUM|CRITICAL",
    "strategy": "AGGRESSIVE|CONSERVATIVE|MAINTENANCE",
    "approval_status": "APPROVED|DENIED|REQUIRES_HUMAN",
    "reasoning": "Reason for decision."
}
"""


class PlannerAgent:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            logger.warning("⚠️ GOOGLE_API_KEY not found. Planner will run in FALLBACK mode.")
            self.llm = None
        else:
            try:
                self.llm = ChatGoogleGenerativeAI(
                    model=GEMINI_MODEL,
                    temperature=TEMPERATURE,
                    google_api_key=api_key,
                    convert_system_message_to_human=True
                )
                logger.info(f"🧠 Planner initialized with {GEMINI_MODEL}")
            except Exception as e:
                logger.error(f"❌ Failed to init Gemini: {e}")
                self.llm = None

    def plan(self, metrics: Dict, diagnosis: Dict) -> Dict:
        """
        Main execution method.
        """
        # 1. Fallback Logic (If no API key or API fails)
        if not self.llm:
            return self._fallback_logic(metrics, diagnosis)

        # 2. Construct Prompt
        try:
            user_prompt = f"""
            CURRENT METRICS:
            {json.dumps(metrics)}

            ANALYST DIAGNOSIS:
            {json.dumps(diagnosis)}

            Determine the governance plan.
            """

            # 3. Call Gemini
            response = self.llm.invoke([
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=user_prompt)
            ])

            # 4. Parse JSON
            # Clean markup like ```json ... ```
            content = response.content.replace("```json", "").replace("```", "").strip()
            plan = json.loads(content)

            logger.info(f"📜 Plan Generated: {plan['strategy']} ({plan['reasoning']})")
            return plan

        except Exception as e:
            logger.error(f"❌ Gemini Inference Failed: {e}")
            return self._fallback_logic(metrics, diagnosis)

    def _fallback_logic(self, metrics: Dict, diagnosis: Dict) -> Dict:
        """
        Deterministic rules if LLM is unavailable.
        """
        risk = diagnosis.get("risk_level", "LOW")

        if risk == "CRITICAL" or metrics.get("error_rate", 0) > 0.05:
            return {
                "severity": "CRITICAL",
                "strategy": "AGGRESSIVE",
                "approval_status": "APPROVED",
                "reasoning": "Fallback: Critical risk detected, auto-approving mitigation."
            }
        else:
            return {
                "severity": "MEDIUM",
                "strategy": "CONSERVATIVE",
                "approval_status": "APPROVED",
                "reasoning": "Fallback: Standard operation constraints."
            }


# Test Harness
if __name__ == "__main__":
    agent = PlannerAgent()
    dummy_metrics = {"cpu_percent": 92.0, "latency_ms": 450}
    dummy_diagnosis = {"root_cause": "Database Saturation", "risk_level": "HIGH"}

    print(agent.plan(dummy_metrics, dummy_diagnosis))