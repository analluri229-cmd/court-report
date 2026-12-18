"""
charts.py — shared charts. app.py and report.py both use these, so they always match.
"""
import plotly.express as px

W, H = 700, 320   # fixed size = fits a printed Letter page exactly


def _style(fig, title):
    fig.update_layout(
        title=title, width=W, height=H, template="simple_white",
        margin=dict(l=40, r=20, t=50, b=40),
        font=dict(family="Arial", size=12), legend_title_text="",
    )
    return fig


def top_scorers(season, n=10):
    d = season.nlargest(n, "PPG").sort_values("PPG")
    fig = px.bar(d, x="PPG", y="PLAYER_NAME", orientation="h", text="PPG")
    return _style(fig, f"Top {n} scorers (points per game)")


def scoring_trend(trend, player):
    d = trend[trend.PLAYER_NAME == player].sort_values("GAME_DATE")
    fig = px.line(d, x="GAME_DATE", y=["PTS", "PTS_5G_AVG"], markers=True)
    return _style(fig, f"{player}: points by game vs 5-game average")
