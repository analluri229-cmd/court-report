"""
app.py — Streamlit dashboard.  Run:  streamlit run app.py
"""
import subprocess
import sys
from pathlib import Path

import streamlit as st

import charts
import reservoir

ROOT = Path(__file__).parent
st.set_page_config(page_title="Court Report", layout="wide")


@st.cache_data
def load():
    return (reservoir.load("PLAYER_SEASON"),
            reservoir.load("PLAYER_GAME_TREND"),
            reservoir.load("TEAM_SUMMARY"))


season, trend, teams = load()

team = st.sidebar.selectbox("Team", ["ALL"] + sorted(teams.TEAM.tolist()))
st.sidebar.caption(f"Data refreshed {reservoir.refreshed_at()}")
if team != "ALL":
    season = season[season.TEAM == team]
    trend = trend[trend.TEAM == team]

st.title(f"🏀 Court Report: {team}")
if season.empty:
    st.warning("No players with 10+ games for this team yet.")
    st.stop()

star = season.nlargest(1, "PPG").iloc[0]
c1, c2, c3 = st.columns(3)
c1.metric("Top scorer", star.PLAYER_NAME)
c2.metric("PPG", star.PPG)
c3.metric("True shooting %", f"{star.TS_PCT:.1%}")

st.plotly_chart(charts.top_scorers(season))
player = st.selectbox("Player trend", season.sort_values("PPG", ascending=False).PLAYER_NAME)
st.plotly_chart(charts.scoring_trend(trend, player))
st.dataframe(season.sort_values("PPG", ascending=False), hide_index=True)

# PDF runs in a separate process: Playwright's sync API can't run inside Streamlit.
if st.button("📄 Make printable PDF"):
    with st.spinner("Building PDF..."):
        res = subprocess.run([sys.executable, str(ROOT / "report.py"), "--team", team],
                             capture_output=True, text=True, cwd=ROOT)
    if res.returncode == 0:
        pdf = Path(res.stdout.strip().splitlines()[-1])
        st.download_button("⬇️ Download PDF", pdf.read_bytes(),
                           file_name=pdf.name, mime="application/pdf")
    else:
        st.error(res.stderr)
