# Court Report 🏀

A learning project: real NBA player game logs → Snowflake → SQL (staging → marts) → Python extract → local data reservoir → Streamlit dashboard + print-perfect PDF + JSON for AI agents.

```
nba_api ──► Snowflake RAW ──► STAGING (clean) ──► MART (data product)
                                                     │  pipeline.py
                                                     ▼
                               data/reservoir/*.parquet + summary.json
                                   ├── app.py     (dashboard)
                                   ├── report.py  (PDF)
                                   └── summary.json (AI agent)
```

The banking version of this same pattern lives in the `banking-etl-template` repo.

---

## 1. Install (one time)

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Mac:
source .venv/bin/activate

pip install -r requirements.txt
python -m playwright install chromium
```

## 2. Snowflake setup (one time)

1. Sign up for a free Snowflake trial.
2. Open a Snowsight worksheet, paste `docs/00_setup_snowsight.sql`, and click **Run All**.
3. Copy `.env.example` to `.env` and fill in your trial login.

## 3. Run it

```bash
python seed.py          # real NBA game logs -> Snowflake RAW
python pipeline.py      # SQL transforms -> extract to data/reservoir/
streamlit run app.py    # dashboard
python report.py --team OKC    # PDF for one team (or --team ALL)
```

## 4. Automate (Windows)

Task Scheduler → **Create Basic Task** → Daily → **Start a program** → `run.bat`.

---

## What each file teaches

| File | Concept | Bank translation |
|---|---|---|
| `seed.py` | Loading raw data into a warehouse | Core banking system feeds landing in Snowflake |
| `sql/01_staging.sql` | Cleaning, renaming, typing | Standardizing account/transaction fields |
| `sql/02_marts.sql` | Aggregation, window functions, TS% | Month-end balances, rolling 30-day averages |
| `pipeline.py` | ETL orchestration + quality checks | Nightly reporting job |
| `charts.py` | One chart definition, reused everywhere | One source of truth for report visuals |
| `report.py` | Print-perfect PDF | Board / regulatory packets |
| `summary.json` | Data product for agents | Feeding AI assistants clean numbers only |

## Next challenge

Add `MART.CLUTCH_GAMES` (games decided by 5 points or fewer). You'll need: one new SQL block in `02_marts.sql`, its name in `MARTS` in `pipeline.py`, and a chart in `charts.py`.

## Session notes template

```markdown
## Session: YYYY-MM-DD, Court Report step __
**Concept:**
**Sports example:**
**Code I ran:**
**What broke + fix:**
**Bank translation:**
**Next step:**
```
