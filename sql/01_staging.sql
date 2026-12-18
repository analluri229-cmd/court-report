-- Grain: one row per player per game. Only games the player actually played.
CREATE OR REPLACE VIEW STAGING.STG_GAME_LOGS AS
SELECT
    GAME_ID,
    PLAYER_NAME,
    TEAM_ABBREVIATION      AS TEAM,
    TO_DATE(GAME_DATE)     AS GAME_DATE,
    MATCHUP,
    WL,
    "MIN"::FLOAT           AS MINUTES,
    PTS, REB, AST, FGM, FGA, FG3M, FG3A, FTM, FTA, TOV
FROM RAW.PLAYER_GAME_LOGS
WHERE "MIN" > 0;
