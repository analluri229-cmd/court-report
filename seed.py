"""
seed.py — pulls real NBA player game logs (nba_api) into Snowflake RAW.
Run once a day during the season:  python seed.py
"""
from nba_api.stats.endpoints import leaguegamelog
from snowflake.connector.pandas_tools import write_pandas

from db import get_conn

SEASON = "2025-26"   # change to the season you want

COLS = ["GAME_ID", "PLAYER_NAME", "TEAM_ABBREVIATION", "GAME_DATE", "MATCHUP",
        "WL", "MIN", "PTS", "REB", "AST", "FGM", "FGA", "FG3M", "FG3A",
        "FTM", "FTA", "TOV"]

df = leaguegamelog.LeagueGameLog(
    season=SEASON, player_or_team_abbreviation="P", timeout=60
).get_data_frames()[0][COLS]

with get_conn() as conn:
    write_pandas(conn, df, "PLAYER_GAME_LOGS", schema="RAW",
                 auto_create_table=True, overwrite=True)

print(f"Loaded {len(df):,} player-game rows for {SEASON}")
