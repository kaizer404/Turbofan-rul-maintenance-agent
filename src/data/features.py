import pandas as pd
import numpy as np


SENSOR_COLS = [
    "sensor_2", "sensor_3", "sensor_4", "sensor_6",
    "sensor_7", "sensor_8", "sensor_9", "sensor_11",
    "sensor_12", "sensor_13", "sensor_14", "sensor_15",
    "sensor_17", "sensor_20", "sensor_21"
]


def create_features(df):
    df = df.copy()

    # ------------------------------------------------
    # 1. Sort by engine and cycle
    # ------------------------------------------------
    df = df.sort_values(
        ["engine_id", "cycle"]
    ).reset_index(drop=True)


    # ------------------------------------------------
    # 2. Rolling features
    # ------------------------------------------------
    for sensor in SENSOR_COLS:

        grouped = df.groupby("engine_id")[sensor]

        # 5-cycle statistics
        df[f"{sensor}_mean_5"] = grouped.transform(
            lambda x: x.rolling(5, min_periods=1).mean()
        )

        df[f"{sensor}_std_5"] = grouped.transform(
            lambda x: x.rolling(5, min_periods=1).std()
        )

        # 10-cycle statistics
        df[f"{sensor}_mean_10"] = grouped.transform(
            lambda x: x.rolling(10, min_periods=1).mean()
        )

        df[f"{sensor}_std_10"] = grouped.transform(
            lambda x: x.rolling(10, min_periods=1).std()
        )

        # 20-cycle statistics
        df[f"{sensor}_mean_20"] = grouped.transform(
            lambda x: x.rolling(20, min_periods=1).mean()
        )

        df[f"{sensor}_std_20"] = grouped.transform(
            lambda x: x.rolling(20, min_periods=1).std()
        )

        # Rolling minimum
        df[f"{sensor}_min_10"] = grouped.transform(
            lambda x: x.rolling(10, min_periods=1).min()
        )

        # Rolling maximum
        df[f"{sensor}_max_10"] = grouped.transform(
            lambda x: x.rolling(10, min_periods=1).max()
        )

        # Rolling range
        df[f"{sensor}_range_10"] = (
            df[f"{sensor}_max_10"]
            - df[f"{sensor}_min_10"]
        )


    # ------------------------------------------------
    # 3. Short-term and long-term trends
    # ------------------------------------------------
    for sensor in SENSOR_COLS:

        previous_5 = (
            df.groupby("engine_id")[sensor]
            .shift(5)
        )

        previous_20 = (
            df.groupby("engine_id")[sensor]
            .shift(20)
        )

        df[f"{sensor}_trend_5"] = (
            df[sensor] - previous_5
        ) / 5

        df[f"{sensor}_trend_20"] = (
            df[sensor] - previous_20
        ) / 20


    # ------------------------------------------------
    # 4. Change from engine starting condition
    # ------------------------------------------------
    for sensor in SENSOR_COLS:

        initial = (
            df.groupby("engine_id")[sensor]
            .transform("first")
        )

        df[f"{sensor}_delta"] = (
            df[sensor] - initial
        )


    # ------------------------------------------------
    # 5. Clean NaN / infinite values
    # ------------------------------------------------
    df = df.replace(
        [np.inf, -np.inf],
        np.nan
    )

    numeric_cols = df.select_dtypes(
        include=np.number
    ).columns

    df[numeric_cols] = (
        df[numeric_cols].fillna(0)
    )

    return df