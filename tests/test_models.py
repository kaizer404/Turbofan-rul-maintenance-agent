"""Sanity checks for model predictions and output shape/ranges."""

import numpy as np
import pytest
from src.models.baseline import BaselineRULModel

def test_baseline_model_output_shape():
    X = np.random.randn(20, 10)
    y = np.random.uniform(0, 125, size=20)
    
    model = BaselineRULModel(n_estimators=10)
    model.fit(X, y)
    preds = model.predict(X)
    
    assert len(preds) == 20
    assert np.all(preds >= 0)
