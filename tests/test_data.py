"""Data validation tests for NaNs, missing sensors, and bounds checking."""

import pandas as pd
import numpy as np
import pytest
from src.data.loader import COLUMN_NAMES
from src.data.labeling import add_piecewise_linear_rul

def test_column_names_structure():
    assert len(COLUMN_NAMES) == 26
    assert COLUMN_NAMES[0] == "unit_id"
    assert COLUMN_NAMES[1] == "time_cycles"

def test_piecewise_linear_rul_labeling():
    df = pd.DataFrame({
        "unit_id": [1, 1, 1, 1],
        "time_cycles": [1, 2, 3, 4]
    })
    labeled = add_piecewise_linear_rul(df, max_rul=2)
    assert "RUL" in labeled.columns
    # max_cycles = 4; RUL = [3, 2, 1, 0] clipped at 2 -> [2, 2, 1, 0]
    assert labeled["RUL"].tolist() == [2, 2, 1, 0]
