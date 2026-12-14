"""Builds a zero-dependency standalone interactive HTML dashboard
(`dashboard/interactive_dashboard.html`) with Dark/Light mode toggle,
collapsible dynamic slicers, and smooth animations.
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd


def build_html(cleaned_csv: Path, quarantine_csv: Path, out_html: Path) -> None:
    df = pd.read_csv(cleaned_csv)
    q_df = pd.read_csv(quarantine_csv)

    cols = [
        "post_id", "post_title", "domain", "subcategory", "platform",
        "content_type", "day_of_week_num", "day_of_week_name", "hour_of_day",
        "views", "likes", "comments", "shares", "total_engagements",
        "engagement_rate_pct", "is_zero_view", "is_viral_outlier", "outlier_reason",
    ]
    records = df[cols].to_dict(orient="records")
    q_records = q_df[["post_id", "post_status", "views", "likes", "dq_failure_reason"]].fillna("NULL").to_dict(orient="records")
    payload = json.dumps({"posts": records, "quarantine": q_records})

    html_doc = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>ArenaPulse — Sports &amp; Entertainment Social Engagement</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: radial-gradient(circle at 12% 8%, rgba(0,229,255,0.09), transparent 34%),
            radial-gradient(circle at 88% 12%, rgba(255,184,0,0.08), transparent 32%), #070b14;
      --card: rgba(16, 24, 44, 0.88); --border: rgba(148, 163, 184, 0.18);
      --text: #f1f5f9; --muted: #94a3b8; --cyan: #00e5ff;
      --mint: #10e59d; --gold: #ffb800; --rose: #fb7185; --track: #070b14;
      --hero: linear-gradient(135deg, #0b1222, #101a30); --input: #070b14;
    }}
    html[data-theme="light"] {{
      --bg: radial-gradient(circle at 12% 8%, rgba(2,132,199,0.08), transparent 34%),
            radial-gradient(circle at 88% 12%, rgba(217,119,6,0.07), transparent 32%), #f1f5f9;
      --card: rgba(255, 255, 255, 0.96); --border: rgba(15, 23, 42, 0.12);
      --text: #0f172a; --muted: #475569; --cyan: #0284c7;
      --mint: #059669; --gold: #d97706; --rose: #e11d48; --track: #e2e8f0;
      --hero: linear-gradient(135deg, #ffffff, #f8fafc); --input: #ffffff;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: 'Outfit', system-ui, sans-serif; color: var(--text); background: var(--bg); transition: background 0.3s ease, color 0.25s ease; }}
    @keyframes pulseDot {{ 0%,100% {{ box-shadow: 0 0 0 0 rgba(16,229,157,0.7); }} 50% {{ box-shadow: 0 0 0 8px rgba(16,229,157,0); }} }}
    @keyframes gradFlow {{ 0% {{ background-position: 0% 50%; }} 50% {{ background-position: 100% 50%; }} 100% {{ background-position: 0% 50%; }} }}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes marquee {{ 0% {{ transform: translateX(0%); }} 100% {{ transform: translateX(-50%); }} }}

    .layout {{ display: flex; min-height: 100vh; }}
    .sidebar {{
      width: 280px; flex-shrink: 0; background: var(--card); border-right: 1px solid var(--border);
      padding: 20px 16px; transition: width 0.28s ease, padding 0.28s ease, opacity 0.25s ease; overflow: hidden;
    }}
    .sidebar.collapsed {{ width: 0; padding: 20px 0; opacity: 0; border-right: none; }}
    .main {{ flex: 1; min-width: 0; max-width: 1400px; margin: 0 auto; padding: 18px 26px 44px; }}
    .topbar {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 12px; }}
    .btn {{
      background: var(--card); color: var(--text); border: 1px solid var(--border); border-radius: 9px;
      padding: 7px 13px; cursor: pointer; font-family: inherit; font-weight: 600; font-size: 0.84rem;
    }}
    .btn:hover {{ border-color: var(--cyan); }}
    .hero-border {{
      padding: 1.5px; border-radius: 16px; margin-bottom: 12px;
      background: linear-gradient(120deg, #00e5ff, #7c3aed, #ffb800, #00e5ff);
      background-size: 250% 250%; animation: gradFlow 8s ease infinite, fadeUp 0.5s ease-out;
    }}
    header {{
      background: var(--hero); border-radius: 15px;
      padding: 18px 24px; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 14px;
    }}
    .live-badge {{
      display: inline-flex; align-items: center; gap: 8px; font-size: 0.72rem; font-weight: 700;
      letter-spacing: 0.08em; text-transform: uppercase; color: var(--mint);
      background: rgba(16,229,157,0.12); border: 1px solid rgba(16,229,157,0.35);
      padding: 4px 10px; border-radius: 999px; margin-bottom: 6px;
    }}
    .dot {{ width: 8px; height: 8px; border-radius: 50%; background: var(--mint); animation: pulseDot 1.8s infinite; }}
    h1 {{ margin: 0; font-size: 1.65rem; font-weight: 800; }}
    .sub {{ color: var(--muted); font-size: 0.86rem; margin-top: 3px; }}
    .formula {{ font-family: 'JetBrains Mono', monospace; font-size: 0.76rem; color: var(--cyan); background: rgba(0,229,255,0.08); border: 1px solid var(--border); padding: 8px 12px; border-radius: 10px; }}
    .ticker-wrap {{ overflow: hidden; background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 8px 0; margin-bottom: 14px; }}
    .ticker-track {{ display: flex; width: max-content; animation: marquee 28s linear infinite; }}
    .ticker-wrap:hover .ticker-track {{ animation-play-state: paused; }}
    .ticker-item {{ margin-right: 40px; font-size: 0.84rem; white-space: nowrap; }}
    label {{ display: block; font-size: 0.76rem; color: var(--muted); margin: 10px 0 4px; font-weight: 600; }}
    select {{ width: 100%; background: var(--input); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; font-family: inherit; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 18px; }}
    .kpi {{ background: var(--card); border: 1px solid var(--border); border-top: 3px solid var(--cyan); border-radius: 12px; padding: 14px 16px; transition: transform 0.22s ease; }}
    .kpi:hover {{ transform: translateY(-4px); }}
    .kpi .label {{ font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); font-weight: 700; }}
    .kpi .val {{ font-family: 'JetBrains Mono', monospace; font-size: 1.5rem; font-weight: 700; margin-top: 5px; color: var(--cyan); }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 18px; }}
    @media (max-width: 960px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
    .panel {{ background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 18px; }}
    .panel h2 {{ margin: 0 0 14px; font-size: 1.02rem; }}
    .bar-row {{ margin: 10px 0; font-size: 0.86rem; }}
    .bar-top {{ display: flex; justify-content: space-between; margin-bottom: 5px; }}
    .bar-track {{ background: var(--track); border-radius: 999px; height: 10px; overflow: hidden; }}
    .bar-fill {{ height: 100%; background: linear-gradient(90deg, #0284c7, #00e5ff, #10e59d); border-radius: 999px; transition: width 0.75s cubic-bezier(0.22,1,0.36,1); }}
    .heatmap-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
    th, td {{ padding: 7px 8px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ color: var(--muted); font-weight: 600; }}
    .hm-cell {{ text-align: center; font-size: 0.72rem; border-radius: 3px; color: #070b14; font-weight: 700; font-family: 'JetBrains Mono', monospace; }}
    .pill {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.72rem; font-weight: 700; }}
    .pill-viral {{ background: rgba(255, 184, 0, 0.2); color: var(--gold); }}
    .pill-zero {{ background: rgba(251, 113, 133, 0.2); color: var(--rose); }}
    .pill-ok {{ background: rgba(16, 229, 157, 0.16); color: var(--mint); }}
  </style>
</head>
<body>
<div class="layout">
  <aside class="sidebar collapsed" id="sidebar">
    <h3 style="margin-top:0">🎛️ Slicers</h3>
    <label>Domain</label><select id="selDomain"><option value="ALL">All Domains</option></select>
    <label>Platform</label><select id="selPlatform"><option value="ALL">All Platforms</option></select>
    <label>Content Type</label><select id="selContent"><option value="ALL">All Content Types</option></select>
    <label>Subcategory</label><select id="selSubcat"><option value="ALL">All Subcategories</option></select>
    <label style="margin-top:14px;cursor:pointer;"><input type="checkbox" id="chkExclViral" /> Exclude Viral Outliers</label>
    <label style="cursor:pointer;"><input type="checkbox" id="chkExclZero" /> Exclude Zero-View Posts</label>
  </aside>
  <main class="main">
    <div class="topbar">
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <button class="btn" id="btnSidebar">☰ Toggle Slicers</button>
        <select id="selMetric" style="width:auto;padding:7px 11px;">
          <option value="mean">Rank by Mean ER %</option>
          <option value="median">Rank by Median ER %</option>
          <option value="views">Rank by Total Views</option>
        </select>
      </div>
      <button class="btn" id="btnTheme">☀️ Light Studio</button>
    </div>

    <div class="hero-border">
      <header>
        <div>
          <div class="live-badge"><span class="dot"></span> ArenaPulse Broadcast Analytics</div>
          <h1>Sports &amp; Entertainment Social Media Engagement</h1>
          <div class="sub">Dynamic Dark/Light Theme • Collapsible Slicers • Prime-Time Heatmap • 10-Post Audit</div>
        </div>
        <div class="formula">(Likes + Comments + Shares) / NULLIF(Views, 0) × 100</div>
      </header>
    </div>

    <div class="ticker-wrap"><div class="ticker-track" id="tickerTrack"></div></div>
    <div class="kpis" id="kpiRow"></div>

    <div class="grid-2">
      <div class="panel"><h2>🏆 Top Content Types Ranked</h2><div id="contentRankBars"></div></div>
      <div class="panel"><h2>📅 Best Posting Day Ranked</h2><div id="dayRankBars"></div></div>
    </div>

    <div class="panel" style="margin-bottom:18px;">
      <h2>🕒 Prime-Time Posting Day × Hour Heatmap (UTC Mean ER %)</h2>
      <div class="heatmap-wrap" id="heatmapTable"></div>
    </div>

    <div class="grid-2">
      <div class="panel"><h2>✅ 10-Post Live Verification Benchmark</h2><div style="overflow-x:auto;"><table id="auditTable"></table></div></div>
      <div class="panel"><h2>🛡️ Quarantined Records Ledger</h2><div style="overflow-x:auto;"><table id="quarantineTable"></table></div></div>
    </div>

    <div class="panel">
      <h2>🔍 Top Filtered Posts (Drill-Down Top 25 by ER %)</h2>
      <div style="overflow-x:auto;"><table id="drillTable"></table></div>
    </div>
  </main>
</div>

<script>
const DATA = {payload};
const DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
const BENCHMARK_IDS = new Set([
  "POST_00001","POST_00002","POST_00010","POST_00050","POST_00100",
  "POST_ZERO_001","POST_ZERO_002","POST_VIRAL_001","POST_VIRAL_002","POST_VIRAL_003"
]);

document.getElementById("btnSidebar").addEventListener("click", () => {{
  document.getElementById("sidebar").classList.toggle("collapsed");
}});
document.getElementById("btnTheme").addEventListener("click", () => {{
  const root = document.documentElement;
  const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
  root.setAttribute("data-theme", next);
  document.getElementById("btnTheme").textContent = next === "dark" ? "☀️ Light Studio" : "🌙 Dark Arena";
}});

function populateSelect(id, values) {{
  const el = document.getElementById(id);
  [...new Set(values)].sort().forEach(v => {{
    const opt = document.createElement("option");
    opt.value = v; opt.textContent = v; el.appendChild(opt);
  }});
}}
populateSelect("selDomain", DATA.posts.map(p => p.domain));
populateSelect("selPlatform", DATA.posts.map(p => p.platform));
populateSelect("selContent", DATA.posts.map(p => p.content_type));
populateSelect("selSubcat", DATA.posts.map(p => p.subcategory));

function median(arr) {{
  if (!arr.length) return 0;
  const s = [...arr].sort((a,b) => a - b);
  const mid = Math.floor(s.length / 2);
  return s.length % 2 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
}}

function animateVal(el, target, fmt) {{
  const start = performance.now(), dur = 600;
  function step(now) {{
    const t = Math.min(1, (now - start) / dur), ease = 1 - Math.pow(1 - t, 3), cur = target * ease;
    if (fmt === "int") el.textContent = Math.round(cur).toLocaleString();
    else if (fmt === "mil") el.textContent = cur.toFixed(2) + "M";
    else el.textContent = cur.toFixed(2) + "%";
    if (t < 1) requestAnimationFrame(step);
  }}
  requestAnimationFrame(step);
}}

function render() {{
  const dom = document.getElementById("selDomain").value;
  const plat = document.getElementById("selPlatform").value;
  const ct = document.getElementById("selContent").value;
  const sub = document.getElementById("selSubcat").value;
  const metric = document.getElementById("selMetric").value;
  const exclViral = document.getElementById("chkExclViral").checked;
  const exclZero = document.getElementById("chkExclZero").checked;

  const rows = DATA.posts.filter(p =>
    (dom === "ALL" || p.domain === dom) &&
    (plat === "ALL" || p.platform === plat) &&
    (ct === "ALL" || p.content_type === ct) &&
    (sub === "ALL" || p.subcategory === sub) &&
    (!exclViral || !p.is_viral_outlier) &&
    (!exclZero || !p.is_zero_view)
  );

  const totalViews = rows.reduce((s,r) => s + r.views, 0);
  const totalEng = rows.reduce((s,r) => s + r.total_engagements, 0);
  const meanER = rows.length ? rows.reduce((s,r) => s + r.engagement_rate_pct, 0) / rows.length : 0;
  const medER = median(rows.map(r => r.engagement_rate_pct));
  const weightedER = totalViews > 0 ? (totalEng / totalViews) * 100 : 0;
  const viralCnt = rows.filter(r => r.is_viral_outlier).length;

  document.getElementById("kpiRow").innerHTML = `
    <div class="kpi"><div class="label">Active Posts</div><div class="val" id="kv1">0</div></div>
    <div class="kpi"><div class="label">Total Views</div><div class="val" id="kv2">0</div></div>
    <div class="kpi"><div class="label">Mean ER %</div><div class="val" id="kv3" style="color:var(--mint)">0%</div></div>
    <div class="kpi"><div class="label">Median ER %</div><div class="val" id="kv4">0%</div></div>
    <div class="kpi"><div class="label">Weighted ER %</div><div class="val" id="kv5">0%</div></div>
    <div class="kpi"><div class="label">Viral Outliers</div><div class="val" id="kv6" style="color:var(--gold)">0</div></div>
  `;
  animateVal(document.getElementById("kv1"), rows.length, "int");
  animateVal(document.getElementById("kv2"), totalViews / 1e6, "mil");
  animateVal(document.getElementById("kv3"), meanER, "pct");
  animateVal(document.getElementById("kv4"), medER, "pct");
  animateVal(document.getElementById("kv5"), weightedER, "pct");
  animateVal(document.getElementById("kv6"), viralCnt, "int");

  const aggGroup = (arr) => {{
    const mean = arr.reduce((a,b) => a + b.engagement_rate_pct, 0) / arr.length;
    const med = median(arr.map(x => x.engagement_rate_pct));
    const views = arr.reduce((a,b) => a + b.views, 0);
    const val = metric === "views" ? views : (metric === "median" ? med : mean);
    const lbl = metric === "views" ? (views/1e6).toFixed(1) + "M" : val.toFixed(2) + "%";
    return {{ val, lbl, count: arr.length }};
  }};

  const ctMap = {{}};
  rows.forEach(r => {{ (ctMap[r.content_type] = ctMap[r.content_type] || []).push(r); }});
  const ctSorted = Object.entries(ctMap).map(([k,v]) => ({{ name: k, ...aggGroup(v) }})).sort((a,b) => b.val - a.val);
  const maxCt = Math.max(...ctSorted.map(x => x.val), 1);
  document.getElementById("contentRankBars").innerHTML = ctSorted.map((x, idx) => `
    <div class="bar-row"><div class="bar-top"><span>#${{idx+1}} ${{x.name}}</span><span>${{x.lbl}} (${{x.count}})</span></div><div class="bar-track"><div class="bar-fill" style="width:${{(x.val/maxCt*100).toFixed(1)}}%"></div></div></div>
  `).join("");

  const dayMap = {{}};
  rows.filter(r => r.views > 0).forEach(r => {{ (dayMap[r.day_of_week_name] = dayMap[r.day_of_week_name] || []).push(r); }});
  const daySorted = Object.entries(dayMap).map(([k,v]) => ({{ name: k, ...aggGroup(v) }})).sort((a,b) => b.val - a.val);
  const maxDay = Math.max(...daySorted.map(x => x.val), 1);
  document.getElementById("dayRankBars").innerHTML = daySorted.map((x, idx) => `
    <div class="bar-row"><div class="bar-top"><span>#${{idx+1}} ${{x.name}}</span><span>${{x.lbl}} (${{x.count}})</span></div><div class="bar-track"><div class="bar-fill" style="width:${{(x.val/maxDay*100).toFixed(1)}}%;background:linear-gradient(90deg,#059669,#10e59d)"></div></div></div>
  `).join("");

  const top3 = [...rows].sort((a,b) => b.views - a.views).slice(0, 3);
  const tItems = [
    ctSorted[0] ? `<span class="ticker-item">🏆 <strong>#1 Format:</strong> ${{ctSorted[0].name}} (${{ctSorted[0].lbl}})</span>` : "",
    daySorted[0] ? `<span class="ticker-item">📅 <strong>Best Day:</strong> ${{daySorted[0].name}} (${{daySorted[0].lbl}})</span>` : "",
    ...top3.map(v => `<span class="ticker-item">⚡ <strong>${{v.post_id}}:</strong> ${{v.post_title}} — ${{v.views.toLocaleString()}} views</span>`)
  ].join("");
  document.getElementById("tickerTrack").innerHTML = tItems + tItems;

  const grid = {{}};
  rows.filter(r => r.views > 0).forEach(r => {{ const k = r.day_of_week_name + "|" + r.hour_of_day; (grid[k] = grid[k] || []).push(r.engagement_rate_pct); }});
  let hmHtml = "<table><thead><tr><th>Day \\ Hr</th>";
  for (let h=0; h<24; h++) hmHtml += `<th>${{String(h).padStart(2,'0')}}</th>`;
  hmHtml += "</tr></thead><tbody>";
  DAYS.forEach(d => {{
    hmHtml += `<tr><td><strong>${{d.slice(0,3)}}</strong></td>`;
    for (let h=0; h<24; h++) {{
      const vals = grid[d + "|" + h] || [];
      if (!vals.length) hmHtml += `<td class="hm-cell" style="background:var(--track);color:var(--muted);">-</td>`;
      else {{
        const avg = vals.reduce((a,b)=>a+b,0)/vals.length;
        const norm = Math.min(1, Math.max(0, (avg - 2.5) / 7.5));
        const hue = Math.round(195 - norm * 150);
        hmHtml += `<td class="hm-cell" style="background:hsl(${{hue}}, 85%, ${{Math.round(45 + norm*18)}}%)" title="${{d}} ${{h}}:00 UTC — ${{avg.toFixed(2)}}% (${{vals.length}} posts)">${{avg.toFixed(1)}}</td>`;
      }}
    }}
    hmHtml += "</tr>";
  }});
  document.getElementById("heatmapTable").innerHTML = hmHtml + "</tbody></table>";

  const top25 = [...rows].sort((a,b) => b.engagement_rate_pct - a.engagement_rate_pct).slice(0, 25);
  document.getElementById("drillTable").innerHTML = `
    <thead><tr><th>Post ID</th><th>Title</th><th>Domain</th><th>Content Type</th><th>Day / Hr</th><th>Views</th><th>Engagements</th><th>ER %</th><th>Flag</th></tr></thead>
    <tbody>${{top25.map(r => `<tr>
      <td><code>${{r.post_id}}</code></td><td>${{r.post_title}}</td><td>${{r.domain}} / ${{r.subcategory}}</td><td>${{r.content_type}}</td>
      <td>${{r.day_of_week_name.slice(0,3)}} ${{String(r.hour_of_day).padStart(2,'0')}}:00</td><td>${{r.views.toLocaleString()}}</td>
      <td>${{r.total_engagements.toLocaleString()}}</td><td><strong>${{r.engagement_rate_pct.toFixed(2)}}%</strong></td>
      <td>${{r.is_viral_outlier ? '<span class="pill pill-viral">Viral</span>' : (r.is_zero_view ? '<span class="pill pill-zero">Zero View</span>' : '<span class="pill pill-ok">Normal</span>')}}</td>
    </tr>`).join("")}}</tbody>
  `;
}}

const bench = DATA.posts.filter(p => BENCHMARK_IDS.has(p.post_id));
document.getElementById("auditTable").innerHTML = `
  <thead><tr><th>Post ID</th><th>Views</th><th>Eng</th><th>Formula ER %</th><th>Stored ER %</th><th>Status</th></tr></thead>
  <tbody>${{bench.map(r => {{
    const manual = r.views > 0 ? ((r.likes + r.comments + r.shares) / r.views * 100) : 0;
    const ok = Math.abs(manual - r.engagement_rate_pct) < 0.001;
    return `<tr><td><code>${{r.post_id}}</code></td><td>${{r.views.toLocaleString()}}</td><td>${{r.total_engagements.toLocaleString()}}</td><td>${{manual.toFixed(4)}}%</td><td>${{r.engagement_rate_pct.toFixed(4)}}%</td><td><span class="pill ${{ok ? 'pill-ok' : 'pill-zero'}}">${{ok ? 'PASS' : 'FAIL'}}</span></td></tr>`;
  }}).join("")}}</tbody>
`;
document.getElementById("quarantineTable").innerHTML = `
  <thead><tr><th>Post ID</th><th>Status</th><th>Views</th><th>Failure Reason</th></tr></thead>
  <tbody>${{DATA.quarantine.map(q => `<tr><td><code>${{q.post_id}}</code></td><td>${{q.post_status}}</td><td>${{q.views}}</td><td><code>${{q.dq_failure_reason}}</code></td></tr>`).join("")}}</tbody>
`;
["selDomain","selPlatform","selContent","selSubcat","selMetric","chkExclViral","chkExclZero"].forEach(id => document.getElementById(id).addEventListener("change", render));
render();
</script>
</body>
</html>
"""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_doc, encoding="utf-8")
    print(f"Built standalone interactive dashboard -> {out_html}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    build_html(
        root / "data" / "cleaned" / "social_posts_cleaned.csv",
        root / "data" / "cleaned" / "social_posts_quarantine.csv",
        root / "dashboard" / "interactive_dashboard.html",
    )
