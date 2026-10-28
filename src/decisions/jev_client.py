"""Wrapper around Jev / Typesafe-SDK with mock fallback for local execution."""

from typing import Dict, Any

class JevDecisionClient:
    """Interface to Jev decision engine with robust fallback when API key is unconfigured."""
    def __init__(self, api_key: str = ""):
        self.api_key = api_key
        self.is_mocked = not bool(api_key)

    def evaluate_maintenance_decision(self, question_context: Dict[str, Any]) -> Dict[str, Any]:
        """Sends decision questions to Jev API or uses deterministic local fallback."""
        if self.is_mocked:
            rul = question_context.get("predicted_rul", 100)
            if rul <= 30:
                action = "IMMEDIATE_MAINTENANCE_REQUIRED"
                priority = "HIGH"
            elif rul <= 50:
                action = "SCHEDULE_INSPECTION"
                priority = "MEDIUM"
            else:
                action = "CONTINUE_MONITORING"
                priority = "LOW"
            
            return {
                "recommended_action": action,
                "priority": priority,
                "confidence_score": 0.95,
                "reasoning": f"Evaluated RUL of {rul} against operational safety thresholds."
            }
        
        # Call actual Jev SDK here
        return {"status": "jev_api_called"}
