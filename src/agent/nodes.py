"""Individual node functions for the LangGraph agent."""

from src.models.inference import RULPredictor
from src.rag.retriever import FailureModeRetriever
from src.decisions.jev_client import JevDecisionClient
from src.agent.procurement import ProcurementManager

predictor = RULPredictor()
retriever = FailureModeRetriever()
jev_client = JevDecisionClient()
procurement = ProcurementManager()

def predict_rul_node(state: dict) -> dict:
    """Predicts RUL from sensor sequence."""
    res = predictor.predict(state["sensor_sequence"])
    return {**state, **res}

def retrieve_fmea_node(state: dict) -> dict:
    """Retrieves relevant failure modes from vector store."""
    docs = retriever.retrieve_relevant_docs(f"Turbofan RUL {state.get('predicted_rul')}")
    return {**state, "retrieved_docs": docs}

def triage_decision_node(state: dict) -> dict:
    """Evaluates decision engine logic for recommended maintenance action."""
    decision = jev_client.evaluate_maintenance_decision(state)
    return {**state, "decision": decision}

def write_report_node(state: dict) -> dict:
    """Generates final executive maintenance brief."""
    report = f"Maintenance Brief for Unit {state.get('unit_id')}: Predicted RUL is {state.get('predicted_rul')} cycles."
    return {**state, "report": report}

def draft_order_node(state: dict) -> dict:
    """Drafts spare parts order if maintenance action is required."""
    order = procurement.draft_parts_order(state.get("unit_id"), state.get("decision", {}))
    return {**state, "procurement_order": order}
