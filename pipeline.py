"""
pipeline.py — run SQL in Snowflake -> quality checks -> extract to data/reservoir/.
  python pipeline.py
"""
import datetime as dt
import json
from pathlib import Path

from db import get_conn

ROOT = Path(__file__).parent
SQL_DIR = ROOT / "sql"
OUT = ROOT / "data" / "reservoir"
MARTS = ["PLAYER_SEASON", "PLAYER_GAME_TREND", "TEAM_SUMMARY"]


def transform(conn):
    for f in sorted(SQL_DIR.glob("*.sql")):
        print(f"[transform] {f.name}")
        conn.execute_string(f.read_text())


def extract(conn):
    OUT.mkdir(parents=True, exist_ok=True)
    frames = {}
    for t in MARTS:
        cur = conn.cursor()
        cur.execute(f"SELECT * FROM MART.{t}")
        df = cur.fetch_pandas_all()
        if df.empty:   # quality check: never publish an empty table
            raise SystemExit(f"Quality check failed: MART.{t} is empty. Did seed.py run?")
        df.to_parquet(OUT / f"{t.lower()}.parquet", index=False)
        frames[t] = df
        print(f"[extract] {t}: {len(df):,} rows")
    return frames


def write_summary(frames):
    """Small JSON file an AI agent or another app can read."""
    season = frames["PLAYER_SEASON"]
    summary = {
        "refreshed_at": dt.datetime.now().isoformat(timespec="seconds"),
        "row_counts": {k: len(v) for k, v in frames.items()},
        "top_scorers": season.nlargest(10, "PPG")[["PLAYER_NAME", "TEAM", "PPG", "TS_PCT"]]
                             .to_dict(orient="records"),
        "team_records": frames["TEAM_SUMMARY"].to_dict(orient="records"),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print("[summary] data/reservoir/summary.json")


if __name__ == "__main__":
    with get_conn() as conn:
        transform(conn)
        frames = extract(conn)
    write_summary(frames)
    print("Pipeline finished OK")
