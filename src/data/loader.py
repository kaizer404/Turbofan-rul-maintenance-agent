import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "raw"


COLUMN_NAMES = [
    "engine_id",
    "cycle",
    "setting_1",
    "setting_2",
    "setting_3",
    "sensor_1",
    "sensor_2",
    "sensor_3",
    "sensor_4",
    "sensor_5",
    "sensor_6",
    "sensor_7",
    "sensor_8",
    "sensor_9",
    "sensor_10",
    "sensor_11",
    "sensor_12",
    "sensor_13",
    "sensor_14",
    "sensor_15",
    "sensor_16",
    "sensor_17",
    "sensor_18",
    "sensor_19",
    "sensor_20",
    "sensor_21",
]


def load_train_data():
    """Load FD001 training data."""

    path = DATA_DIR / "train_FD001.txt"

    df = pd.read_csv(
        path,
        sep=r"\s+",
        header=None,
        names=COLUMN_NAMES
    )

    return df


def load_test_data():
    """Load FD001 test data."""

    path = DATA_DIR / "test_FD001.txt"

    df = pd.read_csv(
        path,
        sep=r"\s+",
        header=None,
        names=COLUMN_NAMES
    )

    return df


def load_test_rul():
    """Load the true RUL values for the FD001 test engines."""

    path = DATA_DIR / "RUL_FD001.txt"

    rul = pd.read_csv(
        path,
        sep=r"\s+",
        header=None,
        names=["RUL"]
    )

    return rul