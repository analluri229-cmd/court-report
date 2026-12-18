"""
report.py — print-perfect PDF.
  python report.py --team ALL
  python report.py --team OKC
The LAST line printed is the PDF path (app.py relies on this).
"""
import argparse
import datetime as dt
from html import escape
from pathlib import Path
from string import Template

from playwright.sync_api import sync_playwright

import charts
import reservoir

REPORTS = Path(__file__).parent / "reports"

PAGE = Template("""<!doctype html><html><head><meta charset="utf-8">
<style>
  @page { size: Letter; margin: 0.6in; }
  body { font-family: Arial, sans-serif; color: #222;
         -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  h1 { margin: 0; }
  .sub { color: #666; margin-bottom: 16px; }
  .kpis { display: flex; gap: 12px; margin-bottom: 16px; }
  .kpi { flex: 1; border: 1px solid #ddd; border-radius: 6px; padding: 10px; }
  .kpi b { display: block; font-size: 20px; }
  .block { break-inside: avoid; page-break-inside: avoid; margin-bottom: 18px; }
  table { border-collapse: collapse; width: 100%; font-size: 11px; }
  th, td { border-bottom: 1px solid #eee; padding: 4px 6px; text-align: left; }
  thead { display: table-header-group; }  /* repeat headers on every page */
  tr { break-inside: avoid; }
</style></head><body>
<h1>$title</h1><div class="sub">Data refreshed $refreshed · Printed $printed</div>
<div class="kpis">$kpis</div>
<div class="block">$chart1</div>
<div class="block">$chart2</div>
<div class="block"><h3>Players</h3>$table</div>
</body></html>""")


def build_html(team="ALL"):
    season = reservoir.load("PLAYER_SEASON")
    trend = reservoir.load("PLAYER_GAME_TREND")
    teams = reservoir.load("TEAM_SUMMARY")

    if team != "ALL":
        season = season[season.TEAM == team]
        trend = trend[trend.TEAM == team]
        rec = teams[teams.TEAM == team].iloc[0]
        record = f"{rec.WINS}-{rec.LOSSES}"
    else:
        record = f"{len(teams)} teams"

    if season.empty:
        raise SystemExit(f"No players with 10+ games for team {team}.")
    star = season.nlargest(1, "PPG").iloc[0]
    kpis = "".join(f'<div class="kpi">{label}<b>{escape(str(value))}</b></div>' for label, value in [
        ("Record", record),
        ("Top scorer", star.PLAYER_NAME),
        ("Their PPG", star.PPG),
        ("Players (10+ GP)", len(season)),
    ])

    cfg = {"staticPlot": True}
    chart1 = charts.top_scorers(season).to_html(full_html=False, include_plotlyjs=True, config=cfg)
    chart2 = charts.scoring_trend(trend, star.PLAYER_NAME).to_html(
        full_html=False, include_plotlyjs=False, config=cfg)
    table = (season.sort_values("PPG", ascending=False)
                   .drop(columns=["LAST_GAME"])
                   .to_html(index=False))

    return PAGE.substitute(
        title=f"Court Report: {escape(team)}", refreshed=reservoir.refreshed_at(),
        printed=dt.date.today().isoformat(), kpis=kpis,
        chart1=chart1, chart2=chart2, table=table,
    )


def make_pdf(team="ALL"):
    REPORTS.mkdir(exist_ok=True)
    safe = "".join(ch for ch in team if ch.isalnum()) or "ALL"
    out = REPORTS / f"court_report_{safe}_{dt.date.today()}.pdf"
    html = build_html(team)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html, wait_until="load")
        page.wait_for_timeout(1500)   # give the charts time to draw
        page.pdf(path=str(out), print_background=True, prefer_css_page_size=True)
        browser.close()
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", default="ALL")
    print(make_pdf(ap.parse_args().team))
