import math
from typing import Optional

from pydantic import BaseModel, Field, model_validator

from src.data.features import SENSOR_COLS
from src.data.loader import COLUMN_NAMES

MIN_CYCLES = 30
REQUIRED_COLUMNS = [c for c in COLUMN_NAMES if c != "engine_id"]


class PredictRequest(BaseModel):
    engine_id: int = Field(ge=1)
    readings: list[dict[str, float]]   # one dict per cycle: cycle + 15 sensors

    @model_validator(mode="after")
    def check_readings(self):
        if len(self.readings) < MIN_CYCLES:
            raise ValueError(f"need at least {MIN_CYCLES} cycles of history")

        required = set(REQUIRED_COLUMNS)
        cycles = []
        for i, row in enumerate(self.readings):
            missing = required - row.keys()
            if missing:
                raise ValueError(f"row {i} is missing: {sorted(missing)}")
            if not all(math.isfinite(row[k]) for k in required):
                raise ValueError(f"row {i} has a NaN or infinite value")
            cycles.append(row["cycle"])

        if cycles != sorted(set(cycles)):
            raise ValueError("cycles must be increasing, with no duplicates")
        return self


class PredictResponse(BaseModel):
    engine_id: int
    rul: float
    ci_low: float
    ci_high: float
    critical: bool
    urgency: str
    failure_mode: str
    report: str
    order_draft: Optional[dict] = None
    order_issues: list[str] = []
    draft_id: Optional[str] = None


class ConfirmRequest(BaseModel):
    draft_id: str