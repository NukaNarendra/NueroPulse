"""
NeuralPulse 2.0 - LangGraph Orchestrator (Stable Edition).

This module builds the 'Computational Graph' that defines the agent workflow.

FIXES:
1. Routing Logic: Uses explicit keys ("to_end", "to_analyst") to prevent graph errors.
2. Dynamic Imports: Safely loads numbered folders.
3. Warning Suppression: Keeps the console clean.
"""

import sys
import os
import logging
import importlib.util
import warnings
from typing import Literal

# ==============================================================================
# 1. ADVANCED CONFIGURATION
# ==============================================================================

# Suppress specific warnings for a clean demo
warnings.filterwarnings("ignore", category=UserWarning, module="stable_baselines3")
warnings.filterwarnings("ignore", category=UserWarning, module="sklearn")
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

# Add root to path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

# LangGraph Imports
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver


# ==============================================================================
# 2. DYNAMIC IMPORT HELPER
# ==============================================================================
def dynamic_import(module_name, file_path):
    """
    Imports a module dynamically and fixes sys.path for sibling imports.
    """
    module_dir = os.path.dirname(file_path)
    if module_dir not in sys.path:
        sys.path.append(module_dir)

    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None:
        raise ImportError(f"Could not load spec for {module_name} at {file_path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module

    try:
        spec.loader.exec_module(module)
    except Exception as e:
        # We catch initialization errors (like missing API keys) so the graph still builds
        logging.warning(f"⚠️ Warning loading {module_name}: {e}")

    return module


# ==============================================================================
# 3. LOAD AGENT MODULES
# ==============================================================================
logger = logging.getLogger("Orchestrator")
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Load Schema
state_mod = dynamic_import("state_schema", os.path.join(PROJECT_ROOT, "04_orchestration", "state_schema.py"))
NeuralPulseState = state_mod.NeuralPulseState
create_log = state_mod.create_log

# Load Agents
planner_mod = dynamic_import("planner_agent", os.path.join(PROJECT_ROOT, "04_orchestration", "planner_agent.py"))
PlannerAgent = planner_mod.PlannerAgent

reflex_mod = dynamic_import("inference_trigger", os.path.join(PROJECT_ROOT, "01_reflex_brain", "inference_trigger.py"))
ReflexBrain = reflex_mod.ReflexBrain

analyst_mod = dynamic_import("slm_interface", os.path.join(PROJECT_ROOT, "02_reasoning_brain", "slm_interface.py"))
AnalystAgent = analyst_mod.AnalystAgent

rl_mod = dynamic_import("rl_agent", os.path.join(PROJECT_ROOT, "03_adaptive_brain", "rl_agent.py"))
AdaptiveAgent = rl_mod.AdaptiveAgent

# ==============================================================================
# 4. INSTANTIATE AGENTS
# ==============================================================================
logger.info("🤖 Initializing NeuralPulse Council of Agents...")
REFLEX = ReflexBrain()
ANALYST = AnalystAgent()
PLANNER = PlannerAgent()
ACTION_RL = AdaptiveAgent()
logger.info("✅ Council Assembled.")


# ==============================================================================
# 5. NODE DEFINITIONS
# ==============================================================================

def reflex_node(state: NeuralPulseState) -> NeuralPulseState:
    """Step 1: Ingest Data."""
    metrics = state["current_metrics"]
    try:
        alert = REFLEX.ingest_data(metrics)
    except Exception:
        alert = None

    is_anomaly = False
    score = 0.0
    log_msg = "Monitoring nominal stream..."

    if alert:
        is_anomaly = alert.is_anomaly
        score = alert.anomaly_score
        log_msg = f"🚨 ALERT TRIGGERED (Score: {score:.4f}) | Cause: {alert.primary_metric}"

    return {
        "is_anomaly": is_anomaly,
        "anomaly_score": score,
        "logs": create_log("Reflex", log_msg)
    }


def analyst_node(state: NeuralPulseState) -> NeuralPulseState:
    """Step 2: Diagnose."""
    alert_vector = {
        "metrics": state["current_metrics"],
        "primary_cause": "cpu_percent"  # Simplified for orchestrator demo
    }
    diagnosis = ANALYST.analyze(alert_vector)
    msg = f"Diagnosis: {diagnosis['diagnosis']} (Risk: {diagnosis['risk_level']})"
    return {
        "diagnosis_report": diagnosis,
        "logs": create_log("Analyst", msg)
    }


def planner_node(state: NeuralPulseState) -> NeuralPulseState:
    """Step 3: Govern."""
    metrics = state["current_metrics"]
    diagnosis = state["diagnosis_report"]
    plan = PLANNER.plan(metrics, diagnosis)
    msg = f"Governance: Strategy={plan['strategy']} | Approval={plan['approval_status']}"
    return {
        "governance_plan": plan,
        "logs": create_log("Planner", msg)
    }


def action_node(state: NeuralPulseState) -> NeuralPulseState:
    """Step 4: Execute."""
    m = state["current_metrics"]
    vec = [
        m.get("cpu_percent", 0) / 100, m.get("memory_percent", 0) / 100,
        m.get("latency_ms", 0) / 5000, m.get("error_rate", 0),
        0.5, 0.5, 0.0
    ]
    import numpy as np
    decision = ACTION_RL.decide(np.array(vec), context=state.get("diagnosis_report"))
    msg = f"⚡ EXECUTING: {decision['action_name']} (Inference: {decision['latency_ms']}ms)"
    return {
        "final_action": decision,
        "logs": create_log("Action_RL", msg)
    }


# ==============================================================================
# 6. ROUTING LOGIC (FIXED)
# ==============================================================================

def should_analyze(state: NeuralPulseState) -> Literal["to_analyst", "to_end"]:
    """Decides if we proceed to analysis or stop."""
    if state.get("is_anomaly"):
        return "to_analyst"
    return "to_end"


def governance_check(state: NeuralPulseState) -> Literal["to_action", "to_end"]:
    """Decides if we execute action or stop."""
    plan = state.get("governance_plan")
    if plan and plan.get("approval_status") == "APPROVED":
        return "to_action"
    return "to_end"


# ==============================================================================
# 7. BUILD GRAPH
# ==============================================================================

def build_neuralpulse_graph():
    workflow = StateGraph(NeuralPulseState)

    # Add Nodes
    workflow.add_node("reflex", reflex_node)
    workflow.add_node("analyst", analyst_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("action", action_node)

    # Set Entry Point
    workflow.set_entry_point("reflex")

    # Add Edges with EXPLICIT MAPPING
    # This maps the string "to_analyst" -> node "analyst"
    # And "to_end" -> END constant
    workflow.add_conditional_edges(
        "reflex",
        should_analyze,
        {
            "to_analyst": "analyst",
            "to_end": END
        }
    )

    workflow.add_edge("analyst", "planner")

    workflow.add_conditional_edges(
        "planner",
        governance_check,
        {
            "to_action": "action",
            "to_end": END
        }
    )

    workflow.add_edge("action", END)

    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)
    logger.info("✅ NeuralPulse Graph Compiled Successfully.")
    return app


if __name__ == "__main__":
    try:
        app = build_neuralpulse_graph()
        print("\n🚀 System Ready. Graph built successfully.")
    except Exception as e:
        print(f"\n❌ Failure: {e}")