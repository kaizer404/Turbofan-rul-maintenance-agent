"""Baseline ML models (Random Forest / Linear Regression) for RUL prediction."""

import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error

class BaselineRULModel:
    """Random Forest regressor baseline for RUL estimation."""
    def __init__(self, n_estimators: int = 100, max_depth: int = 15, random_state: int = 42):
        self.model = RandomForestRegressor(n_estimators=n_estimators, max_depth=max_depth, random_state=random_state)
    
    def fit(self, X: np.ndarray, y: np.ndarray):
        self.model.fit(X, y)
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)
    
    def evaluate(self, X: np.ndarray, y: np.ndarray) -> dict:
        preds = self.predict(X)
        return {
            "rmse": float(np.sqrt(mean_squared_error(y, preds))),
            "mae": float(mean_absolute_error(y, preds))
        }
