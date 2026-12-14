"""STAGE & STADIUM // YouTube India Trending Editorial Telemetry Dashboard.

Adapted for `data/raw/INvideos.csv` (37,352 raw snapshots -> 16,305 unique
cleaned videos across 17 YouTube categories and 4 domains).
"""

from __future__ import annotations

import html
import json
import math
from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="STAGE & STADIUM // YouTube India Telemetry",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "cleaned" / "social_posts_cleaned.csv"
QUARANTINE_PATH = ROOT / "data" / "cleaned" / "social_posts_quarantine.csv"
BENCHMARK_PATH = ROOT / "data" / "cleaned" / "benchmark_10_posts.json"

THEMES = {
    "Dark": {
        "name": "Control Room",
        "app_bg": "#0C0C0E",
        "sidebar_bg": "#121216",
        "card_bg": "#16161B",
        "card_alt": "#1D1D24",
        "track_bg": "#27272F",
        "border": "#2E2E38",
        "shadow": "4px 4px 0px #000000",
        "text": "#F4F4F5",
        "muted": "#A1A1AA",
        "accent": "#FF4D2E",
        "secondary": "#22D3EE",
        "gold": "#F59E0B",
        "mint": "#34D399",
        "axis_label": "#D4D4D8",
        "axis_title": "#A1A1AA",
        "grid": "#27272F",
        "hm_stroke": "#0C0C0E",
        "input_bg": "#16161B",
    },
    "Light": {
        "name": "Ink & Paper",
        "app_bg": "#F6F3EC",
        "sidebar_bg": "#EFEAE0",
        "card_bg": "#FFFFFF",
        "card_alt": "#FAF8F3",
        "track_bg": "#E5E0D5",
        "border": "#18181B",
        "shadow": "4px 4px 0px #18181B",
        "text": "#18181B",
        "muted": "#52525B",
        "accent": "#E12D12",
        "secondary": "#1D4ED8",
        "gold": "#B45309",
        "mint": "#047857",
        "axis_label": "#18181B",
        "axis_title": "#3F3F46",
        "grid": "#E5E0D5",
        "hm_stroke": "#F6F3EC",
        "input_bg": "#FFFFFF",
    },
}


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    df = pd.read_csv(DATA_PATH)
    q_df = pd.read_csv(QUARANTINE_PATH)
    bench_ids = json.loads(BENCHMARK_PATH.read_text(encoding="utf-8")) if BENCHMARK_PATH.exists() else []
    return df, q_df, bench_ids


def fmt_views(v: float) -> str:
    if v >= 1_000_000_000:
        return f"{v / 1_000_000_000:.2f}B"
    if v >= 1_000_000:
        return f"{v / 1_000_000:.1f}M"
    return f"{v / 1_000:.1f}K"


def inject_editorial_css(t: dict[str, str], is_dark: bool) -> None:
    border_w = "1px" if is_dark else "2px"
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@400;500;700&family=IBM+Plex+Mono:wght@500;700&display=swap');

        html, body, [class*="css"] {{ font-family: 'DM Sans', system-ui, sans-serif; }}
        .stApp {{
            background-color: {t["app_bg"]};
            background-image: radial-gradient({t["grid"]} 1px, transparent 1px);
            background-size: 22px 22px;
            color: {t["text"]};
            transition: background-color 0.3s ease, color 0.25s ease;
        }}
        header[data-testid="stHeader"] {{ background: transparent; }}
        section[data-testid="stSidebar"] {{
            background: {t["sidebar_bg"]};
            border-right: {border_w} solid {t["border"]};
        }}
        .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label, .stApp span {{ color: {t["text"]}; }}
        div[data-testid="stExpander"] {{
            background: {t["card_bg"]};
            border: {border_w} solid {t["border"]};
            border-radius: 8px;
            box-shadow: {t["shadow"]};
        }}
        div[data-baseweb="select"] > div {{
            background-color: {t["input_bg"]} !important;
            border: {border_w} solid {t["border"]} !important;
            border-radius: 6px !important;
            color: {t["text"]} !important;
        }}

        @keyframes pulseSquare {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.45; transform: scale(0.85); }} }}
        @keyframes slideIn {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: translateY(0); }} }}
        @keyframes marqueeRun {{ 0% {{ transform: translateX(0%); }} 100% {{ transform: translateX(-50%); }} }}

        .masthead {{
            background: {t["card_bg"]};
            border: {border_w} solid {t["border"]};
            box-shadow: {t["shadow"]};
            border-radius: 10px;
            padding: 16px 22px;
            margin-bottom: 12px;
            animation: slideIn 0.45s ease-out;
        }}
        .masthead-meta {{
            display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px;
            font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; text-transform: uppercase;
            letter-spacing: 0.09em; color: {t["muted"]} !important;
            border-bottom: 1px solid {t["border"]}; padding-bottom: 8px; margin-bottom: 10px;
        }}
        .live-chip {{ display: inline-flex; align-items: center; gap: 7px; color: {t["accent"]} !important; font-weight: 700; }}
        .live-sq {{ width: 8px; height: 8px; background: {t["accent"]}; animation: pulseSquare 1.3s infinite; }}
        .masthead-main {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 14px; }}
        .masthead-title {{
            font-family: 'Syne', sans-serif; font-size: 1.95rem; font-weight: 800;
            line-height: 1.05; letter-spacing: -0.03em; margin: 0; color: {t["text"]} !important;
        }}
        .masthead-title span {{ color: {t["accent"]} !important; }}
        .masthead-sub {{ font-size: 0.88rem; color: {t["muted"]} !important; margin-top: 5px; }}
        .formula-stamp {{
            font-family: 'IBM Plex Mono', monospace; font-size: 0.74rem;
            padding: 7px 11px; border: 1px dashed {t["accent"]}; background: {t["card_alt"]};
            border-radius: 6px; color: {t["text"]} !important;
        }}

        .wire-bar {{
            overflow: hidden; background: {t["accent"]}; border: {border_w} solid {t["border"]};
            border-radius: 6px; padding: 6px 0; margin-bottom: 14px;
        }}
        .wire-track {{ display: flex; width: max-content; animation: marqueeRun 34s linear infinite; }}
        .wire-bar:hover .wire-track {{ animation-play-state: paused; }}
        .wire-item {{
            font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem; font-weight: 700;
            color: #FFFFFF !important; margin-right: 44px; white-space: nowrap;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px; background: {t["card_bg"]}; padding: 6px;
            border: {border_w} solid {t["border"]}; border-radius: 8px; box-shadow: {t["shadow"]};
        }}
        .stTabs [data-baseweb="tab"] {{
            border-radius: 6px; padding: 8px 14px;
            font-family: 'IBM Plex Mono', monospace; font-size: 0.80rem; font-weight: 700; color: {t["muted"]};
        }}
        .stTabs [aria-selected="true"] {{ background: {t["accent"]} !important; color: #FFFFFF !important; }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_bento_scoreboard(
    total_posts: int,
    total_views: int,
    mean_er: float,
    median_er: float,
    weighted_er: float,
    viral_cnt: int,
    side_a_name: str,
    side_b_name: str,
    side_a_er: float,
    side_b_er: float,
    side_a_views: int,
    side_b_views: int,
    t: dict[str, str],
    is_dark: bool,
) -> None:
    bw = "1px" if is_dark else "2px"
    gauge_pct = min(100.0, (mean_er / 10.0) * 100.0)
    circumference = 2 * math.pi * 46
    dash_target = circumference * (1 - gauge_pct / 100.0)
    total_duel = max(side_a_er + side_b_er, 0.01)
    a_share = round((side_a_er / total_duel) * 100.0, 1)
    b_share = round(100.0 - a_share, 1)
    views_b = total_views / 1_000_000_000.0
    views_unit = "B" if total_views >= 1_000_000_000 else "M"
    views_target = views_b if views_unit == "B" else (total_views / 1_000_000.0)

    html_block = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@500;700&family=IBM+Plex+Mono:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background: transparent; font-family: 'DM Sans', sans-serif; color: {t["text"]}; overflow: hidden; }}
        .bento {{ display: grid; grid-template-columns: 1.45fr 1fr; gap: 14px; padding: 4px 6px 8px 2px; }}
        @media (max-width: 600px) {{ .bento {{ grid-template-columns: 1fr; }} }}
        .panel {{
          background: {t["card_bg"]}; border: {bw} solid {t["border"]};
          box-shadow: {t["shadow"]}; border-radius: 10px; padding: 13px 14px;
        }}
        .left-inner {{ display: grid; grid-template-columns: 122px 1fr; gap: 12px; align-items: center; }}
        .gauge-wrap {{ position: relative; width: 118px; height: 118px; margin: 0 auto; }}
        .gauge-center {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
        .gauge-val {{ font-family: 'IBM Plex Mono', monospace; font-size: 1.32rem; font-weight: 700; color: {t["accent"]}; }}
        .gauge-lbl {{ font-size: 0.62rem; text-transform: uppercase; letter-spacing: 0.07em; color: {t["muted"]}; font-weight: 700; }}
        .mini-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }}
        .mini-tile {{
          background: {t["card_alt"]}; border: 1px solid {t["border"]};
          border-radius: 8px; padding: 8px 9px; transition: transform 0.2s ease;
        }}
        .mini-tile:hover {{ transform: translateY(-2px); }}
        .m-lbl {{ font-size: 0.62rem; text-transform: uppercase; letter-spacing: 0.04em; color: {t["muted"]}; font-weight: 700; white-space: nowrap; }}
        .m-val {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.98rem; font-weight: 700; margin-top: 2px; white-space: nowrap; }}
        .duel-head {{
          display: flex; justify-content: space-between; align-items: center;
          font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem;
          text-transform: uppercase; letter-spacing: 0.06em; color: {t["muted"]}; margin-bottom: 10px;
        }}
        .duel-names {{ display: flex; justify-content: space-between; align-items: baseline; gap: 10px; margin-bottom: 8px; }}
        .d-side {{ font-family: 'Syne', sans-serif; font-size: 0.74rem; font-weight: 800; letter-spacing: -0.01em; }}
        .d-er {{ font-family: 'IBM Plex Mono', monospace; font-size: 1.08rem; font-weight: 700; }}
        .duel-track {{
          display: flex; height: 18px; border-radius: 999px; overflow: hidden;
          border: 1px solid {t["border"]}; background: {t["track_bg"]}; margin-bottom: 10px;
        }}
        .duel-a {{ width: 0%; background: {t["secondary"]}; transition: width 0.9s cubic-bezier(0.22, 1, 0.36, 1); }}
        .duel-b {{ width: 0%; background: {t["accent"]}; transition: width 0.9s cubic-bezier(0.22, 1, 0.36, 1); }}
        .duel-foot {{ display: flex; justify-content: space-between; font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; color: {t["muted"]}; }}
      </style>
    </head>
    <body>
      <div class="bento">
        <div class="panel">
          <div class="left-inner">
            <div class="gauge-wrap">
              <svg width="118" height="118" viewBox="0 0 120 120">
                <circle cx="60" cy="60" r="46" fill="none" stroke="{t["track_bg"]}" stroke-width="11" />
                <circle id="gaugeRing" cx="60" cy="60" r="46" fill="none" stroke="{t["accent"]}" stroke-width="11"
                        stroke-linecap="round" stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{circumference:.2f}"
                        transform="rotate(-90 60 60)" style="transition: stroke-dashoffset 1s cubic-bezier(0.22,1,0.36,1);" />
              </svg>
              <div class="gauge-center">
                <div class="gauge-val" id="gVal">0.00%</div>
                <div class="gauge-lbl">Mean ER</div>
              </div>
            </div>
            <div class="mini-grid">
              <div class="mini-tile">
                <div class="m-lbl">Unique Videos</div>
                <div class="m-val" style="color:{t["secondary"]}" id="mv1">0</div>
              </div>
              <div class="mini-tile">
                <div class="m-lbl">Total Views</div>
                <div class="m-val" id="mv2">0</div>
              </div>
              <div class="mini-tile">
                <div class="m-lbl">Median / Wtd ER</div>
                <div class="m-val" style="color:{t["mint"]}">{median_er:.2f}% / {weighted_er:.2f}%</div>
              </div>
              <div class="mini-tile">
                <div class="m-lbl">Viral Outliers</div>
                <div class="m-val" style="color:{t["gold"]}" id="mv4">0</div>
              </div>
            </div>
          </div>
        </div>

        <div class="panel">
          <div class="duel-head"><span>⚔️ Domain Arena Duel</span><span>ER Share</span></div>
          <div class="duel-names">
            <div>
              <div class="d-side" style="color:{t["secondary"]}">{html.escape(side_a_name.upper())}</div>
              <div class="d-er">{side_a_er:.2f}%</div>
            </div>
            <div style="text-align:right">
              <div class="d-side" style="color:{t["accent"]}">{html.escape(side_b_name.upper())}</div>
              <div class="d-er">{side_b_er:.2f}%</div>
            </div>
          </div>
          <div class="duel-track">
            <div class="duel-a" id="dA"></div>
            <div class="duel-b" id="dB"></div>
          </div>
          <div class="duel-foot">
            <span>{fmt_views(side_a_views)} views ({a_share}%)</span>
            <span>{fmt_views(side_b_views)} views ({b_share}%)</span>
          </div>
        </div>
      </div>

      <script>
        requestAnimationFrame(() => {{
          setTimeout(() => {{
            document.getElementById('gaugeRing').style.strokeDashoffset = '{dash_target:.2f}';
            document.getElementById('dA').style.width = '{a_share}%';
            document.getElementById('dB').style.width = '{b_share}%';
          }}, 60);
        }});
        const tStart = performance.now(), dur = 800;
        function anim(now) {{
          const p = Math.min(1, (now - tStart) / dur), e = 1 - Math.pow(1 - p, 3);
          document.getElementById('gVal').textContent = ({mean_er:.4f} * e).toFixed(2) + '%';
          document.getElementById('mv1').textContent = Math.round({total_posts} * e).toLocaleString();
          document.getElementById('mv2').textContent = ({views_target:.4f} * e).toFixed(2) + '{views_unit}';
          document.getElementById('mv4').textContent = Math.round({viral_cnt} * e).toLocaleString();
          if (p < 1) requestAnimationFrame(anim);
        }}
        requestAnimationFrame(anim);
      </script>
    </body>
    </html>
    """
    components.html(html_block, height=192)


def render_editorial_podium(
    ct_rank: pd.DataFrame,
    metric_col: str,
    metric_suffix: str,
    t: dict[str, str],
    is_dark: bool,
) -> None:
    """Render top 10 categories with animated progress bars."""
    bw = "1px" if is_dark else "2px"
    top_n = ct_rank.head(10)
    max_val = max(float(top_n[metric_col].max()), 0.1)
    rows_payload = []
    for idx, r in enumerate(top_n.itertuples(), start=1):
        val = float(getattr(r, metric_col))
        rows_payload.append(
            {
                "rank": idx,
                "name": r.content_type,
                "val_str": fmt_views(val) if metric_col == "total_views" else f"{val:.2f}{metric_suffix}",
                "posts": int(r.posts),
                "pct_w": round((val / max_val) * 100.0, 1),
            }
        )
    data_json = json.dumps(rows_payload)
    height = max(310, 46 * len(rows_payload) + 34)
    html_block = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@500;700&family=IBM+Plex+Mono:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background: transparent; font-family: 'DM Sans', sans-serif; color: {t["text"]}; }}
        .box {{
          background: {t["card_bg"]}; border: {bw} solid {t["border"]};
          box-shadow: {t["shadow"]}; border-radius: 10px; padding: 10px 16px;
        }}
        .row {{ padding: 6px 0; border-bottom: 1px solid {t["border"]}; }}
        .row:last-child {{ border-bottom: none; }}
        .top {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px; gap: 8px; }}
        .left {{ display: flex; align-items: center; gap: 8px; min-width: 0; }}
        .num {{
          font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; font-weight: 700;
          padding: 2px 6px; border-radius: 4px; background: {t["card_alt"]}; border: 1px solid {t["border"]};
        }}
        .n1 {{ background: {t["accent"]}; color: #fff; border-color: {t["accent"]}; }}
        .n2 {{ background: {t["secondary"]}; color: #fff; border-color: {t["secondary"]}; }}
        .n3 {{ background: {t["gold"]}; color: #fff; border-color: {t["gold"]}; }}
        .name {{ font-weight: 700; font-size: 0.88rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
        .stat {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.76rem; flex-shrink: 0; }}
        .track {{ height: 8px; background: {t["track_bg"]}; border-radius: 4px; overflow: hidden; }}
        .fill {{ height: 100%; width: 0%; background: linear-gradient(90deg, {t["secondary"]}, {t["accent"]}); transition: width 0.95s cubic-bezier(0.22,1,0.36,1); }}
      </style>
    </head>
    <body>
      <div class="box" id="box"></div>
      <script>
        const rows = {data_json};
        document.getElementById('box').innerHTML = rows.map(r => `
          <div class="row">
            <div class="top">
              <div class="left">
                <span class="num ${{r.rank <= 3 ? 'n'+r.rank : ''}}">${{String(r.rank).padStart(2,'0')}}</span>
                <span class="name">${{r.name}}</span>
              </div>
              <span class="stat">${{r.val_str}} <span style="color:{t["muted"]}">(${{r.posts.toLocaleString()}})</span></span>
            </div>
            <div class="track"><div class="fill" data-w="${{r.pct_w}}"></div></div>
          </div>
        `).join('');
        requestAnimationFrame(() => {{
          setTimeout(() => {{
            document.querySelectorAll('.fill').forEach(el => el.style.width = el.dataset.w + '%');
          }}, 50);
        }});
      </script>
    </body>
    </html>
    """
    components.html(html_block, height=height)


def render_radial_24h_clock(hr_df: pd.DataFrame, t: dict[str, str], is_dark: bool) -> None:
    bw = "1px" if is_dark else "2px"
    hr_map = {int(r.hour_of_day): (float(r.mean_er_pct), int(r.posts)) for r in hr_df.itertuples()}
    max_er = max((v[0] for v in hr_map.values()), default=1.0)
    peak_hr = max(hr_map.items(), key=lambda kv: kv[1][0])[0] if hr_map else 3
    peak_er = hr_map.get(peak_hr, (0.0, 0))[0]

    bars_svg, labels_svg = [], []
    cx, cy, r_inner, r_max = 170, 170, 48, 128

    for h in range(24):
        er, cnt = hr_map.get(h, (0.0, 0))
        rad = math.radians((h / 24.0) * 360.0 - 90.0)
        r_outer = r_inner + (er / max_er) * (r_max - r_inner) if max_er > 0 else r_inner
        x1, y1 = cx + r_inner * math.cos(rad), cy + r_inner * math.sin(rad)
        x2, y2 = cx + r_outer * math.cos(rad), cy + r_outer * math.sin(rad)
        stroke_col = t["accent"] if h == peak_hr else (t["gold"] if 2 <= h <= 5 else t["secondary"])
        bars_svg.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke_col}" stroke-width="9" stroke-linecap="round">'
            f'<title>{h:02d}:00 UTC — {er:.2f}% ER ({cnt} videos)</title></line>'
        )
        if h % 3 == 0:
            lx, ly = cx + 146 * math.cos(rad), cy + 146 * math.sin(rad) + 4
            labels_svg.append(
                f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" fill="{t["muted"]}" '
                f'font-size="10" font-family="IBM Plex Mono, monospace" font-weight="700">{h:02d}h</text>'
            )

    html_block = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@500;700&family=IBM+Plex+Mono:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background: transparent; font-family: 'DM Sans', sans-serif; color: {t["text"]}; }}
        .wrap {{
          background: {t["card_bg"]}; border: {bw} solid {t["border"]}; box-shadow: {t["shadow"]};
          border-radius: 10px; padding: 12px 16px; display: flex; flex-wrap: wrap;
          align-items: center; justify-content: space-around; gap: 14px;
        }}
        .legend {{ font-size: 0.84rem; max-width: 250px; }}
        .legend-title {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; text-transform: uppercase; color: {t["muted"]}; margin-bottom: 6px; }}
        .peak {{ font-family: 'IBM Plex Mono', monospace; font-size: 1.50rem; font-weight: 700; color: {t["accent"]}; margin-bottom: 8px; }}
        .dot-row {{ display: flex; align-items: center; gap: 8px; margin: 5px 0; font-size: 0.82rem; }}
        .sw {{ width: 11px; height: 11px; border-radius: 3px; }}
      </style>
    </head>
    <body>
      <div class="wrap">
        <svg width="340" height="340" viewBox="0 0 340 340">
          <circle cx="170" cy="170" r="128" fill="none" stroke="{t["grid"]}" stroke-dasharray="3 4" />
          <circle cx="170" cy="170" r="88" fill="none" stroke="{t["grid"]}" stroke-dasharray="3 4" />
          <circle cx="170" cy="170" r="48" fill="none" stroke="{t["border"]}" stroke-width="1.5" />
          {''.join(bars_svg)}
          {''.join(labels_svg)}
          <text x="170" y="166" text-anchor="middle" fill="{t["text"]}" font-size="14" font-family="IBM Plex Mono" font-weight="700">{peak_hr:02d}:00</text>
          <text x="170" y="182" text-anchor="middle" fill="{t["muted"]}" font-size="9" font-family="IBM Plex Mono">PEAK UTC</text>
        </svg>
        <div class="legend">
          <div class="legend-title">24-Hour Broadcast Clock</div>
          <div class="peak">{peak_hr:02d}:00 UTC • {peak_er:.2f}%</div>
          <div class="dot-row"><span class="sw" style="background:{t["accent"]}"></span> Peak Hour ({peak_hr:02d}:00 UTC)</div>
          <div class="dot-row"><span class="sw" style="background:{t["gold"]}"></span> Morning Surge (02–05 UTC)</div>
          <div class="dot-row"><span class="sw" style="background:{t["secondary"]}"></span> Standard Hours</div>
        </div>
      </div>
    </body>
    </html>
    """
    components.html(html_block, height=375)


def render_ticket_spotlight(top_viral_3: pd.DataFrame, t: dict[str, str], is_dark: bool) -> None:
    bw = "1px" if is_dark else "2px"
    cards_payload = []
    for idx, (_, vr) in enumerate(top_viral_3.iterrows(), start=1):
        cards_payload.append(
            {
                "rank": idx,
                "title": str(vr["post_title"]),
                "post_id": str(vr["post_id"]),
                "domain": str(vr["domain"]),
                "content_type": str(vr["content_type"]),
                "views": fmt_views(float(vr["views"])),
                "likes": fmt_views(float(vr["likes"])),
                "er": f"{float(vr['engagement_rate_pct']):.2f}%",
            }
        )
    data_json = json.dumps(cards_payload)
    html_block = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@500;700&family=IBM+Plex+Mono:wght@600;700&display=swap');
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{ background: transparent; font-family: 'DM Sans', sans-serif; color: {t["text"]}; }}
        .grid {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; padding: 4px 4px 10px 2px; }}
        @media (max-width: 540px) {{ .grid {{ grid-template-columns: 1fr; }} }}
        .ticket {{
          background: {t["card_bg"]}; border: {bw} solid {t["border"]};
          border-left: 5px solid {t["accent"]}; box-shadow: {t["shadow"]};
          border-radius: 10px; padding: 13px 14px; transition: transform 0.2s ease;
        }}
        .ticket:hover {{ transform: translateY(-4px); }}
        .stub {{
          display: flex; justify-content: space-between; align-items: center;
          font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem; font-weight: 700;
          color: {t["accent"]}; text-transform: uppercase; letter-spacing: 0.05em;
          border-bottom: 1px dashed {t["border"]}; padding-bottom: 6px; margin-bottom: 8px;
        }}
        .title {{ font-weight: 700; font-size: 0.92rem; line-height: 1.28; min-height: 56px; margin-bottom: 6px; overflow: hidden; }}
        .meta {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.70rem; color: {t["muted"]}; margin-bottom: 10px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
        .stats {{
          display: flex; justify-content: space-between; align-items: center;
          font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem;
          border-top: 1px dashed {t["border"]}; padding-top: 8px;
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
          <div class="ticket">
            <div class="stub"><span>ADMIT // #0${{c.rank}}</span><span>${{esc(c.post_id)}}</span></div>
            <div class="title">${{esc(c.title.slice(0, 72))}}</div>
            <div class="meta">${{esc(c.domain)}} • ${{esc(c.content_type)}}</div>
            <div class="stats">
              <span>👁 ${{c.views}}</span>
              <span>👍 ${{c.likes}}</span>
              <span class="er">${{c.er}}</span>
            </div>
          </div>
        `).join('');
      </script>
    </body>
    </html>
    """
    components.html(html_block, height=245)


def main() -> None:
    df, q_df, bench_ids = load_data()

    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "Dark"

    c1, c2, c3, c4 = st.columns([1.25, 1.35, 1.15, 1.15])
    with c1:
        theme_choice = st.radio(
            "Editorial Theme",
            options=["Dark", "Light"],
            horizontal=True,
            format_func=lambda m: "🎛️ Control Room" if m == "Dark" else "📰 Ink & Paper",
            key="theme_mode",
        )
    active_theme = theme_choice or "Dark"
    is_dark = active_theme == "Dark"
    t = THEMES[active_theme]
    inject_editorial_css(t, is_dark)

    with c2:
        rank_metric_label = st.selectbox(
            "Dynamic Ranking Metric",
            ["Mean Engagement Rate (%)", "Median Engagement Rate (%)", "Total Views"],
            index=0,
        )
    with c3:
        domain_opts = ["All Domains"] + sorted(df["domain"].unique())
        quick_domain = st.selectbox("Arena Filter", domain_opts, index=0)
    with c4:
        quick_daypart = st.selectbox("Broadcast Slot", ["All Time Slots"] + sorted(df["time_slot"].unique()), index=0)

    with st.sidebar:
        st.markdown("### 🎛️ Pit-Wall Slicers")
        st.caption("Collapse anytime — main dynamic controls stay pinned at top.")
        ctypes = sorted(df["content_type"].unique())
        selected_ctypes = st.multiselect("YouTube Category", ctypes, default=ctypes)
        channel_query = st.text_input("Channel Name Contains", value="")
        st.divider()
        sb_excl_outliers = st.toggle("Sidebar: Exclude Viral Outliers", value=False)
        sb_excl_disabled = st.toggle("Sidebar: Exclude Ratings-Disabled", value=False)

    with st.expander("⚡ Dynamic Quick-Toggles & Thresholds (Sidebar-Free)", expanded=False):
        q1, q2, q3 = st.columns([1.2, 1.2, 2.0])
        with q1:
            inline_excl_outliers = st.toggle("Exclude Viral Outliers", value=False, key="inline_excl_viral")
        with q2:
            inline_excl_disabled = st.toggle("Exclude Ratings-Disabled", value=False, key="inline_excl_dis")
        with q3:
            min_views = st.slider("Minimum Views Cutoff", min_value=0, max_value=1_000_000, value=0, step=25_000)

    exclude_outliers = sb_excl_outliers or inline_excl_outliers
    exclude_disabled = sb_excl_disabled or inline_excl_disabled

    filtered = df[df["content_type"].isin(selected_ctypes) & (df["views"] >= min_views)]
    if channel_query.strip():
        filtered = filtered[filtered["channel_name"].str.contains(channel_query.strip(), case=False, na=False)]
    if quick_domain != "All Domains":
        filtered = filtered[filtered["domain"] == quick_domain]
    if quick_daypart != "All Time Slots":
        filtered = filtered[filtered["time_slot"] == quick_daypart]
    if exclude_outliers:
        filtered = filtered[~filtered["is_viral_outlier"]]
    if exclude_disabled:
        filtered = filtered[~filtered["ratings_disabled"]]

    st.markdown(
        f"""
        <div class="masthead">
          <div class="masthead-meta">
            <span class="live-chip"><span class="live-sq"></span> STAGE &amp; STADIUM // YOUTUBE INDIA TELEMETRY (INvideos.csv)</span>
            <span>EDITION: {html.escape(t["name"].upper())} • {len(df):,} UNIQUE VIDEOS</span>
          </div>
          <div class="masthead-main">
            <div>
              <h1 class="masthead-title">YOUTUBE INDIA <span>TRENDING</span> ENGAGEMENT</h1>
              <div class="masthead-sub">37,352 Trending Snapshots → {len(df):,} Unique Videos • Python ETL • Oracle Star Schema • 10-Video Audit</div>
            </div>
            <div class="formula-stamp">ER = (Likes + Dislikes + Comments) / NULLIF(Views, 0) × 100</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered.empty:
        st.warning("No videos match the current filters. Reset the top bar or sidebar slicers.")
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

    # Dynamic Top 2 Domain Duel (or Sports & Gaming vs Entertainment if both exist)
    dom_stats = (
        filtered.groupby("domain", as_index=False)
        .agg(mean_er=("engagement_rate_pct", "mean"), views=("views", "sum"))
        .sort_values("views", ascending=False)
    )
    if set(["Sports & Gaming", "Entertainment"]).issubset(set(dom_stats["domain"])):
        row_a = dom_stats[dom_stats["domain"] == "Sports & Gaming"].iloc[0]
        row_b = dom_stats[dom_stats["domain"] == "Entertainment"].iloc[0]
    elif len(dom_stats) >= 2:
        row_a, row_b = dom_stats.iloc[0], dom_stats.iloc[1]
    else:
        row_a = row_b = dom_stats.iloc[0]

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
    top_ct_lbl = f"{fmt_views(top_ct_val)} views" if metric_col == "total_views" else f"{top_ct_val:.2f}% ER"

    wire_items = [f'<span class="wire-item">★ #1 CATEGORY: {html.escape(top_ct_name.upper())} ({top_ct_lbl})</span>']
    if best_day_row is not None:
        wire_items.append(f'<span class="wire-item">📅 PEAK DAY: {html.escape(str(best_day_row["day_of_week_name"]).upper())} ({float(best_day_row["engagement_rate_pct"]):.2f}% ER)</span>')
    if best_hr_row is not None:
        wire_items.append(f'<span class="wire-item">🕒 PEAK HOUR: {int(best_hr_row["hour_of_day"]):02d}:00 UTC ({float(best_hr_row["engagement_rate_pct"]):.2f}% ER)</span>')
    top_viral_3 = filtered.sort_values("views", ascending=False).head(3)
    for _, vr in top_viral_3.iterrows():
        wire_items.append(f'<span class="wire-item">🔥 {html.escape(str(vr["post_id"]))}: {html.escape(str(vr["post_title"])[:32])} • {fmt_views(float(vr["views"]))} VIEWS</span>')
    st.markdown(f'<div class="wire-bar"><div class="wire-track">{"".join(wire_items * 2)}</div></div>', unsafe_allow_html=True)

    render_bento_scoreboard(
        total_posts, total_views, mean_er, median_er, weighted_er, viral_cnt,
        str(row_a["domain"]), str(row_b["domain"]),
        float(row_a["mean_er"]), float(row_b["mean_er"]),
        int(row_a["views"]), int(row_b["views"]),
        t, is_dark,
    )

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "⚡ Format Arena",
            "🕒 Prime-Time Radar",
            "🎟️ Viral Box-Office",
            "✅ 10-Post Audit & DQ",
        ]
    )

    with tab1:
        col_left, col_right = st.columns([1.0, 1.15])
        with col_left:
            st.subheader(f"Top 10 Categories ({rank_metric_label})")
            render_editorial_podium(ct_rank, metric_col, metric_suffix, t, is_dark)

        with col_right:
            st.subheader("Efficiency vs. Reach Quadrant (Bubble Size = Videos)")
            bubble_df = (
                filtered.groupby(["domain", "content_type"], as_index=False)
                .agg(
                    posts=("post_id", "count"),
                    mean_er_pct=("engagement_rate_pct", "mean"),
                    median_er_pct=("engagement_rate_pct", "median"),
                    total_views=("views", "sum"),
                )
            )
            bubble_df["views_m"] = bubble_df["total_views"] / 1_000_000.0
            y_field = "median_er_pct" if metric_col == "median_er_pct" else "mean_er_pct"
            bubble = (
                alt.Chart(bubble_df)
                .mark_circle(opacity=0.88, stroke=t["border"], strokeWidth=1.5)
                .encode(
                    x=alt.X("views_m:Q", title="Total Views (Millions)"),
                    y=alt.Y(f"{y_field}:Q", title="Engagement Rate (%)", scale=alt.Scale(zero=False)),
                    size=alt.Size("posts:Q", scale=alt.Scale(range=[140, 1100]), title="Video Volume"),
                    color=alt.Color(
                        "domain:N",
                        scale=alt.Scale(
                            domain=["Sports & Gaming", "Entertainment", "News & Education", "Lifestyle & Creators"],
                            range=[t["secondary"], t["accent"], t["mint"], t["gold"]],
                        ),
                        title="Domain",
                    ),
                    tooltip=[
                        "domain", "content_type", "posts",
                        alt.Tooltip("views_m:Q", format=",.1f", title="Views (M)"),
                        alt.Tooltip("mean_er_pct:Q", format=".2f", title="Mean ER %"),
                        alt.Tooltip("median_er_pct:Q", format=".2f", title="Median ER %"),
                    ],
                )
                .properties(height=360, background="transparent")
                .configure_view(strokeOpacity=0)
                .configure_axis(gridColor=t["grid"], labelColor=t["axis_label"], titleColor=t["axis_title"])
                .configure_legend(labelColor=t["axis_label"], titleColor=t["axis_title"])
            )
            st.altair_chart(bubble, use_container_width=True)

        st.subheader("Monthly Engagement Trajectory (2017–2018)")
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
        line_chart = (
            alt.Chart(monthly_df)
            .mark_line(point=alt.OverlayMarkDef(color=t["accent"], size=70), strokeWidth=3, color=t["secondary"])
            .encode(
                x=alt.X("month_name:N", sort=monthly_df["month_name"].tolist(), title="Publish Month"),
                y=alt.Y(f"{metric_col}:Q", title=rank_metric_label, scale=alt.Scale(zero=False)),
                tooltip=["month_name", "posts", alt.Tooltip("mean_er_pct:Q", format=".2f"), alt.Tooltip("median_er_pct:Q", format=".2f")],
            )
            .properties(height=230, background="transparent")
            .configure_view(strokeOpacity=0)
            .configure_axis(gridColor=t["grid"], labelColor=t["axis_label"], titleColor=t["axis_title"])
        )
        st.altair_chart(line_chart, use_container_width=True)

    with tab2:
        st.subheader("24-Hour Broadcast Clock (UTC Engagement Intensity)")
        hr_df = (
            pos_filtered.groupby("hour_of_day", as_index=False)
            .agg(mean_er_pct=("engagement_rate_pct", "mean"), posts=("post_id", "count"))
        )
        render_radial_24h_clock(hr_df, t, is_dark)

        st.subheader("Day × Hour Scheduling Matrix (Mean ER %)")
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
                color=alt.Color("mean_er_pct:Q", scale=alt.Scale(scheme="inferno" if is_dark else "orangered"), title="Mean ER %"),
                tooltip=["day_of_week_name", "hour_of_day", "post_count", alt.Tooltip("mean_er_pct:Q", format=".2f")],
            )
            .properties(height=320, background="transparent")
            .configure_view(strokeOpacity=0)
            .configure_axis(labelColor=t["axis_label"], titleColor=t["axis_title"])
            .configure_legend(labelColor=t["axis_label"], titleColor=t["axis_title"])
        )
        st.altair_chart(heatmap, use_container_width=True)

    with tab3:
        st.subheader("Viral Box-Office Ticket Stubs (Top 3 Filtered Videos)")
        render_ticket_spotlight(top_viral_3, t, is_dark)

        st.subheader("Editorial Drill-Down: Domain → Category → Top 250 Videos")
        d1, d2 = st.columns(2)
        with d1:
            drill_dom = st.selectbox("Drill into Domain", ["All"] + sorted(filtered["domain"].unique()))
        drill_df = filtered if drill_dom == "All" else filtered[filtered["domain"] == drill_dom]
        with d2:
            drill_ct = st.selectbox("Drill into Category", ["All"] + sorted(drill_df["content_type"].unique()))
        if drill_ct != "All":
            drill_df = drill_df[drill_df["content_type"] == drill_ct]

        st.dataframe(
            drill_df[
                [
                    "post_id", "post_title", "channel_name", "domain", "content_type",
                    "day_of_week_name", "hour_of_day", "views", "likes", "dislikes",
                    "comments", "total_engagements", "engagement_rate_pct",
                    "ratings_disabled", "is_viral_outlier",
                ]
            ].sort_values("views", ascending=False).head(250),
            use_container_width=True,
            height=340,
        )

    with tab4:
        st.subheader("Live 10-Video Engagement Rate Formula Audit")
        audit_df = df[df["post_id"].isin(bench_ids)].copy() if bench_ids else df.head(10).copy()
        audit_df["recomputed_er_pct"] = audit_df.apply(
            lambda r: round(((r["likes"] + r["dislikes"] + r["comments"]) / r["views"]) * 100.0, 4) if r["views"] > 0 else 0.0,
            axis=1,
        )
        audit_df["audit_status"] = audit_df.apply(
            lambda r: "PASS" if abs(r["recomputed_er_pct"] - r["engagement_rate_pct"]) < 1e-4 else "FAIL",
            axis=1,
        )
        st.dataframe(
            audit_df[
                [
                    "post_id", "post_title", "content_type", "views", "likes", "dislikes", "comments",
                    "total_engagements", "recomputed_er_pct", "engagement_rate_pct",
                    "ratings_disabled", "is_viral_outlier", "audit_status",
                ]
            ].sort_values("views", ascending=False),
            use_container_width=True,
        )

        st.subheader(f"Quarantined Records Summary & Sample ({len(q_df):,} Defective Rows)")
        q_summary = q_df["dq_failure_reason"].value_counts().reset_index()
        q_summary.columns = ["dq_failure_reason", "quarantined_rows"]
        st.dataframe(q_summary, use_container_width=True)
        st.dataframe(q_df[["post_id", "post_title", "views", "likes", "dq_failure_reason"]].head(100), use_container_width=True)


if __name__ == "__main__":
    main()
