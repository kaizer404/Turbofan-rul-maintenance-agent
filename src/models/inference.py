import json
import joblib
import numpy as np
from pathlib import Path
from src.data.features import create_features

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
_model = joblib.load(MODEL_DIR / "baseline_rf.pkl")
_feature_cols = joblib.load(MODEL_DIR / "feature_cols.pkl")

with open(MODEL_DIR / "rul_error_quantiles.json") as f:
    _q = json.load(f)

RUL_CAP = 125

def predict_rul(engine_df):
    df = create_features(engine_df)
    x = df[_feature_cols].iloc[[-1]].values
    rul = float(np.clip(_model.predict(x)[0], 0, RUL_CAP))

    return {
        "rul": rul,
        "ci_low": float(np.clip(rul - _q["q_high"], 0, RUL_CAP)),
        "ci_high": float(np.clip(rul - _q["q_low"], 0, RUL_CAP)),
    }