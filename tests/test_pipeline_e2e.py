"""End-to-end integration test running graph node pipeline on sample data."""

import numpy as np
from src.agent.nodes import predict_rul_node, triage_decision_node, retrieve_fmea_node, write_report_node, draft_order_node

def test_full_pipeline_execution():
    sample_sequence = np.random.randn(30, 14)
    state = {
        "unit_id": 99,
        "sensor_sequence": sample_sequence
    }
    
    state = predict_rul_node(state)
    assert "predicted_rul" in state
    
    state = retrieve_fmea_node(state)
    assert "retrieved_docs" in state
    
    state = triage_decision_node(state)
    assert "decision" in state
    
    state = write_report_node(state)
    assert "report" in state
    
    state = draft_order_node(state)
    assert "procurement_order" in state
