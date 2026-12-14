"""Sports & Entertainment Broadcast Analytics Dashboard (Streamlit).

Features animated KPI scoreboards, viral ticker, animated content-format
leaderboard, Day x Hour prime-time heatmap, viral spotlight cards, hierarchy
drill-down, and live 10-post verification audit.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="ArenaPulse | Sports & Entertainment Engagement",
    page_icon="🏆",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "cleaned" / "social_posts_cleaned.csv"
QUARANTINE_PATH = ROOT / "data" / "cleaned" / "social_posts_quarantine.csv"

BENCHMARK_IDS = [
    "POST_00001", "POST_00002", "POST_00010", "POST_00050", "POST_00100",
    "POST_ZERO_001", "POST_ZERO_002", "POST_VIRAL_001", "POST_VIRAL_002", "POST_VIRAL_003",
]


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(DATA_PATH)
    q_df = pd.read_csv(QUARANTINE_PATH)
    return df, q_df


def inject_global_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Outfit', system-ui, -apple-system, sans-serif;
        }
        .stApp {
            background: radial-gradient(circle at 12% 8%, rgba(0, 229, 255, 0.08), transparent 34%),
                        radial-gradient(circle at 88% 12%, rgba(255, 184, 0, 0.07), transparent 32%),
                        linear-gradient(180deg, #060913 0%, #0A1020 55%, #070B14 100%);
            color: #F1F5F9;
        }
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0B1222 0%, #070B14 100%);
            border-right: 1px solid rgba(0, 229, 255, 0.16);
        }
        /* Animations */
        @keyframes pulseBeacon {
            0%, 100% { box-shadow: 0 0 0 0 rgba(16, 229, 157, 0.75); transform: scale(1); }
            50% { box-shadow: 0 0 0 8px rgba(16, 229, 157, 0); transform: scale(1.15); }
        }
        @keyframes gradientFlow {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        @keyframes fadeSlideUp {
            from { opacity: 0; transform: translateY(14px); }
            to { opacity: 1; transform: translateY(0); }
        }
        @keyframes tickerMarquee {
            0% { transform: translateX(0%); }
            100% { transform: translateX(-50%); }
        }
        @keyframes shimmerSweep {
            0% { transform: translateX(-120%); }
            100% { transform: translateX(180%); }
        }

        /* Broadcast Hero Header */
        .hero-shell {
            position: relative;
            border-radius: 16px;
            padding: 1.5px;
            background: linear-gradient(120deg, #00E5FF, #7C3AED, #FFB800, #00E5FF);
            background-size: 260% 260%;
            animation: gradientFlow 8s ease infinite, fadeSlideUp 0.55s ease-out;
            margin-bottom: 14px;
        }
        .hero-inner {
            background: linear-gradient(135deg, rgba(11, 18, 34, 0.96) 0%, rgba(16, 26, 48, 0.94) 100%);
            border-radius: 15px;
            padding: 20px 26px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
            overflow: hidden;
            position: relative;
        }
        .hero-inner::after {
            content: "";
            position: absolute;
            top: 0; left: 0; width: 45%; height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255,255,255,0.045), transparent);
            animation: shimmerSweep 6s ease-in-out infinite;
            pointer-events: none;
        }
        .live-pill {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 4px 12px;
            border-radius: 999px;
            background: rgba(16, 229, 157, 0.12);
            border: 1px solid rgba(16, 229, 157, 0.4);
            color: #10E59D;
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 8px;
        }
        .live-dot {
            width: 8px; height: 8px; border-radius: 50%;
            background: #10E59D;
            animation: pulseBeacon 1.8s infinite;
        }
        .hero-title {
            font-size: 1.85rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            margin: 0;
            background: linear-gradient(90deg, #FFFFFF 0%, #94E2FF 55%, #FFD76A 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-sub {
            color: #94A3B8;
            font-size: 0.92rem;
            margin-top: 4px;
        }
        .formula-badge {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.78rem;
            background: rgba(0, 229, 255, 0.08);
            border: 1px solid rgba(0, 229, 255, 0.28);
            padding: 10px 14px;
            border-radius: 10px;
            color: #BAE6FD;
        }

        /* Scrolling Broadcast Ticker */
        .ticker-wrap {
            overflow: hidden;
            background: rgba(14, 22, 40, 0.85);
            border: 1px solid rgba(255, 184, 0, 0.25);
            border-radius: 10px;
            padding: 8px 0;
            margin-bottom: 14px;
            animation: fadeSlideUp 0.65s ease-out;
        }
        .ticker-track {
            display: flex;
            width: max-content;
            animation: tickerMarquee 32s linear infinite;
        }
        .ticker-wrap:hover .ticker-track {
            animation-play-state: paused;
        }
        .ticker-item {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            margin-right: 42px;
            font-size: 0.82rem;
            color: #E2E8F0;
            white-space: nowrap;
        }
        .t-tag {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 700;
            padding: 2px 7px;
            border-radius: 5px;
            background: rgba(255, 184, 0, 0.16);
            color: #FFB800;
        }
        .t-tag-cyan {
            background: rgba(0, 229, 255, 0.16);
            color: #00E5FF;
        }
        .t-tag-mint {
            background: rgba(16, 229, 157, 0.16);
            color: #10E59D;
        }

        /* Spotlight Viral Cards */
        .viral-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
            gap: 14px;
            margin-bottom: 16px;
        }
        .viral-card {
            background: linear-gradient(145deg, rgba(20, 30, 54, 0.92), rgba(10, 16, 32, 0.95));
            border: 1px solid rgba(255, 184, 0, 0.35);
            border-radius: 14px;
            padding: 16px;
            position: relative;
            overflow: hidden;
            transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
            animation: fadeSlideUp 0.6s ease-out;
        }
        .viral-card:hover {
            transform: translateY(-4px);
            border-color: #FFB800;
            box-shadow: 0 10px 28px rgba(255, 184, 0, 0.14);
        }
        .viral-rank {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 700;
            color: #FFB800;
            letter-spacing: 0.06em;
            text-transform: uppercase;
        }
        .viral-title {
            font-size: 1.02rem;
            font-weight: 700;
            color: #F8FAFC;
            margin: 6px 0 8px;
        }
        .viral-meta {
            font-size: 0.8rem;
            color: #94A3B8;
            margin-bottom: 10px;
        }
        .viral-stats {
            display: flex;
            justify-content: space-between;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.82rem;
            border-top: 1px solid rgba(148, 163, 184, 0.16);
            padding-top: 10px;
            color: #E2E8F0;
        }

        /* Tabs styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: rgba(14, 22, 40, 0.7);
            padding: 6px;
            border-radius: 12px;
            border: 1px solid rgba(148, 163, 184, 0.14);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            padding: 8px 16px;
            font-weight: 600;
            color: #94A3B8;
        }
        .stTabs [aria-selected="true"] {
            background: linear-gradient(90deg, rgba(0, 229, 255, 0.18), rgba(124, 58, 237, 0.18)) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(0, 229, 255, 0.35);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_animated_kpi_strip(
    total_posts: int,
    total_views: int,
    mean_er: float,
    median_er: float,
    weighted_er: float,
    viral_cnt: int,
) -> None:
    """Render an animated 5-card KPI scoreboard with 60fps count-up numbers."""
    views_m = total_views / 1_000_000.0
    html_block = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@500;700;800&family=JetBrains+Mono:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background: transparent; font-family: 'Outfit', system-ui, sans-serif; color: #F1F5F9; overflow: hidden; }}
        .kpi-grid {{
          display: grid;
          grid-template-columns: repeat(5, minmax(0, 1fr));
          gap: 10px;
          padding: 4px 2px 8px;
        }}
        @media (max-width: 620px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
        .kpi-card {{
          background: linear-gradient(160deg, rgba(17, 26, 48, 0.92), rgba(10, 15, 30, 0.96));
          border: 1px solid rgba(148, 163, 184, 0.18);
          border-radius: 12px;
          padding: 12px 12px;
          position: relative;
          overflow: hidden;
          opacity: 0;
          transform: translateY(14px);
          animation: popIn 0.55s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
          transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
        }}
        .kpi-card:nth-child(1) {{ animation-delay: 0.04s; border-top: 2px solid #00E5FF; }}
        .kpi-card:nth-child(2) {{ animation-delay: 0.10s; border-top: 2px solid #38BDF8; }}
        .kpi-card:nth-child(3) {{ animation-delay: 0.16s; border-top: 2px solid #10E59D; }}
        .kpi-card:nth-child(4) {{ animation-delay: 0.22s; border-top: 2px solid #A78BFA; }}
        .kpi-card:nth-child(5) {{ animation-delay: 0.28s; border-top: 2px solid #FFB800; }}
        .kpi-card:hover {{
          transform: translateY(-4px);
          border-color: rgba(0, 229, 255, 0.5);
          box-shadow: 0 12px 24px rgba(0, 0, 0, 0.35);
        }}
        @keyframes popIn {{
          to {{ opacity: 1; transform: translateY(0); }}
        }}
        .lbl {{
          font-size: 0.68rem;
          text-transform: uppercase;
          letter-spacing: 0.05em;
          color: #94A3B8;
          font-weight: 700;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }}
        .val {{
          font-family: 'JetBrains Mono', monospace;
          font-size: 1.42rem;
          font-weight: 700;
          margin: 5px 0 3px;
          letter-spacing: -0.02em;
        }}
        .sub {{
          font-size: 0.72rem;
          color: #CBD5E1;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }}
        .cyan {{ color: #00E5FF; }}
        .sky {{ color: #38BDF8; }}
        .mint {{ color: #10E59D; }}
        .violet {{ color: #C4B5FD; }}
        .gold {{ color: #FFB800; }}
      </style>
    </head>
    <body>
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="lbl">Active Valid Posts</div>
          <div class="val cyan" data-target="{total_posts}" data-fmt="int">0</div>
          <div class="sub">Cleaned &amp; verified</div>
        </div>
        <div class="kpi-card">
          <div class="lbl">Total Views</div>
          <div class="val sky" data-target="{views_m:.2f}" data-fmt="millions">0</div>
          <div class="sub">{total_views:,} raw views</div>
        </div>
        <div class="kpi-card">
          <div class="lbl">Mean Engagement Rate</div>
          <div class="val mint" data-target="{mean_er:.2f}" data-fmt="pct">0%</div>
          <div class="sub">Weighted ER: {weighted_er:.2f}%</div>
        </div>
        <div class="kpi-card">
          <div class="lbl">Median Engagement Rate</div>
          <div class="val violet" data-target="{median_er:.2f}" data-fmt="pct">0%</div>
          <div class="sub">Outlier-robust baseline</div>
        </div>
        <div class="kpi-card">
          <div class="lbl">Viral Outliers</div>
          <div class="val gold" data-target="{viral_cnt}" data-fmt="int">0</div>
          <div class="sub">IQR extreme fence hits</div>
        </div>
      </div>
      <script>
        const els = document.querySelectorAll('.val[data-target]');
        const duration = 850;
        const start = performance.now();
        function tick(now) {{
          const t = Math.min(1, (now - start) / duration);
          const ease = 1 - Math.pow(1 - t, 3);
          els.forEach(el => {{
            const target = parseFloat(el.dataset.target);
            const fmt = el.dataset.fmt;
            const cur = target * ease;
            if (fmt === 'int') el.textContent = Math.round(cur).toLocaleString();
            else if (fmt === 'millions') el.textContent = cur.toFixed(2) + 'M';
            else if (fmt === 'pct') el.textContent = cur.toFixed(2) + '%';
          }});
          if (t < 1) requestAnimationFrame(tick);
        }}
        requestAnimationFrame(tick);
      </script>
    </body>
    </html>
    """
    components.html(html_block, height=125)


def render_animated_format_leaderboard(ct_rank: pd.DataFrame) -> None:
    """Render an animated podium/bar leaderboard for top content types."""
    max_er = max(float(ct_rank["mean_er_pct"].max()), 0.1)
    rows_payload = []
    for idx, r in enumerate(ct_rank.itertuples(), start=1):
        rows_payload.append(
            {
                "rank": idx,
                "name": r.content_type,
                "mean_er": round(float(r.mean_er_pct), 2),
                "median_er": round(float(r.median_er_pct), 2),
                "posts": int(r.posts),
                "pct_w": round((float(r.mean_er_pct) / max_er) * 100.0, 1),
            }
        )
    data_json = json.dumps(rows_payload)
    height = max(290, 52 * len(rows_payload) + 32)
    html_block = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@500;700&family=JetBrains+Mono:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background: transparent; font-family: 'Outfit', system-ui, sans-serif; color: #F1F5F9; }}
        .board {{
          background: rgba(14, 22, 40, 0.85);
          border: 1px solid rgba(148, 163, 184, 0.18);
          border-radius: 14px;
          padding: 12px 16px;
        }}
        .row {{
          padding: 8px 0;
          border-bottom: 1px solid rgba(148, 163, 184, 0.09);
        }}
        .row:last-child {{ border-bottom: none; }}
        .row-top {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 6px;
          gap: 8px;
        }}
        .row-left {{
          display: flex;
          align-items: center;
          gap: 9px;
          min-width: 0;
        }}
        .badge {{
          font-family: 'JetBrains Mono', monospace;
          font-size: 0.72rem;
          font-weight: 700;
          width: 28px; height: 22px;
          flex-shrink: 0;
          display: grid; place-items: center;
          border-radius: 6px;
          background: rgba(148, 163, 184, 0.14);
          color: #CBD5E1;
        }}
        .r1 {{ background: rgba(255, 184, 0, 0.22); color: #FFB800; border: 1px solid rgba(255, 184, 0, 0.45); }}
        .r2 {{ background: rgba(0, 229, 255, 0.18); color: #00E5FF; border: 1px solid rgba(0, 229, 255, 0.4); }}
        .r3 {{ background: rgba(16, 229, 157, 0.18); color: #10E59D; border: 1px solid rgba(16, 229, 157, 0.4); }}
        .name {{ font-size: 0.9rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
        .track {{ background: #070B14; height: 10px; width: 100%; border-radius: 999px; overflow: hidden; border: 1px solid rgba(148,163,184,0.14); }}
        .fill {{
          height: 100%;
          width: 0%;
          border-radius: 999px;
          background: linear-gradient(90deg, #0284C7, #00E5FF, #10E59D);
          transition: width 0.95s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .stat {{
          font-family: 'JetBrains Mono', monospace;
          font-size: 0.78rem;
          flex-shrink: 0;
          color: #E2E8F0;
        }}
      </style>
    </head>
    <body>
      <div class="board" id="board"></div>
      <script>
        const rows = {data_json};
        const board = document.getElementById('board');
        board.innerHTML = rows.map(r => `
          <div class="row">
            <div class="row-top">
              <div class="row-left">
                <div class="badge ${{r.rank <= 3 ? 'r'+r.rank : ''}}">0${{r.rank}}</div>
                <div class="name">${{r.name}}</div>
              </div>
              <div class="stat">${{r.mean_er.toFixed(2)}}% <span style="color:#94A3B8">(${{r.posts}} posts)</span></div>
            </div>
            <div class="track"><div class="fill" data-w="${{r.pct_w}}"></div></div>
          </div>
        `).join('');
        requestAnimationFrame(() => {{
          setTimeout(() => {{
            document.querySelectorAll('.fill').forEach(el => {{
              el.style.width = el.dataset.w + '%';
            }});
          }}, 60);
        }});
      </script>
    </body>
    </html>
    """
    components.html(html_block, height=height)


def main() -> None:
    inject_global_css()
    df, q_df = load_data()

    # Sidebar Broadcast Controls
    with st.sidebar:
        st.markdown("### 🎛️ Broadcast Slicers")
        st.caption("Filter the Sports & Entertainment telemetry stream in real time.")
        domains = sorted(df["domain"].unique())
        selected_domains = st.multiselect("Domain", domains, default=domains)

        platforms = sorted(df["platform"].unique())
        selected_platforms = st.multiselect("Platform", platforms, default=platforms)

        ctypes = sorted(df["content_type"].unique())
        selected_ctypes = st.multiselect("Content Type", ctypes, default=ctypes)

        st.divider()
        st.markdown("### ⚡ Edge-Case Toggles")
        exclude_outliers = st.toggle("Exclude Viral Outliers", value=False)
        exclude_zero_views = st.toggle("Exclude Zero-View Posts", value=False)

        st.divider()
        st.markdown(
            "**Engagement Formula**\n\n"
            "`(Likes + Comments + Shares) / NULLIF(Views, 0) × 100`"
        )

    filtered = df[
        df["domain"].isin(selected_domains)
        & df["platform"].isin(selected_platforms)
        & df["content_type"].isin(selected_ctypes)
    ]
    if exclude_outliers:
        filtered = filtered[~filtered["is_viral_outlier"]]
    if exclude_zero_views:
        filtered = filtered[~filtered["is_zero_view"]]

    # Hero Broadcast Header
    st.markdown(
        """
        <div class="hero-shell">
          <div class="hero-inner">
            <div>
              <div class="live-pill"><span class="live-dot"></span> Live Arena &amp; Studio Telemetry</div>
              <h1 class="hero-title">Sports &amp; Entertainment Social Engagement</h1>
              <div class="hero-sub">Python ETL • Oracle Star Schema • Interactive Broadcast Analytics &amp; 10-Post Audit</div>
            </div>
            <div class="formula-badge">ER (%) = (Likes + Comments + Shares) / NULLIF(Views, 0) × 100</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty:
        st.warning("No posts match the current slicer selection. Adjust the sidebar filters to restore telemetry.")
        return

    # Compute dynamic KPIs & ticker highlights
    total_posts = len(filtered)
    total_views = int(filtered["views"].sum())
    total_eng = int(filtered["total_engagements"].sum())
    mean_er = float(filtered["engagement_rate_pct"].mean())
    median_er = float(filtered["engagement_rate_pct"].median())
    weighted_er = (total_eng / total_views * 100.0) if total_views > 0 else 0.0
    viral_cnt = int(filtered["is_viral_outlier"].sum())

    pos_filtered = filtered[filtered["views"] > 0]
    best_day_row = (
        pos_filtered.groupby("day_of_week_name", as_index=False)["engagement_rate_pct"].mean()
        .sort_values("engagement_rate_pct", ascending=False)
        .iloc[0]
        if not pos_filtered.empty
        else None
    )
    best_hr_row = (
        pos_filtered.groupby("hour_of_day", as_index=False)["engagement_rate_pct"].mean()
        .sort_values("engagement_rate_pct", ascending=False)
        .iloc[0]
        if not pos_filtered.empty
        else None
    )
    ct_rank = (
        filtered.groupby("content_type", as_index=False)
        .agg(
            posts=("post_id", "count"),
            mean_er_pct=("engagement_rate_pct", "mean"),
            median_er_pct=("engagement_rate_pct", "median"),
            total_views=("views", "sum"),
        )
        .sort_values("mean_er_pct", ascending=False)
    )
    top_ct_name = ct_rank.iloc[0]["content_type"]
    top_ct_er = float(ct_rank.iloc[0]["mean_er_pct"])

    ticker_items = [
        f'<span class="ticker-item"><span class="t-tag t-tag-mint">TOP FORMAT</span> #1 {html.escape(top_ct_name)} • {top_ct_er:.2f}% Mean ER</span>',
    ]
    if best_day_row is not None:
        ticker_items.append(
            f'<span class="ticker-item"><span class="t-tag t-tag-cyan">BEST DAY</span> {html.escape(str(best_day_row["day_of_week_name"]))} • {float(best_day_row["engagement_rate_pct"]):.2f}% Mean ER</span>'
        )
    if best_hr_row is not None:
        ticker_items.append(
            f'<span class="ticker-item"><span class="t-tag t-tag-cyan">PEAK HOUR</span> {int(best_hr_row["hour_of_day"]):02d}:00 UTC • {float(best_hr_row["engagement_rate_pct"]):.2f}% Mean ER</span>'
        )
    top_viral_3 = filtered.sort_values("views", ascending=False).head(3)
    for _, vr in top_viral_3.iterrows():
        ticker_items.append(
            f'<span class="ticker-item"><span class="t-tag">SPOTLIGHT</span> {html.escape(str(vr["post_id"]))}: {html.escape(str(vr["post_title"])[:36])} • {int(vr["views"]):,} views ({float(vr["engagement_rate_pct"]):.2f}% ER)</span>'
        )
    ticker_html = "".join(ticker_items * 2)
    st.markdown(
        f'<div class="ticker-wrap"><div class="ticker-track">{ticker_html}</div></div>',
        unsafe_allow_html=True,
    )

    # Animated KPI Scoreboard
    render_animated_kpi_strip(total_posts, total_views, mean_er, median_er, weighted_er, viral_cnt)

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "🏆 Overview & Formats",
            "🕒 Prime-Time Heatmap",
            "⚡ Viral & Drill-Down",
            "✅ 10-Post Audit & DQ",
        ]
    )

    with tab1:
        col_left, col_right = st.columns([1.05, 1.0])
        with col_left:
            st.subheader("Top Content Types Podium (Animated ER %)")
            render_animated_format_leaderboard(ct_rank)

        with col_right:
            st.subheader("Sports vs Entertainment Subcategories")
            sub_df = (
                filtered.groupby(["domain", "subcategory"], as_index=False)
                .agg(
                    posts=("post_id", "count"),
                    mean_er_pct=("engagement_rate_pct", "mean"),
                    total_views=("views", "sum"),
                )
                .sort_values("mean_er_pct", ascending=False)
            )
            chart_sub = (
                alt.Chart(sub_df)
                .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6)
                .encode(
                    x=alt.X("mean_er_pct:Q", title="Mean Engagement Rate (%)"),
                    y=alt.Y("subcategory:N", sort="-x", title=None),
                    color=alt.Color(
                        "domain:N",
                        scale=alt.Scale(domain=["Sports", "Entertainment"], range=["#00E5FF", "#FFB800"]),
                        title="Domain",
                    ),
                    tooltip=[
                        "domain",
                        "subcategory",
                        "posts",
                        alt.Tooltip("mean_er_pct:Q", format=".2f", title="Mean ER %"),
                        alt.Tooltip("total_views:Q", format=",", title="Total Views"),
                    ],
                )
                .properties(height=310)
                .configure_view(strokeOpacity=0)
                .configure_axis(gridColor="#1E293B", labelColor="#CBD5E1", titleColor="#94A3B8")
            )
            st.altair_chart(chart_sub, use_container_width=True)

        st.subheader("2025 Monthly Engagement Pulse")
        monthly_df = (
            filtered.groupby(["year", "month_num", "month_name"], as_index=False)
            .agg(
                mean_er_pct=("engagement_rate_pct", "mean"),
                median_er_pct=("engagement_rate_pct", "median"),
                posts=("post_id", "count"),
            )
            .sort_values(["year", "month_num"])
        )
        pulse_area = (
            alt.Chart(monthly_df)
            .mark_area(
                line={"color": "#00E5FF", "strokeWidth": 3},
                color=alt.Gradient(
                    gradient="linear",
                    stops=[
                        alt.GradientStop(color="rgba(0, 229, 255, 0.38)", offset=0),
                        alt.GradientStop(color="rgba(0, 229, 255, 0.02)", offset=1),
                    ],
                    x1=1, x2=1, y1=1, y2=0,
                ),
            )
            .encode(
                x=alt.X("month_name:N", sort=monthly_df["month_name"].tolist(), title="Month (2025)"),
                y=alt.Y("mean_er_pct:Q", title="Mean Engagement Rate (%)", scale=alt.Scale(zero=False)),
                tooltip=["month_name", "posts", alt.Tooltip("mean_er_pct:Q", format=".2f"), alt.Tooltip("median_er_pct:Q", format=".2f")],
            )
            .properties(height=250)
            .configure_view(strokeOpacity=0)
            .configure_axis(gridColor="#1E293B", labelColor="#CBD5E1", titleColor="#94A3B8")
        )
        st.altair_chart(pulse_area, use_container_width=True)

    with tab2:
        st.subheader("Prime-Time Day × Hour Heatmap (Mean Engagement Rate %)")
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        hm_df = (
            pos_filtered.groupby(["day_of_week_name", "hour_of_day"], as_index=False)
            .agg(mean_er_pct=("engagement_rate_pct", "mean"), post_count=("post_id", "count"))
        )
        heatmap = (
            alt.Chart(hm_df)
            .mark_rect(cornerRadius=3, stroke="#070B14", strokeWidth=1.2)
            .encode(
                x=alt.X("hour_of_day:O", title="Hour of Day (UTC)"),
                y=alt.Y("day_of_week_name:N", sort=day_order, title=None),
                color=alt.Color("mean_er_pct:Q", scale=alt.Scale(scheme="turbo"), title="Mean ER %"),
                tooltip=[
                    "day_of_week_name",
                    "hour_of_day",
                    "post_count",
                    alt.Tooltip("mean_er_pct:Q", format=".2f", title="Mean ER %"),
                ],
            )
            .properties(height=340)
            .configure_view(strokeOpacity=0)
            .configure_axis(labelColor="#CBD5E1", titleColor="#94A3B8")
        )
        st.altair_chart(heatmap, use_container_width=True)

        st.subheader("24-Hour Audience Engagement Curve (UTC)")
        hr_df = (
            pos_filtered.groupby("hour_of_day", as_index=False)
            .agg(mean_er_pct=("engagement_rate_pct", "mean"), posts=("post_id", "count"))
        )
        hr_chart = (
            alt.Chart(hr_df)
            .mark_line(point=alt.OverlayMarkDef(color="#FFB800", size=65), strokeWidth=3, color="#10E59D")
            .encode(
                x=alt.X("hour_of_day:O", title="Hour of Day (UTC)"),
                y=alt.Y("mean_er_pct:Q", title="Mean Engagement Rate (%)"),
                tooltip=["hour_of_day", "posts", alt.Tooltip("mean_er_pct:Q", format=".2f")],
            )
            .properties(height=230)
            .configure_view(strokeOpacity=0)
            .configure_axis(gridColor="#1E293B", labelColor="#CBD5E1", titleColor="#94A3B8")
        )
        st.altair_chart(hr_chart, use_container_width=True)

    with tab3:
        st.subheader("Top 3 High-Reach Spotlight Posts (Filtered View)")
        cards_parts = ['<div class="viral-grid">']
        for idx, (_, vr) in enumerate(top_viral_3.iterrows(), start=1):
            cards_parts.append(
                f'<div class="viral-card">'
                f'<div class="viral-rank">🏆 Spotlight #{idx} • {html.escape(str(vr["outlier_reason"]))}</div>'
                f'<div class="viral-title">{html.escape(str(vr["post_title"]))}</div>'
                f'<div class="viral-meta">{html.escape(str(vr["post_id"]))} • {html.escape(str(vr["domain"]))} / {html.escape(str(vr["content_type"]))}</div>'
                f'<div class="viral-stats"><span>👁 {int(vr["views"]):,}</span><span>❤️ {int(vr["likes"]):,}</span>'
                f'<span style="color:#10E59D;font-weight:700;">ER {float(vr["engagement_rate_pct"]):.2f}%</span></div>'
                f'</div>'
            )
        cards_parts.append("</div>")
        st.markdown("".join(cards_parts), unsafe_allow_html=True)

        st.subheader("Hierarchy Drill-Down: Subcategory → Content Type → Post")
        c_d1, c_d2 = st.columns(2)
        with c_d1:
            drill_sub = st.selectbox("Drill into Subcategory", ["All"] + sorted(filtered["subcategory"].unique()))
        drill_df = filtered if drill_sub == "All" else filtered[filtered["subcategory"] == drill_sub]
        with c_d2:
            drill_ct = st.selectbox("Drill into Content Type", ["All"] + sorted(drill_df["content_type"].unique()))
        if drill_ct != "All":
            drill_df = drill_df[drill_df["content_type"] == drill_ct]

        st.dataframe(
            drill_df[
                [
                    "post_id", "post_title", "domain", "subcategory", "content_type",
                    "day_of_week_name", "hour_of_day", "views", "likes", "comments",
                    "shares", "total_engagements", "engagement_rate_pct",
                    "is_zero_view", "is_viral_outlier",
                ]
            ].sort_values("engagement_rate_pct", ascending=False),
            use_container_width=True,
            height=340,
        )

    with tab4:
        st.subheader("Live 10-Post Engagement Rate Formula Audit")
        audit_df = df[df["post_id"].isin(BENCHMARK_IDS)].copy()
        audit_df["recomputed_er_pct"] = audit_df.apply(
            lambda r: round(((r["likes"] + r["comments"] + r["shares"]) / r["views"]) * 100.0, 4) if r["views"] > 0 else 0.0,
            axis=1,
        )
        audit_df["audit_status"] = audit_df.apply(
            lambda r: "PASS" if abs(r["recomputed_er_pct"] - r["engagement_rate_pct"]) < 1e-4 else "FAIL",
            axis=1,
        )
        st.dataframe(
            audit_df[
                [
                    "post_id", "content_type", "views", "likes", "comments", "shares",
                    "total_engagements", "recomputed_er_pct", "engagement_rate_pct",
                    "is_zero_view", "is_viral_outlier", "audit_status",
                ]
            ].sort_values("post_id"),
            use_container_width=True,
        )

        st.subheader("Quarantined Rows Ledger (Deleted / Corrupted / Duplicates)")
        st.dataframe(
            q_df[["post_id", "post_status", "views", "likes", "dq_failure_reason"]],
            use_container_width=True,
        )


if __name__ == "__main__":
    main()
