"""Builds a zero-dependency standalone interactive HTML dashboard
(`dashboard/interactive_dashboard.html`) from `data/cleaned/social_posts_cleaned.csv`.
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

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Social Media Engagement Dashboard — Sports & Entertainment</title>
  <style>
    :root {{
      --bg: #0f172a; --card: #1e293b; --border: #334155;
      --text: #f1f5f9; --muted: #94a3b8; --accent: #38bdf8;
      --green: #34d399; --amber: #fbbf24; --rose: #fb7185;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif; background: var(--bg); color: var(--text); }}
    header {{ padding: 20px 28px; border-bottom: 1px solid var(--border); display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; }}
    h1 {{ margin: 0; font-size: 1.35rem; }}
    .sub {{ color: var(--muted); font-size: 0.88rem; margin-top: 4px; }}
    .container {{ max-width: 1380px; margin: 0 auto; padding: 20px 28px 40px; }}
    .slicers {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; background: var(--card); padding: 14px; border-radius: 10px; border: 1px solid var(--border); margin-bottom: 18px; }}
    label {{ display: block; font-size: 0.78rem; color: var(--muted); margin-bottom: 4px; }}
    select, input[type="checkbox"] {{ accent-color: var(--accent); }}
    select {{ width: 100%; background: #0f172a; color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 7px 10px; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin-bottom: 20px; }}
    .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
    .kpi .label {{ font-size: 0.78rem; color: var(--muted); }}
    .kpi .val {{ font-size: 1.55rem; font-weight: 700; margin-top: 4px; color: var(--accent); }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 20px; }}
    @media (max-width: 960px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}
    .panel {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px; }}
    .panel h2 {{ margin: 0 0 12px; font-size: 1rem; }}
    .bar-row {{ display: grid; grid-template-columns: 150px 1fr 75px; align-items: center; gap: 10px; margin: 8px 0; font-size: 0.85rem; }}
    .bar-track {{ background: #0f172a; border-radius: 6px; height: 18px; overflow: hidden; }}
    .bar-fill {{ height: 100%; background: linear-gradient(90deg, #0284c7, #38bdf8); border-radius: 6px; }}
    .heatmap-wrap {{ overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
    th, td {{ padding: 7px 8px; border-bottom: 1px solid var(--border); text-align: left; }}
    th {{ color: var(--muted); font-weight: 600; }}
    .hm-cell {{ text-align: center; font-size: 0.72rem; border-radius: 3px; color: #0f172a; font-weight: 600; }}
    .pill {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 0.72rem; font-weight: 600; }}
    .pill-viral {{ background: rgba(251, 191, 36, 0.2); color: var(--amber); }}
    .pill-zero {{ background: rgba(251, 113, 133, 0.2); color: var(--rose); }}
    .pill-ok {{ background: rgba(52, 211, 153, 0.16); color: var(--green); }}
  </style>
</head>
<body>
<header>
  <div>
    <h1>Sports &amp; Entertainment — Social Media Engagement Dashboard</h1>
    <div class="sub">Power BI Companion View • Interactive Slicers, Day × Hour Heatmap, Content Rankings &amp; 10-Post Audit</div>
  </div>
  <div class="sub">Formula: <code>(Likes + Comments + Shares) / NULLIF(Views, 0) × 100</code></div>
</header>
<div class="container">
  <div class="slicers">
    <div><label>Domain</label><select id="selDomain"><option value="ALL">All Domains</option></select></div>
    <div><label>Platform</label><select id="selPlatform"><option value="ALL">All Platforms</option></select></div>
    <div><label>Content Type (Drill-Down)</label><select id="selContent"><option value="ALL">All Content Types</option></select></div>
    <div><label>Subcategory</label><select id="selSubcat"><option value="ALL">All Subcategories</option></select></div>
    <div style="display:flex;flex-direction:column;justify-content:center;gap:6px;">
      <label style="margin:0;cursor:pointer;"><input type="checkbox" id="chkExclViral" /> Exclude Viral Outliers</label>
      <label style="margin:0;cursor:pointer;"><input type="checkbox" id="chkExclZero" /> Exclude Zero-View Posts</label>
    </div>
  </div>

  <div class="kpis" id="kpiRow"></div>

  <div class="grid-2">
    <div class="panel">
      <h2>Top Content Types Ranked (Mean Engagement Rate %)</h2>
      <div id="contentRankBars"></div>
    </div>
    <div class="panel">
      <h2>Best Posting Day Ranked (Mean Engagement Rate %)</h2>
      <div id="dayRankBars"></div>
    </div>
  </div>

  <div class="panel" style="margin-bottom:20px;">
    <h2>Posting Day × Hour Heatmap (UTC Mean Engagement Rate %)</h2>
    <div class="heatmap-wrap" id="heatmapTable"></div>
  </div>

  <div class="grid-2">
    <div class="panel">
      <h2>10-Post Live Verification Benchmark</h2>
      <div style="overflow-x:auto;">
        <table id="auditTable"></table>
      </div>
    </div>
    <div class="panel">
      <h2>Quarantined Records (Deleted / Corrupted / Duplicates)</h2>
      <div style="overflow-x:auto;">
        <table id="quarantineTable"></table>
      </div>
    </div>
  </div>

  <div class="panel">
    <h2>Top Filtered Posts (Drill-Down Detail — Top 25 by Engagement Rate)</h2>
    <div style="overflow-x:auto;">
      <table id="drillTable"></table>
    </div>
  </div>
</div>

<script>
const DATA = {payload};
const DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
const BENCHMARK_IDS = new Set([
  "POST_00001","POST_00002","POST_00010","POST_00050","POST_00100",
  "POST_ZERO_001","POST_ZERO_002","POST_VIRAL_001","POST_VIRAL_002","POST_VIRAL_003"
]);

function populateSelect(id, values) {{
  const el = document.getElementById(id);
  [...new Set(values)].sort().forEach(v => {{
    const opt = document.createElement("option");
    opt.value = v; opt.textContent = v;
    el.appendChild(opt);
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

function render() {{
  const dom = document.getElementById("selDomain").value;
  const plat = document.getElementById("selPlatform").value;
  const ct = document.getElementById("selContent").value;
  const sub = document.getElementById("selSubcat").value;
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
    <div class="kpi"><div class="label">Active Posts</div><div class="val">${{rows.length.toLocaleString()}}</div></div>
    <div class="kpi"><div class="label">Total Views</div><div class="val">${{totalViews.toLocaleString()}}</div></div>
    <div class="kpi"><div class="label">Mean Engagement Rate</div><div class="val">${{meanER.toFixed(2)}}%</div></div>
    <div class="kpi"><div class="label">Median Engagement Rate</div><div class="val">${{medER.toFixed(2)}}%</div></div>
    <div class="kpi"><div class="label">Portfolio Weighted ER</div><div class="val">${{weightedER.toFixed(2)}}%</div></div>
    <div class="kpi"><div class="label">Viral Outliers Flagged</div><div class="val">${{viralCnt}}</div></div>
  `;

  // Content Type Rankings
  const ctMap = {{}};
  rows.forEach(r => {{
    ctMap[r.content_type] = ctMap[r.content_type] || [];
    ctMap[r.content_type].push(r.engagement_rate_pct);
  }});
  const ctSorted = Object.entries(ctMap)
    .map(([k,v]) => ({{ name: k, mean: v.reduce((a,b)=>a+b,0)/v.length, count: v.length }}))
    .sort((a,b) => b.mean - a.mean);
  const maxCt = Math.max(...ctSorted.map(x => x.mean), 1);
  document.getElementById("contentRankBars").innerHTML = ctSorted.map((x, idx) => `
    <div class="bar-row">
      <div>#${{idx+1}} ${{x.name}}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${{(x.mean/maxCt*100).toFixed(1)}}%"></div></div>
      <div>${{x.mean.toFixed(2)}}% (${{x.count}})</div>
    </div>
  `).join("");

  // Day Rankings
  const dayMap = {{}};
  rows.filter(r => r.views > 0).forEach(r => {{
    dayMap[r.day_of_week_name] = dayMap[r.day_of_week_name] || [];
    dayMap[r.day_of_week_name].push(r.engagement_rate_pct);
  }});
  const daySorted = Object.entries(dayMap)
    .map(([k,v]) => ({{ name: k, mean: v.reduce((a,b)=>a+b,0)/v.length, count: v.length }}))
    .sort((a,b) => b.mean - a.mean);
  const maxDay = Math.max(...daySorted.map(x => x.mean), 1);
  document.getElementById("dayRankBars").innerHTML = daySorted.map((x, idx) => `
    <div class="bar-row">
      <div>#${{idx+1}} ${{x.name}}</div>
      <div class="bar-track"><div class="bar-fill" style="width:${{(x.mean/maxDay*100).toFixed(1)}}%;background:linear-gradient(90deg,#059669,#34d399)"></div></div>
      <div>${{x.mean.toFixed(2)}}% (${{x.count}})</div>
    </div>
  `).join("");

  // Heatmap Day x Hour
  const grid = {{}};
  rows.filter(r => r.views > 0).forEach(r => {{
    const key = r.day_of_week_name + "|" + r.hour_of_day;
    grid[key] = grid[key] || [];
    grid[key].push(r.engagement_rate_pct);
  }});
  let hmHtml = "<table><thead><tr><th>Day \\ Hour</th>";
  for (let h=0; h<24; h++) hmHtml += `<th>${{String(h).padStart(2,'0')}}</th>`;
  hmHtml += "</tr></thead><tbody>";
  DAYS.forEach(d => {{
    hmHtml += `<tr><td><strong>${{d.slice(0,3)}}</strong></td>`;
    for (let h=0; h<24; h++) {{
      const vals = grid[d + "|" + h] || [];
      if (!vals.length) {{
        hmHtml += `<td class="hm-cell" style="background:#0f172a;color:#475569;">-</td>`;
      }} else {{
        const avg = vals.reduce((a,b)=>a+b,0)/vals.length;
        const norm = Math.min(1, Math.max(0, (avg - 2.5) / 7.5));
        const hue = Math.round(200 - norm * 145);
        const bg = `hsl(${{hue}}, 80%, ${{Math.round(38 + norm*22)}}%)`;
        hmHtml += `<td class="hm-cell" style="background:${{bg}}" title="${{d}} ${{h}}:00 UTC — ${{avg.toFixed(2)}}% (${{vals.length}} posts)">${{avg.toFixed(1)}}</td>`;
      }}
    }}
    hmHtml += "</tr>";
  }});
  hmHtml += "</tbody></table>";
  document.getElementById("heatmapTable").innerHTML = hmHtml;

  // Drill-down Table
  const top25 = [...rows].sort((a,b) => b.engagement_rate_pct - a.engagement_rate_pct).slice(0, 25);
  document.getElementById("drillTable").innerHTML = `
    <thead><tr><th>Post ID</th><th>Title</th><th>Domain</th><th>Content Type</th><th>Day / Hr</th><th>Views</th><th>Engagements</th><th>ER %</th><th>Flag</th></tr></thead>
    <tbody>${{top25.map(r => `<tr>
      <td><code>${{r.post_id}}</code></td>
      <td>${{r.post_title}}</td>
      <td>${{r.domain}} / ${{r.subcategory}}</td>
      <td>${{r.content_type}}</td>
      <td>${{r.day_of_week_name.slice(0,3)}} ${{String(r.hour_of_day).padStart(2,'0')}}:00</td>
      <td>${{r.views.toLocaleString()}}</td>
      <td>${{r.total_engagements.toLocaleString()}}</td>
      <td><strong>${{r.engagement_rate_pct.toFixed(2)}}%</strong></td>
      <td>${{r.is_viral_outlier ? '<span class="pill pill-viral">Viral</span>' : (r.is_zero_view ? '<span class="pill pill-zero">Zero View</span>' : '<span class="pill pill-ok">Normal</span>')}}</td>
    </tr>`).join("")}}</tbody>
  `;
}}

// Static Benchmark & Quarantine Tables
const bench = DATA.posts.filter(p => BENCHMARK_IDS.has(p.post_id));
document.getElementById("auditTable").innerHTML = `
  <thead><tr><th>Post ID</th><th>Views</th><th>Eng</th><th>Formula ER %</th><th>Stored ER %</th><th>Status</th></tr></thead>
  <tbody>${{bench.map(r => {{
    const manual = r.views > 0 ? ((r.likes + r.comments + r.shares) / r.views * 100) : 0;
    const ok = Math.abs(manual - r.engagement_rate_pct) < 0.001;
    return `<tr>
      <td><code>${{r.post_id}}</code></td>
      <td>${{r.views.toLocaleString()}}</td>
      <td>${{r.total_engagements.toLocaleString()}}</td>
      <td>${{manual.toFixed(4)}}%</td>
      <td>${{r.engagement_rate_pct.toFixed(4)}}%</td>
      <td><span class="pill ${{ok ? 'pill-ok' : 'pill-zero'}}">${{ok ? 'PASS' : 'FAIL'}}</span></td>
    </tr>`;
  }}).join("")}}</tbody>
`;

document.getElementById("quarantineTable").innerHTML = `
  <thead><tr><th>Post ID</th><th>Status</th><th>Views</th><th>Failure Reason</th></tr></thead>
  <tbody>${{DATA.quarantine.map(q => `<tr>
    <td><code>${{q.post_id}}</code></td><td>${{q.post_status}}</td><td>${{q.views}}</td><td><code>${{q.dq_failure_reason}}</code></td>
  </tr>`).join("")}}</tbody>
`;

["selDomain","selPlatform","selContent","selSubcat","chkExclViral","chkExclZero"].forEach(id =>
  document.getElementById(id).addEventListener("change", render)
);
render();
</script>
</body>
</html>
"""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    print(f"Built standalone interactive dashboard -> {out_html}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    build_html(
        root / "data" / "cleaned" / "social_posts_cleaned.csv",
        root / "data" / "cleaned" / "social_posts_quarantine.csv",
        root / "dashboard" / "interactive_dashboard.html",
    )
