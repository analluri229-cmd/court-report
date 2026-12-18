-- Grain: one row per player per team (traded players get one row per team).
CREATE OR REPLACE TABLE MART.PLAYER_SEASON AS
SELECT
    PLAYER_NAME,
    TEAM,
    COUNT(*)                                            AS GP,
    ROUND(AVG(PTS), 1)                                  AS PPG,
    ROUND(AVG(REB), 1)                                  AS RPG,
    ROUND(AVG(AST), 1)                                  AS APG,
    ROUND(SUM(PTS) / NULLIF(2 * (SUM(FGA) + 0.44 * SUM(FTA)), 0), 3) AS TS_PCT,
    ROUND(SUM(FG3M) / NULLIF(SUM(FG3A), 0), 3)          AS THREE_PCT,
    MAX(GAME_DATE)                                      AS LAST_GAME
FROM STAGING.STG_GAME_LOGS
GROUP BY PLAYER_NAME, TEAM
HAVING COUNT(*) >= 10;

-- Grain: one row per player per game, with a 5-game rolling scoring average.
CREATE OR REPLACE TABLE MART.PLAYER_GAME_TREND AS
SELECT
    PLAYER_NAME, TEAM, GAME_DATE, PTS,
    ROUND(AVG(PTS) OVER (
        PARTITION BY PLAYER_NAME ORDER BY GAME_DATE
        ROWS BETWEEN 4 PRECEDING AND CURRENT ROW), 1) AS PTS_5G_AVG
FROM STAGING.STG_GAME_LOGS;

-- Grain: one row per team.
CREATE OR REPLACE TABLE MART.TEAM_SUMMARY AS
SELECT
    TEAM,
    COUNT(DISTINCT CASE WHEN WL = 'W' THEN GAME_ID END) AS WINS,
    COUNT(DISTINCT CASE WHEN WL = 'L' THEN GAME_ID END) AS LOSSES
FROM STAGING.STG_GAME_LOGS
GROUP BY TEAM;
