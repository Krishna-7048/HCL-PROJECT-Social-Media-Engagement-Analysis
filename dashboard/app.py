"""Sports & Entertainment Broadcast Analytics Dashboard (Streamlit).

Features:
- Dark Arena / Light Studio dynamic theme switcher
- Collapsed-by-default sidebar with dynamic inline quick-controls & metric switcher
- Animated KPI scoreboard, scrolling viral ticker, animated format podium
- Day x Hour prime-time heatmap, 24h velocity curve, viral spotlight cards,
  hierarchy drill-down, and live 10-post verification audit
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
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "cleaned" / "social_posts_cleaned.csv"
QUARANTINE_PATH = ROOT / "data" / "cleaned" / "social_posts_quarantine.csv"

BENCHMARK_IDS = [
    "POST_00001", "POST_00002", "POST_00010", "POST_00050", "POST_00100",
    "POST_ZERO_001", "POST_ZERO_002", "POST_VIRAL_001", "POST_VIRAL_002", "POST_VIRAL_003",
]

THEMES = {
    "Dark": {
        "app_bg": "radial-gradient(circle at 12% 8%, rgba(0, 229, 255, 0.08), transparent 34%), radial-gradient(circle at 88% 12%, rgba(255, 184, 0, 0.07), transparent 32%), linear-gradient(180deg, #060913 0%, #0A1020 55%, #070B14 100%)",
        "sidebar_bg": "linear-gradient(180deg, #0B1222 0%, #070B14 100%)",
        "card_bg": "rgba(15, 23, 42, 0.90)",
        "card_bg_solid": "#0E1628",
        "track_bg": "#070B14",
        "border": "rgba(148, 163, 184, 0.20)",
        "text": "#F1F5F9",
        "muted": "#94A3B8",
        "subtext": "#CBD5E1",
        "hero_inner": "linear-gradient(135deg, rgba(11, 18, 34, 0.97) 0%, rgba(16, 26, 48, 0.95) 100%)",
        "hero_title_grad": "linear-gradient(90deg, #FFFFFF 0%, #94E2FF 55%, #FFD76A 100%)",
        "formula_bg": "rgba(0, 229, 255, 0.08)",
        "formula_border": "rgba(0, 229, 255, 0.30)",
        "formula_text": "#BAE6FD",
        "cyan": "#00E5FF",
        "sky": "#38BDF8",
        "mint": "#10E59D",
        "violet": "#C4B5FD",
        "gold": "#FFB800",
        "axis_label": "#CBD5E1",
        "axis_title": "#94A3B8",
        "grid": "#1E293B",
        "hm_stroke": "#070B14",
        "tab_bg": "rgba(14, 22, 40, 0.72)",
        "tab_active_bg": "linear-gradient(90deg, rgba(0, 229, 255, 0.18), rgba(124, 58, 237, 0.18))",
        "tab_active_text": "#FFFFFF",
        "input_bg": "#0B1222",
    },
    "Light": {
        "app_bg": "radial-gradient(circle at 10% 8%, rgba(2, 132, 199, 0.08), transparent 34%), radial-gradient(circle at 90% 10%, rgba(217, 119, 6, 0.07), transparent 30%), linear-gradient(180deg, #F8FAFC 0%, #EEF4FB 55%, #F1F5F9 100%)",
        "sidebar_bg": "linear-gradient(180deg, #FFFFFF 0%, #F1F5F9 100%)",
        "card_bg": "rgba(255, 255, 255, 0.96)",
        "card_bg_solid": "#FFFFFF",
        "track_bg": "#E2E8F0",
        "border": "rgba(15, 23, 42, 0.12)",
        "text": "#0F172A",
        "muted": "#475569",
        "subtext": "#334155",
        "hero_inner": "linear-gradient(135deg, rgba(255, 255, 255, 0.98) 0%, rgba(241, 245, 249, 0.96) 100%)",
        "hero_title_grad": "linear-gradient(90deg, #0F172A 0%, #0284C7 55%, #D97706 100%)",
        "formula_bg": "rgba(2, 132, 199, 0.08)",
        "formula_border": "rgba(2, 132, 199, 0.25)",
        "formula_text": "#0369A1",
        "cyan": "#0284C7",
        "sky": "#2563EB",
        "mint": "#059669",
        "violet": "#7C3AED",
        "gold": "#D97706",
        "axis_label": "#334155",
        "axis_title": "#475569",
        "grid": "#E2E8F0",
        "hm_stroke": "#F8FAFC",
        "tab_bg": "rgba(255, 255, 255, 0.85)",
        "tab_active_bg": "linear-gradient(90deg, rgba(2, 132, 199, 0.14), rgba(124, 58, 237, 0.12))",
        "tab_active_text": "#0F172A",
        "input_bg": "#FFFFFF",
    },
}


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(DATA_PATH)
    q_df = pd.read_csv(QUARANTINE_PATH)
    return df, q_df


def inject_global_css(t: dict[str, str], is_dark: bool) -> None:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Outfit', system-ui, -apple-system, sans-serif;
        }}
        .stApp {{
            background: {t["app_bg"]};
            color: {t["text"]};
            transition: background 0.35s ease, color 0.25s ease;
        }}
        header[data-testid="stHeader"] {{
            background: transparent;
        }}
        section[data-testid="stSidebar"] {{
            background: {t["sidebar_bg"]};
            border-right: 1px solid {t["border"]};
        }}
        section[data-testid="stSidebar"] * {{
            color: {t["text"]};
        }}
        .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp span {{
            color: {t["text"]};
        }}
        div[data-testid="stExpander"] {{
            background: {t["card_bg"]};
            border: 1px solid {t["border"]};
            border-radius: 12px;
        }}
        div[data-baseweb="select"] > div {{
            background-color: {t["input_bg"]} !important;
            border-color: {t["border"]} !important;
            color: {t["text"]} !important;
        }}
        /* Animations */
        @keyframes pulseBeacon {{
            0%, 100% {{ box-shadow: 0 0 0 0 rgba(16, 229, 157, 0.75); transform: scale(1); }}
            50% {{ box-shadow: 0 0 0 8px rgba(16, 229, 157, 0); transform: scale(1.15); }}
        }}
        @keyframes gradientFlow {{
            0% {{ background-position: 0% 50%; }}
            50% {{ background-position: 100% 50%; }}
            100% {{ background-position: 0% 50%; }}
        }}
        @keyframes fadeSlideUp {{
            from {{ opacity: 0; transform: translateY(14px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes tickerMarquee {{
            0% {{ transform: translateX(0%); }}
            100% {{ transform: translateX(-50%); }}
        }}
        @keyframes shimmerSweep {{
            0% {{ transform: translateX(-120%); }}
            100% {{ transform: translateX(180%); }}
        }}

        /* Broadcast Hero Header */
        .hero-shell {{
            position: relative;
            border-radius: 16px;
            padding: 1.5px;
            background: linear-gradient(120deg, {t["cyan"]}, #7C3AED, {t["gold"]}, {t["cyan"]});
            background-size: 260% 260%;
            animation: gradientFlow 8s ease infinite, fadeSlideUp 0.55s ease-out;
            margin-bottom: 12px;
            box-shadow: {"0 10px 30px rgba(0,0,0,0.35)" if is_dark else "0 10px 26px rgba(15,23,42,0.08)"};
        }}
        .hero-inner {{
            background: {t["hero_inner"]};
            border-radius: 15px;
            padding: 18px 24px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 14px;
            overflow: hidden;
            position: relative;
        }}
        .hero-inner::after {{
            content: "";
            position: absolute;
            top: 0; left: 0; width: 45%; height: 100%;
            background: linear-gradient(90deg, transparent, {"rgba(255,255,255,0.05)" if is_dark else "rgba(255,255,255,0.45)"}, transparent);
            animation: shimmerSweep 6s ease-in-out infinite;
            pointer-events: none;
        }}
        .live-pill {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 4px 12px;
            border-radius: 999px;
            background: {"rgba(16, 229, 157, 0.12)" if is_dark else "rgba(5, 150, 105, 0.10)"};
            border: 1px solid {"rgba(16, 229, 157, 0.4)" if is_dark else "rgba(5, 150, 105, 0.35)"};
            color: {t["mint"]} !important;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 6px;
        }}
        .live-dot {{
            width: 8px; height: 8px; border-radius: 50%;
            background: {t["mint"]};
            animation: pulseBeacon 1.8s infinite;
        }}
        .hero-title {{
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            margin: 0;
            background: {t["hero_title_grad"]};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .hero-sub {{
            color: {t["muted"]} !important;
            font-size: 0.9rem;
            margin-top: 3px;
        }}
        .formula-badge {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.76rem;
            background: {t["formula_bg"]};
            border: 1px solid {t["formula_border"]};
            padding: 9px 13px;
            border-radius: 10px;
            color: {t["formula_text"]} !important;
        }}

        /* Scrolling Broadcast Ticker */
        .ticker-wrap {{
            overflow: hidden;
            background: {t["card_bg"]};
            border: 1px solid {t["border"]};
            border-radius: 10px;
            padding: 8px 0;
            margin-bottom: 12px;
            animation: fadeSlideUp 0.65s ease-out;
        }}
        .ticker-track {{
            display: flex;
            width: max-content;
            animation: tickerMarquee 32s linear infinite;
        }}
        .ticker-wrap:hover .ticker-track {{
            animation-play-state: paused;
        }}
        .ticker-item {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
            margin-right: 42px;
            font-size: 0.82rem;
            color: {t["text"]} !important;
            white-space: nowrap;
        }}
        .t-tag {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.70rem;
            font-weight: 700;
            padding: 2px 7px;
            border-radius: 5px;
            background: rgba(255, 184, 0, 0.16);
            color: {t["gold"]} !important;
        }}
        .t-tag-cyan {{
            background: rgba(0, 229, 255, 0.14);
            color: {t["cyan"]} !important;
        }}
        .t-tag-mint {{
            background: rgba(16, 229, 157, 0.14);
            color: {t["mint"]} !important;
        }}

        /* Tabs styling */
        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            background: {t["tab_bg"]};
            padding: 6px;
            border-radius: 12px;
            border: 1px solid {t["border"]};
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px;
            padding: 8px 14px;
            font-weight: 600;
            color: {t["muted"]};
        }}
        .stTabs [aria-selected="true"] {{
            background: {t["tab_active_bg"]} !important;
            color: {t["tab_active_text"]} !important;
            border: 1px solid {t["cyan"]};
        }}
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
    t: dict[str, str],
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
        body {{ background: transparent; font-family: 'Outfit', system-ui, sans-serif; color: {t["text"]}; overflow: hidden; }}
        .kpi-grid {{
          display: grid;
          grid-template-columns: repeat(5, minmax(0, 1fr));
          gap: 10px;
          padding: 4px 2px 8px;
        }}
        @media (max-width: 620px) {{ .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }} }}
        .kpi-card {{
          background: {t["card_bg"]};
          border: 1px solid {t["border"]};
          border-radius: 12px;
          padding: 12px 12px;
          position: relative;
          overflow: hidden;
          opacity: 0;
          transform: translateY(14px);
          animation: popIn 0.55s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
          transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
        }}
        .kpi-card:nth-child(1) {{ animation-delay: 0.04s; border-top: 3px solid {t["cyan"]}; }}
        .kpi-card:nth-child(2) {{ animation-delay: 0.10s; border-top: 3px solid {t["sky"]}; }}
        .kpi-card:nth-child(3) {{ animation-delay: 0.16s; border-top: 3px solid {t["mint"]}; }}
        .kpi-card:nth-child(4) {{ animation-delay: 0.22s; border-top: 3px solid {t["violet"]}; }}
        .kpi-card:nth-child(5) {{ animation-delay: 0.28s; border-top: 3px solid {t["gold"]}; }}
        .kpi-card:hover {{
          transform: translateY(-4px);
          border-color: {t["cyan"]};
          box-shadow: 0 10px 22px rgba(0, 0, 0, 0.18);
        }}
        @keyframes popIn {{ to {{ opacity: 1; transform: translateY(0); }} }}
        .lbl {{
          font-size: 0.68rem;
          text-transform: uppercase;
          letter-spacing: 0.04em;
          color: {t["muted"]};
          font-weight: 700;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }}
        .val {{
          font-family: 'JetBrains Mono', monospace;
          font-size: 1.44rem;
          font-weight: 700;
          margin: 5px 0 3px;
          letter-spacing: -0.02em;
        }}
        .sub {{
          font-size: 0.72rem;
          color: {t["subtext"]};
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }}
        .c1 {{ color: {t["cyan"]}; }}
        .c2 {{ color: {t["sky"]}; }}
        .c3 {{ color: {t["mint"]}; }}
        .c4 {{ color: {t["violet"]}; }}
        .c5 {{ color: {t["gold"]}; }}
      </style>
    </head>
    <body>
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="lbl">Active Posts</div>
          <div class="val c1" data-target="{total_posts}" data-fmt="int">0</div>
          <div class="sub">Cleaned &amp; verified</div>
        </div>
        <div class="kpi-card">
          <div class="lbl">Total Views</div>
          <div class="val c2" data-target="{views_m:.2f}" data-fmt="millions">0</div>
          <div class="sub">{total_views:,} views</div>
        </div>
        <div class="kpi-card">
          <div class="lbl">Mean Eng. Rate</div>
          <div class="val c3" data-target="{mean_er:.2f}" data-fmt="pct">0%</div>
          <div class="sub">Weighted: {weighted_er:.2f}%</div>
        </div>
        <div class="kpi-card">
          <div class="lbl">Median Eng. Rate</div>
          <div class="val c4" data-target="{median_er:.2f}" data-fmt="pct">0%</div>
          <div class="sub">Outlier-robust</div>
        </div>
        <div class="kpi-card">
          <div class="lbl">Viral Outliers</div>
          <div class="val c5" data-target="{viral_cnt}" data-fmt="int">0</div>
          <div class="sub">IQR extreme hits</div>
        </div>
      </div>
      <script>
        const els = document.querySelectorAll('.val[data-target]');
        const duration = 800;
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


def render_animated_format_leaderboard(
    ct_rank: pd.DataFrame,
    metric_col: str,
    metric_suffix: str,
    t: dict[str, str],
) -> None:
    """Render an animated podium/bar leaderboard for top content types."""
    max_val = max(float(ct_rank[metric_col].max()), 0.1)
    rows_payload = []
    for idx, r in enumerate(ct_rank.itertuples(), start=1):
        val = float(getattr(r, metric_col))
        rows_payload.append(
            {
                "rank": idx,
                "name": r.content_type,
                "val_str": f"{val / 1_000_000:.1f}M" if metric_col == "total_views" else f"{val:.2f}{metric_suffix}",
                "posts": int(r.posts),
                "pct_w": round((val / max_val) * 100.0, 1),
            }
        )
    data_json = json.dumps(rows_payload)
    height = max(295, 52 * len(rows_payload) + 32)
    html_block = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@500;700&family=JetBrains+Mono:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background: transparent; font-family: 'Outfit', system-ui, sans-serif; color: {t["text"]}; }}
        .board {{
          background: {t["card_bg"]};
          border: 1px solid {t["border"]};
          border-radius: 14px;
          padding: 12px 16px;
        }}
        .row {{ padding: 8px 0; border-bottom: 1px solid {t["border"]}; }}
        .row:last-child {{ border-bottom: none; }}
        .row-top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; gap: 8px; }}
        .row-left {{ display: flex; align-items: center; gap: 9px; min-width: 0; }}
        .badge {{
          font-family: 'JetBrains Mono', monospace;
          font-size: 0.72rem; font-weight: 700;
          width: 28px; height: 22px; flex-shrink: 0;
          display: grid; place-items: center;
          border-radius: 6px;
          background: rgba(148, 163, 184, 0.16);
          color: {t["subtext"]};
        }}
        .r1 {{ background: rgba(255, 184, 0, 0.22); color: {t["gold"]}; border: 1px solid {t["gold"]}; }}
        .r2 {{ background: rgba(0, 229, 255, 0.18); color: {t["cyan"]}; border: 1px solid {t["cyan"]}; }}
        .r3 {{ background: rgba(16, 229, 157, 0.18); color: {t["mint"]}; border: 1px solid {t["mint"]}; }}
        .name {{ font-size: 0.9rem; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
        .track {{ background: {t["track_bg"]}; height: 10px; width: 100%; border-radius: 999px; overflow: hidden; border: 1px solid {t["border"]}; }}
        .fill {{
          height: 100%; width: 0%; border-radius: 999px;
          background: linear-gradient(90deg, {t["sky"]}, {t["cyan"]}, {t["mint"]});
          transition: width 0.95s cubic-bezier(0.22, 1, 0.36, 1);
        }}
        .stat {{ font-family: 'JetBrains Mono', monospace; font-size: 0.78rem; flex-shrink: 0; color: {t["text"]}; }}
      </style>
    </head>
    <body>
      <div class="board" id="board"></div>
      <script>
        const rows = {data_json};
        document.getElementById('board').innerHTML = rows.map(r => `
          <div class="row">
            <div class="row-top">
              <div class="row-left">
                <div class="badge ${{r.rank <= 3 ? 'r'+r.rank : ''}}">0${{r.rank}}</div>
                <div class="name">${{r.name}}</div>
              </div>
              <div class="stat">${{r.val_str}} <span style="color:{t["muted"]}">(${{r.posts}} posts)</span></div>
            </div>
            <div class="track"><div class="fill" data-w="${{r.pct_w}}"></div></div>
          </div>
        `).join('');
        requestAnimationFrame(() => {{
          setTimeout(() => {{
            document.querySelectorAll('.fill').forEach(el => {{ el.style.width = el.dataset.w + '%'; }});
          }}, 60);
        }});
      </script>
    </body>
    </html>
    """
    components.html(html_block, height=height)


def render_viral_spotlight_cards(top_viral_3: pd.DataFrame, t: dict[str, str]) -> None:
    """Render the Top 3 Viral Spotlight cards inside an isolated iframe so Markdown never mangles HTML."""
    cards_payload = []
    for idx, (_, vr) in enumerate(top_viral_3.iterrows(), start=1):
        cards_payload.append(
            {
                "rank": idx,
                "reason": str(vr["outlier_reason"]),
                "title": str(vr["post_title"]),
                "post_id": str(vr["post_id"]),
                "domain": str(vr["domain"]),
                "content_type": str(vr["content_type"]),
                "views": f"{int(vr['views']):,}",
                "likes": f"{int(vr['likes']):,}",
                "er": f"{float(vr['engagement_rate_pct']):.2f}%",
            }
        )
    data_json = json.dumps(cards_payload)
    html_block = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@500;700;800&family=JetBrains+Mono:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background: transparent; font-family: 'Outfit', system-ui, sans-serif; color: {t["text"]}; }}
        .grid {{
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 12px;
          padding: 4px 2px 10px;
        }}
        @media (max-width: 540px) {{ .grid {{ grid-template-columns: 1fr; }} }}
        .card {{
          background: {t["card_bg"]};
          border: 1px solid {t["gold"]};
          border-radius: 14px;
          padding: 13px 14px;
          opacity: 0;
          transform: translateY(12px);
          animation: cardIn 0.5s ease-out forwards;
          transition: transform 0.22s ease, box-shadow 0.22s ease;
        }}
        .card:nth-child(2) {{ animation-delay: 0.08s; }}
        .card:nth-child(3) {{ animation-delay: 0.16s; }}
        .card:hover {{ transform: translateY(-4px); box-shadow: 0 10px 24px rgba(255, 184, 0, 0.16); }}
        @keyframes cardIn {{ to {{ opacity: 1; transform: translateY(0); }} }}
        .rank {{
          font-family: 'JetBrains Mono', monospace;
          font-size: 0.72rem; font-weight: 700;
          color: {t["gold"]}; text-transform: uppercase; letter-spacing: 0.05em;
        }}
        .title {{ font-size: 1rem; font-weight: 700; margin: 7px 0 6px; line-height: 1.3; min-height: 40px; }}
        .meta {{ font-size: 0.78rem; color: {t["muted"]}; margin-bottom: 10px; }}
        .stats {{
          display: flex; justify-content: space-between; align-items: center;
          font-family: 'JetBrains Mono', monospace; font-size: 0.80rem;
          border-top: 1px solid {t["border"]}; padding-top: 9px;
        }}
        .er {{ color: {t["mint"]}; font-weight: 700; }}
      </style>
    </head>
    <body>
      <div class="grid" id="grid"></div>
      <script>
        const cards = {data_json};
        const esc = s => String(s).replace(/[&<>"']/g, m => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[m]));
        document.getElementById('grid').innerHTML = cards.map(c => `
          <div class="card">
            <div class="rank">🏆 Spotlight #${{c.rank}} • ${{esc(c.reason)}}</div>
            <div class="title">${{esc(c.title)}}</div>
            <div class="meta">${{esc(c.post_id)}} • ${{esc(c.domain)}} / ${{esc(c.content_type)}}</div>
            <div class="stats">
              <span>👁 ${{c.views}}</span>
              <span>❤️ ${{c.likes}}</span>
              <span class="er">ER ${{c.er}}</span>
            </div>
          </div>
        `).join('');
      </script>
    </body>
    </html>
    """
    components.html(html_block, height=245)


def main() -> None:
    df, q_df = load_data()

    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "Dark"

    # Top Dynamic Action Strip (works even with sidebar collapsed!)
    top_c1, top_c2, top_c3, top_c4 = st.columns([1.15, 1.35, 1.2, 1.2])
    with top_c1:
        theme_choice = st.radio(
            "Theme Mode",
            options=["Dark", "Light"],
            horizontal=True,
            format_func=lambda m: "🌙 Dark" if m == "Dark" else "☀️ Light",
            key="theme_mode",
        )
    active_theme = theme_choice or "Dark"
    is_dark = active_theme == "Dark"
    t = THEMES[active_theme]
    inject_global_css(t, is_dark)

    with top_c2:
        rank_metric_label = st.selectbox(
            "Dynamic Ranking Metric",
            ["Mean Engagement Rate (%)", "Median Engagement Rate (%)", "Total Views"],
            index=0,
        )
    with top_c3:
        quick_domain = st.selectbox("Quick Domain Filter", ["All Domains", "Sports", "Entertainment"], index=0)
    with top_c4:
        quick_daypart = st.selectbox(
            "Quick Time-Slot Filter",
            ["All Time Slots"] + sorted(df["time_slot"].unique()),
            index=0,
        )

    # Sidebar Broadcast Controls (Collapsed by default; deep slicing when expanded)
    with st.sidebar:
        st.markdown("### 🎛️ Advanced Slicers")
        st.caption("Collapse or expand anytime — top dynamic controls remain available.")
        platforms = sorted(df["platform"].unique())
        selected_platforms = st.multiselect("Platform", platforms, default=platforms)

        ctypes = sorted(df["content_type"].unique())
        selected_ctypes = st.multiselect("Content Type", ctypes, default=ctypes)

        channels = sorted(df["channel_name"].unique())
        selected_channels = st.multiselect("Channel", channels, default=channels)

        st.divider()
        st.markdown("### ⚡ Edge-Case Filters")
        sb_excl_outliers = st.toggle("Sidebar: Exclude Viral Outliers", value=False)
        sb_excl_zero = st.toggle("Sidebar: Exclude Zero-View Posts", value=False)

    # Dynamic Collapsible Quick-Slicer Drawer inside main canvas
    with st.expander("⚡ Dynamic Quick-Toggles & Edge-Case Controls (Sidebar-Free)", expanded=False):
        q1, q2, q3 = st.columns([1.2, 1.2, 2.0])
        with q1:
            inline_excl_outliers = st.toggle("Exclude Viral Outliers", value=False, key="inline_excl_viral")
        with q2:
            inline_excl_zero = st.toggle("Exclude Zero-View Posts", value=False, key="inline_excl_zero")
        with q3:
            min_views = st.slider("Minimum Views Threshold", min_value=0, max_value=100_000, value=0, step=5_000)

    exclude_outliers = sb_excl_outliers or inline_excl_outliers
    exclude_zero_views = sb_excl_zero or inline_excl_zero

    # Apply all filters
    filtered = df[
        df["platform"].isin(selected_platforms)
        & df["content_type"].isin(selected_ctypes)
        & df["channel_name"].isin(selected_channels)
        & (df["views"] >= min_views)
    ]
    if quick_domain != "All Domains":
        filtered = filtered[filtered["domain"] == quick_domain]
    if quick_daypart != "All Time Slots":
        filtered = filtered[filtered["time_slot"] == quick_daypart]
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
              <div class="hero-sub">Python ETL • Oracle Star Schema • Dynamic Theme &amp; Collapsible Controls • 10-Post Audit</div>
            </div>
            <div class="formula-badge">ER (%) = (Likes + Comments + Shares) / NULLIF(Views, 0) × 100</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty:
        st.warning("No posts match the current filter selection. Adjust the top controls or sidebar slicers.")
        return

    metric_map = {
        "Mean Engagement Rate (%)": ("mean_er_pct", "%"),
        "Median Engagement Rate (%)": ("median_er_pct", "%"),
        "Total Views": ("total_views", ""),
    }
    metric_col, metric_suffix = metric_map[rank_metric_label]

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
        .sort_values(metric_col, ascending=False)
    )
    top_ct_name = ct_rank.iloc[0]["content_type"]
    top_ct_val = float(ct_rank.iloc[0][metric_col])
    top_ct_label = f"{top_ct_val / 1e6:.2f}M views" if metric_col == "total_views" else f"{top_ct_val:.2f}% ER"

    ticker_items = [
        f'<span class="ticker-item"><span class="t-tag t-tag-mint">TOP FORMAT</span> #1 {html.escape(top_ct_name)} • {top_ct_label}</span>',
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

    render_animated_kpi_strip(total_posts, total_views, mean_er, median_er, weighted_er, viral_cnt, t)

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
            st.subheader(f"Top Content Types ({rank_metric_label})")
            render_animated_format_leaderboard(ct_rank, metric_col, metric_suffix, t)

        with col_right:
            st.subheader("Sports vs Entertainment Subcategories")
            sub_df = (
                filtered.groupby(["domain", "subcategory"], as_index=False)
                .agg(
                    posts=("post_id", "count"),
                    mean_er_pct=("engagement_rate_pct", "mean"),
                    median_er_pct=("engagement_rate_pct", "median"),
                    total_views=("views", "sum"),
                )
                .sort_values(metric_col, ascending=False)
            )
            chart_sub = (
                alt.Chart(sub_df)
                .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6)
                .encode(
                    x=alt.X(f"{metric_col}:Q", title=rank_metric_label),
                    y=alt.Y("subcategory:N", sort="-x", title=None),
                    color=alt.Color(
                        "domain:N",
                        scale=alt.Scale(domain=["Sports", "Entertainment"], range=[t["cyan"], t["gold"]]),
                        title="Domain",
                    ),
                    tooltip=[
                        "domain",
                        "subcategory",
                        "posts",
                        alt.Tooltip("mean_er_pct:Q", format=".2f", title="Mean ER %"),
                        alt.Tooltip("median_er_pct:Q", format=".2f", title="Median ER %"),
                        alt.Tooltip("total_views:Q", format=",", title="Total Views"),
                    ],
                )
                .properties(height=310, background="transparent")
                .configure_view(strokeOpacity=0)
                .configure_axis(gridColor=t["grid"], labelColor=t["axis_label"], titleColor=t["axis_title"])
                .configure_legend(labelColor=t["axis_label"], titleColor=t["axis_title"])
            )
            st.altair_chart(chart_sub, use_container_width=True)

        st.subheader("2025 Monthly Engagement Pulse")
        monthly_df = (
            filtered.groupby(["year", "month_num", "month_name"], as_index=False)
            .agg(
                mean_er_pct=("engagement_rate_pct", "mean"),
                median_er_pct=("engagement_rate_pct", "median"),
                total_views=("views", "sum"),
                posts=("post_id", "count"),
            )
            .sort_values(["year", "month_num"])
        )
        pulse_area = (
            alt.Chart(monthly_df)
            .mark_area(
                line={"color": t["cyan"], "strokeWidth": 3},
                color=alt.Gradient(
                    gradient="linear",
                    stops=[
                        alt.GradientStop(color=t["cyan"], offset=0),
                        alt.GradientStop(color="rgba(0, 229, 255, 0.04)", offset=1),
                    ],
                    x1=1, x2=1, y1=1, y2=0,
                ),
                opacity=0.35,
            )
            .encode(
                x=alt.X("month_name:N", sort=monthly_df["month_name"].tolist(), title="Month (2025)"),
                y=alt.Y(f"{metric_col}:Q", title=rank_metric_label, scale=alt.Scale(zero=False)),
                tooltip=["month_name", "posts", alt.Tooltip("mean_er_pct:Q", format=".2f"), alt.Tooltip("median_er_pct:Q", format=".2f")],
            )
            .properties(height=245, background="transparent")
            .configure_view(strokeOpacity=0)
            .configure_axis(gridColor=t["grid"], labelColor=t["axis_label"], titleColor=t["axis_title"])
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
            .mark_rect(cornerRadius=3, stroke=t["hm_stroke"], strokeWidth=1.2)
            .encode(
                x=alt.X("hour_of_day:O", title="Hour of Day (UTC)"),
                y=alt.Y("day_of_week_name:N", sort=day_order, title=None),
                color=alt.Color("mean_er_pct:Q", scale=alt.Scale(scheme="turbo" if is_dark else "viridis"), title="Mean ER %"),
                tooltip=[
                    "day_of_week_name",
                    "hour_of_day",
                    "post_count",
                    alt.Tooltip("mean_er_pct:Q", format=".2f", title="Mean ER %"),
                ],
            )
            .properties(height=340, background="transparent")
            .configure_view(strokeOpacity=0)
            .configure_axis(labelColor=t["axis_label"], titleColor=t["axis_title"])
            .configure_legend(labelColor=t["axis_label"], titleColor=t["axis_title"])
        )
        st.altair_chart(heatmap, use_container_width=True)

        st.subheader("24-Hour Audience Engagement Curve (UTC)")
        hr_df = (
            pos_filtered.groupby("hour_of_day", as_index=False)
            .agg(mean_er_pct=("engagement_rate_pct", "mean"), posts=("post_id", "count"))
        )
        hr_chart = (
            alt.Chart(hr_df)
            .mark_line(point=alt.OverlayMarkDef(color=t["gold"], size=65), strokeWidth=3, color=t["mint"])
            .encode(
                x=alt.X("hour_of_day:O", title="Hour of Day (UTC)"),
                y=alt.Y("mean_er_pct:Q", title="Mean Engagement Rate (%)"),
                tooltip=["hour_of_day", "posts", alt.Tooltip("mean_er_pct:Q", format=".2f")],
            )
            .properties(height=230, background="transparent")
            .configure_view(strokeOpacity=0)
            .configure_axis(gridColor=t["grid"], labelColor=t["axis_label"], titleColor=t["axis_title"])
        )
        st.altair_chart(hr_chart, use_container_width=True)

    with tab3:
        st.subheader("Top 3 High-Reach Spotlight Posts (Filtered View)")
        render_viral_spotlight_cards(top_viral_3, t)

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
