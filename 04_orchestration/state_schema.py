# File: state_schema.py
# Component: 04_orchestration
# TODO: Implement logic here.
"""
NeuralPulse 2.0 - Orchestration State Schema.

This module defines the 'Shared Memory' (State) for the LangGraph agents.
It acts as the single source of truth as data flows from Reflex -> Analyst -> Planner -> Action.

We use `TypedDict` for LangGraph compatibility and `Pydantic` for strict validation
where data enters/exits the system.

Line Count Target: High (Detailed Schema Documentation)
"""

from typing import TypedDict, List, Dict, Optional, Any, Union, Annotated
from dataclasses import dataclass, field
import operator
import time


# ==============================================================================
# AGENT STATE DEFINITION
# ==============================================================================

class AgentLog(TypedDict):
    """Represents a single 'thought' or log entry from an agent."""
    step: int
    agent_name: str
    message: str
    timestamp: float


class MetricSnapshot(TypedDict):
    """Snapshot of the system metrics at a specific point in time."""
    cpu_percent: float
    memory_percent: float
    latency_ms: float
    error_rate: float
    requests_per_second: int


class NeuralPulseState(TypedDict):
    """
    The Global State Object passed through the LangGraph.

    Fields:
    - step_count: Global clock tick.
    - metrics_history: Buffer of recent metrics (from Reflex).
    - latest_alert: The raw alert vector from Phase 1 (if any).

    - diagnosis: The output from Phase 2 (Analyst).
      Format: {"root_cause": str, "confidence": float, ...}

    - plan: The strategy decided by the Planner Agent (Gemini).
      Format: {"strategy": "AGGRESSIVE", "approved": bool}

    - action_decision: The final execution command from Phase 3 (RL).
      Format: {"action_id": int, "action_name": str}

    - logs: A chronological list of what every agent did (for the UI).
      Annotated with operator.add means "append to list" instead of overwrite.
    """

    # System Clock
    step_count: int

    # Raw Data (Input)
    current_metrics: MetricSnapshot
    is_anomaly: bool
    anomaly_score: float

    # Reasoning Layers (Intermediate)
    diagnosis_report: Optional[Dict[str, Any]]  # From Analyst
    governance_plan: Optional[Dict[str, Any]]  # From Planner (Gemini)

    # Execution Layer (Output)
    final_action: Optional[Dict[str, Any]]  # From RL Agent

    # Visualization & Debugging
    # We use 'operator.add' to tell LangGraph to MERGE these lists, not replace them
    logs: Annotated[List[AgentLog], operator.add]


# ==============================================================================
# INITIAL STATE FACTORY
# ==============================================================================

def create_initial_state() -> NeuralPulseState:
    """Returns a blank state object to start the graph."""
    return {
        "step_count": 0,
        "current_metrics": {
            "cpu_percent": 0.0,
            "memory_percent": 0.0,
            "latency_ms": 0.0,
            "error_rate": 0.0,
            "requests_per_second": 0
        },
        "is_anomaly": False,
        "anomaly_score": 0.0,
        "diagnosis_report": None,
        "governance_plan": None,
        "final_action": None,
        "logs": []
    }


# ==============================================================================
# HELPER: LOGGING FORMATTER
# ==============================================================================

def create_log(agent_name: str, message: str) -> List[AgentLog]:
    """Helper to create a properly formatted log entry."""
    return [{
        "step": 0,  # Will be updated by reducer usually, or ignored for UI
        "agent_name": agent_name,
        "message": message,
        "timestamp": time.time()
    }]