"""
reservoir.py — reads the local data product files (never Snowflake).
"""
import json
from decimal import Decimal
from pathlib import Path

import pandas as pd

R = Path(__file__).parent / "data" / "reservoir"


def load(table: str) -> pd.DataFrame:
    path = R / f"{table.lower()}.parquet"
    if not path.exists():
        raise SystemExit(f"{path} not found. Run `python pipeline.py` first.")
    df = pd.read_parquet(path)
    for col in df.columns:
        # Snowflake NUMBER can arrive as Decimal objects; charts need plain numbers
        if df[col].dtype == object and len(df) and isinstance(df[col].dropna().iloc[0], Decimal):
            df[col] = df[col].astype(float)
    return df


def refreshed_at() -> str:
    return json.loads((R / "summary.json").read_text())["refreshed_at"]
