"""Tests for decision layer fallback logic."""

import pytest
from src.decisions.jev_client import JevDecisionClient

def test_jev_mock_critical_threshold():
    client = JevDecisionClient(api_key="")
    res = client.evaluate_maintenance_decision({"predicted_rul": 15})
    
    assert res["recommended_action"] == "IMMEDIATE_MAINTENANCE_REQUIRED"
    assert res["priority"] == "HIGH"

def test_jev_mock_safe_threshold():
    client = JevDecisionClient(api_key="")
    res = client.evaluate_maintenance_decision({"predicted_rul": 100})
    
    assert res["recommended_action"] == "CONTINUE_MONITORING"
    assert res["priority"] == "LOW"
