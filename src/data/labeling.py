import pandas as pd

RUL_CAP = 125


def add_rul_labels(df):
    df = df.copy()

    max_cycle = df.groupby("engine_id")["cycle"].transform("max")

    df["RUL"] = max_cycle - df["cycle"]

    df["RUL"] = df["RUL"].clip(upper=RUL_CAP)

    return df
