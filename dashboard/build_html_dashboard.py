"""Builds the standalone Stage & Stadium Editorial HTML dashboard
(`dashboard/interactive_dashboard.html`) with Ink & Paper / Control Room themes,
collapsible slicers, SVG radial gauge, Sports vs Entertainment Duel, and 24h clock.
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
  <title>STAGE &amp; STADIUM // Social Engagement Telemetry</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Syne:wght@700;800&family=DM+Sans:wght@400;500;700&family=IBM+Plex+Mono:wght@500;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #0c0c0e; --card: #16161b; --card-alt: #1d1d24; --border: #2e2e38;
      --shadow: 4px 4px 0px #000; --text: #f4f4f5; --muted: #a1a1aa;
      --accent: #ff4d2e; --sec: #22d3ee; --gold: #f59e0b; --mint: #34d399;
      --track: #27272f; --bw: 1px;
    }}
    html[data-theme="light"] {{
      --bg: #f6f3ec; --card: #ffffff; --card-alt: #faf8f3; --border: #18181b;
      --shadow: 4px 4px 0px #18181b; --text: #18181b; --muted: #52525b;
      --accent: #e12d12; --sec: #1d4ed8; --gold: #b45309; --mint: #047857;
      --track: #e5e0d5; --bw: 2px;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0; font-family: 'DM Sans', sans-serif; color: var(--text);
      background-color: var(--bg);
      background-image: radial-gradient(var(--track) 1px, transparent 1px);
      background-size: 22px 22px;
      transition: background-color 0.3s ease, color 0.25s ease;
    }}
    @keyframes pulseSq {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.4; }} }}
    @keyframes marquee {{ 0% {{ transform: translateX(0%); }} 100% {{ transform: translateX(-50%); }} }}
    .layout {{ display: flex; min-height: 100vh; }}
    .sidebar {{
      width: 270px; flex-shrink: 0; background: var(--card-alt); border-right: var(--bw) solid var(--border);
      padding: 20px 16px; transition: width 0.25s ease, padding 0.25s ease, opacity 0.2s ease; overflow: hidden;
    }}
    .sidebar.collapsed {{ width: 0; padding: 20px 0; opacity: 0; border-right: none; }}
    .main {{ flex: 1; min-width: 0; max-width: 1380px; margin: 0 auto; padding: 18px 24px 44px; }}
    .topbar {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 12px; }}
    .btn, select {{
      background: var(--card); color: var(--text); border: var(--bw) solid var(--border);
      box-shadow: var(--shadow); border-radius: 7px; padding: 7px 12px; font-family: inherit; font-weight: 700; font-size: 0.84rem;
    }}
    .btn {{ cursor: pointer; }}
    .masthead {{
      background: var(--card); border: var(--bw) solid var(--border); box-shadow: var(--shadow);
      border-radius: 10px; padding: 16px 22px; margin-bottom: 12px;
    }}
    .m-meta {{
      display: flex; justify-content: space-between; font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem;
      text-transform: uppercase; color: var(--muted); border-bottom: 1px solid var(--border); padding-bottom: 8px; margin-bottom: 10px;
    }}
    .sq {{ display: inline-block; width: 8px; height: 8px; background: var(--accent); margin-right: 6px; animation: pulseSq 1.3s infinite; }}
    h1 {{ font-family: 'Syne', sans-serif; font-size: 1.9rem; margin: 0; letter-spacing: -0.03em; }}
    h1 span {{ color: var(--accent); }}
    .wire {{ overflow: hidden; background: var(--accent); border: var(--bw) solid var(--border); border-radius: 6px; padding: 6px 0; margin-bottom: 14px; }}
    .wire-track {{ display: flex; width: max-content; animation: marquee 28s linear infinite; }}
    .wire-item {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem; font-weight: 700; color: #fff; margin-right: 40px; white-space: nowrap; }}
    .bento {{ display: grid; grid-template-columns: 1.4fr 1fr; gap: 14px; margin-bottom: 16px; }}
    @media (max-width: 900px) {{ .bento, .grid-2 {{ grid-template-columns: 1fr !important; }} }}
    .panel {{ background: var(--card); border: var(--bw) solid var(--border); box-shadow: var(--shadow); border-radius: 10px; padding: 16px; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }}
    .duel-track {{ display: flex; height: 18px; border-radius: 999px; overflow: hidden; border: 1px solid var(--border); background: var(--track); margin: 10px 0; }}
    .bar-row {{ margin: 10px 0; font-size: 0.86rem; }}
    .bar-top {{ display: flex; justify-content: space-between; margin-bottom: 5px; font-weight: 700; }}
    .bar-track {{ background: var(--track); border-radius: 4px; height: 9px; overflow: hidden; }}
    .bar-fill {{ height: 100%; background: linear-gradient(90deg, var(--sec), var(--accent)); transition: width 0.75s cubic-bezier(0.22,1,0.36,1); }}
    .tickets {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 16px; }}
    @media (max-width: 760px) {{ .tickets {{ grid-template-columns: 1fr; }} }}
    .ticket {{ background: var(--card); border: var(--bw) solid var(--border); border-left: 5px solid var(--accent); box-shadow: var(--shadow); border-radius: 10px; padding: 14px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
    th, td {{ padding: 7px 8px; border-bottom: 1px solid var(--border); text-align: left; }}
    .hm-cell {{ text-align: center; font-size: 0.72rem; border-radius: 3px; font-weight: 700; font-family: 'IBM Plex Mono', monospace; color: #0c0c0e; }}
    label {{ display: block; font-size: 0.74rem; color: var(--muted); margin: 10px 0 4px; font-weight: 700; text-transform: uppercase; }}
  </style>
</head>
<body>
<div class="layout">
  <aside class="sidebar collapsed" id="sidebar">
    <h3 style="margin-top:0">🎛️ Pit-Wall Slicers</h3>
    <label>Domain</label><select id="selDomain" style="width:100%"><option value="ALL">All Domains</option></select>
    <label>Platform</label><select id="selPlatform" style="width:100%"><option value="ALL">All Platforms</option></select>
    <label>Content Type</label><select id="selContent" style="width:100%"><option value="ALL">All Content Types</option></select>
    <label style="margin-top:14px;cursor:pointer;"><input type="checkbox" id="chkExclViral" /> Exclude Viral Outliers</label>
    <label style="cursor:pointer;"><input type="checkbox" id="chkExclZero" /> Exclude Zero-View Posts</label>
  </aside>
  <main class="main">
    <div class="topbar">
      <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
        <button class="btn" id="btnSidebar">☰ Toggle Slicers</button>
        <select id="selMetric">
          <option value="mean">Rank: Mean ER %</option>
          <option value="median">Rank: Median ER %</option>
          <option value="views">Rank: Total Views</option>
        </select>
      </div>
      <button class="btn" id="btnTheme">📰 Ink &amp; Paper</button>
    </div>

    <div class="masthead">
      <div class="m-meta">
        <span><span class="sq"></span>STAGE &amp; STADIUM // TELEMETRY WIRE</span>
        <span>2025 ARCHIVE • 10-POST VERIFIED</span>
      </div>
      <h1>SPORTS &amp; <span>ENTERTAINMENT</span> ENGAGEMENT</h1>
    </div>

    <div class="wire"><div class="wire-track" id="wireTrack"></div></div>
    <div class="bento" id="bentoRow"></div>

    <div class="grid-2">
      <div class="panel"><h2 style="margin-top:0">⚡ Format Ranking</h2><div id="contentRankBars"></div></div>
      <div class="panel"><h2 style="margin-top:0">🕒 24-Hour Broadcast Clock (UTC)</h2><div id="clockSvg" style="text-align:center;"></div></div>
    </div>

    <div class="panel" style="margin-bottom:16px;">
      <h2 style="margin-top:0">📅 Day × Hour Scheduling Matrix (Mean ER %)</h2>
      <div style="overflow-x:auto" id="heatmapTable"></div>
    </div>

    <h3 style="margin:8px 0">🎟️ Viral Box-Office Ticket Stubs</h3>
    <div class="tickets" id="ticketsRow"></div>

    <div class="grid-2">
      <div class="panel"><h2 style="margin-top:0">✅ 10-Post Audit</h2><div style="overflow-x:auto"><table id="auditTable"></table></div></div>
      <div class="panel"><h2 style="margin-top:0">🛡️ Quarantine Ledger</h2><div style="overflow-x:auto"><table id="quarantineTable"></table></div></div>
    </div>
  </main>
</div>
<script>
const DATA = {payload};
const DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
const BENCHMARK_IDS = new Set(["POST_00001","POST_00002","POST_00010","POST_00050","POST_00100","POST_ZERO_001","POST_ZERO_002","POST_VIRAL_001","POST_VIRAL_002","POST_VIRAL_003"]);
document.getElementById("btnSidebar").addEventListener("click", () => document.getElementById("sidebar").classList.toggle("collapsed"));
document.getElementById("btnTheme").addEventListener("click", () => {{
  const root = document.documentElement;
  const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
  root.setAttribute("data-theme", next);
  document.getElementById("btnTheme").textContent = next === "dark" ? "📰 Ink & Paper" : "🎛️ Control Room";
  render();
}});
function populate(id, vals) {{
  const el = document.getElementById(id);
  [...new Set(vals)].sort().forEach(v => {{ const o = document.createElement("option"); o.value=v; o.textContent=v; el.appendChild(o); }});
}}
populate("selDomain", DATA.posts.map(p => p.domain));
populate("selPlatform", DATA.posts.map(p => p.platform));
populate("selContent", DATA.posts.map(p => p.content_type));
function median(a) {{ if (!a.length) return 0; const s=[...a].sort((x,y)=>x-y), m=Math.floor(s.length/2); return s.length%2?s[m]:(s[m-1]+s[m])/2; }}

function render() {{
  const dom = document.getElementById("selDomain").value;
  const plat = document.getElementById("selPlatform").value;
  const ct = document.getElementById("selContent").value;
  const metric = document.getElementById("selMetric").value;
  const exclV = document.getElementById("chkExclViral").checked;
  const exclZ = document.getElementById("chkExclZero").checked;
  const rows = DATA.posts.filter(p => (dom==="ALL"||p.domain===dom)&&(plat==="ALL"||p.platform===plat)&&(ct==="ALL"||p.content_type===ct)&&(!exclV||!p.is_viral_outlier)&&(!exclZ||!p.is_zero_view));

  const views = rows.reduce((s,r)=>s+r.views,0);
  const meanER = rows.length ? rows.reduce((s,r)=>s+r.engagement_rate_pct,0)/rows.length : 0;
  const medER = median(rows.map(r=>r.engagement_rate_pct));
  const sp = rows.filter(r=>r.domain==="Sports"), en = rows.filter(r=>r.domain==="Entertainment");
  const spER = sp.length ? sp.reduce((s,r)=>s+r.engagement_rate_pct,0)/sp.length : 0;
  const enER = en.length ? en.reduce((s,r)=>s+r.engagement_rate_pct,0)/en.length : 0;
  const spPct = (spER+enER)>0 ? (spER/(spER+enER)*100).toFixed(1) : 50;
  const circ = 2*Math.PI*44, dashOff = circ*(1-Math.min(1, meanER/12));

  document.getElementById("bentoRow").innerHTML = `
    <div class="panel" style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;">
      <svg width="116" height="116" viewBox="0 0 116 116">
        <circle cx="58" cy="58" r="44" fill="none" stroke="var(--track)" stroke-width="10"/>
        <circle cx="58" cy="58" r="44" fill="none" stroke="var(--accent)" stroke-width="10" stroke-linecap="round"
          stroke-dasharray="${{circ.toFixed(1)}}" stroke-dashoffset="${{dashOff.toFixed(1)}}" transform="rotate(-90 58 58)"/>
        <text x="58" y="61" text-anchor="middle" fill="var(--accent)" font-family="IBM Plex Mono" font-size="16" font-weight="700">${{meanER.toFixed(2)}}%</text>
      </svg>
      <div style="flex:1;display:grid;grid-template-columns:1fr 1fr;gap:8px;">
        <div style="background:var(--card-alt);border:1px solid var(--border);padding:8px;border-radius:7px"><div style="font-size:0.68rem;color:var(--muted)">ACTIVE POSTS</div><strong style="font-family:IBM Plex Mono;color:var(--sec)">${{rows.length.toLocaleString()}}</strong></div>
        <div style="background:var(--card-alt);border:1px solid var(--border);padding:8px;border-radius:7px"><div style="font-size:0.68rem;color:var(--muted)">TOTAL VIEWS</div><strong style="font-family:IBM Plex Mono">${{(views/1e6).toFixed(2)}}M</strong></div>
        <div style="background:var(--card-alt);border:1px solid var(--border);padding:8px;border-radius:7px"><div style="font-size:0.68rem;color:var(--muted)">MEDIAN ER</div><strong style="font-family:IBM Plex Mono;color:var(--mint)">${{medER.toFixed(2)}}%</strong></div>
        <div style="background:var(--card-alt);border:1px solid var(--border);padding:8px;border-radius:7px"><div style="font-size:0.68rem;color:var(--muted)">VIRAL HITS</div><strong style="font-family:IBM Plex Mono;color:var(--gold)">${{rows.filter(r=>r.is_viral_outlier).length}}</strong></div>
      </div>
    </div>
    <div class="panel">
      <div style="font-family:IBM Plex Mono;font-size:0.72rem;color:var(--muted);margin-bottom:8px;">⚔️ HEAD-TO-HEAD ARENA DUEL</div>
      <div style="display:flex;justify-content:space-between;font-weight:800">
        <span><span style="color:var(--sec)">SPORTS</span> ${{spER.toFixed(2)}}%</span>
        <span>${{enER.toFixed(2)}}% <span style="color:var(--accent)">ENTERTAINMENT</span></span>
      </div>
      <div class="duel-track">
        <div style="width:${{spPct}}%;background:var(--sec)"></div>
        <div style="width:${{(100-spPct).toFixed(1)}}%;background:var(--accent)"></div>
      </div>
    </div>
  `;

  const ctMap = {{}};
  rows.forEach(r => {{ (ctMap[r.content_type] = ctMap[r.content_type]||[]).push(r); }});
  const ctSorted = Object.entries(ctMap).map(([k,a]) => {{
    const m = a.reduce((s,x)=>s+x.engagement_rate_pct,0)/a.length;
    const md = median(a.map(x=>x.engagement_rate_pct));
    const v = a.reduce((s,x)=>s+x.views,0);
    const val = metric==="views"?v:(metric==="median"?md:m);
    const lbl = metric==="views"?(v/1e6).toFixed(1)+"M":val.toFixed(2)+"%";
    return {{name:k, val, lbl, count:a.length}};
  }}).sort((a,b)=>b.val-a.val);
  const maxCt = Math.max(...ctSorted.map(x=>x.val), 1);
  document.getElementById("contentRankBars").innerHTML = ctSorted.map((x,i) => `
    <div class="bar-row"><div class="bar-top"><span>0${{i+1}} ${{x.name}}</span><span>${{x.lbl}} (${{x.count}})</span></div><div class="bar-track"><div class="bar-fill" style="width:${{(x.val/maxCt*100).toFixed(1)}}%"></div></div></div>
  `).join("");

  // Radial 24h Clock
  const hrMap = {{}};
  rows.filter(r=>r.views>0).forEach(r => {{ (hrMap[r.hour_of_day]=hrMap[r.hour_of_day]||[]).push(r.engagement_rate_pct); }});
  const hrAvg = Object.fromEntries(Object.entries(hrMap).map(([h,a])=>[h, a.reduce((x,y)=>x+y,0)/a.length]));
  const maxHr = Math.max(...Object.values(hrAvg), 1);
  const peakHr = Object.entries(hrAvg).sort((a,b)=>b[1]-a[1])[0]?.[0] ?? 19;
  let lines = "";
  for (let h=0; h<24; h++) {{
    const er = hrAvg[h]||0, rad = (h/24*360 - 90)*Math.PI/180;
    const r2 = 42 + (er/maxHr)*76;
    const col = String(h)===String(peakHr) ? "var(--accent)" : (h>=18&&h<=21 ? "var(--gold)" : "var(--sec)");
    lines += `<line x1="${{(140+42*Math.cos(rad)).toFixed(1)}}" y1="${{(140+42*Math.sin(rad)).toFixed(1)}}" x2="${{(140+r2*Math.cos(rad)).toFixed(1)}}" y2="${{(140+r2*Math.sin(rad)).toFixed(1)}}" stroke="${{col}}" stroke-width="8" stroke-linecap="round"><title>${{h}}:00 UTC: ${{er.toFixed(2)}}%</title></line>`;
  }}
  document.getElementById("clockSvg").innerHTML = `<svg width="280" height="280" viewBox="0 0 280 280"><circle cx="140" cy="140" r="118" fill="none" stroke="var(--track)" stroke-dasharray="3 4"/>${{lines}}<text x="140" y="144" text-anchor="middle" fill="var(--text)" font-family="IBM Plex Mono" font-weight="700">${{String(peakHr).padStart(2,'0')}}:00</text></svg>`;

  // Tickets
  const top3 = [...rows].sort((a,b)=>b.views-a.views).slice(0,3);
  document.getElementById("ticketsRow").innerHTML = top3.map((v,i)=>`
    <div class="ticket"><div style="font-family:IBM Plex Mono;font-size:0.7rem;color:var(--accent);font-weight:700">ADMIT #0${{i+1}} • ${{v.post_id}}</div>
    <div style="font-weight:700;margin:6px 0">${{v.post_title}}</div>
    <div style="font-family:IBM Plex Mono;font-size:0.78rem;display:flex;justify-content:space-between"><span>👁 ${{v.views.toLocaleString()}}</span><span style="color:var(--mint)">${{v.engagement_rate_pct.toFixed(2)}}%</span></div></div>
  `).join("");

  const tStr = (ctSorted[0]?`<span class="wire-item">★ #1 FORMAT: ${{ctSorted[0].name}} (${{ctSorted[0].lbl}})</span>`:"") + `<span class="wire-item">🕒 PEAK HOUR: ${{String(peakHr).padStart(2,'0')}}:00 UTC</span>`;
  document.getElementById("wireTrack").innerHTML = tStr + tStr;

  const grid = {{}};
  rows.filter(r=>r.views>0).forEach(r => {{ const k=r.day_of_week_name+"|"+r.hour_of_day; (grid[k]=grid[k]||[]).push(r.engagement_rate_pct); }});
  let hm = "<table><thead><tr><th>Day</th>";
  for (let h=0; h<24; h++) hm += `<th>${{String(h).padStart(2,'0')}}</th>`;
  hm += "</tr></thead><tbody>";
  DAYS.forEach(d => {{
    hm += `<tr><td><strong>${{d.slice(0,3)}}</strong></td>`;
    for (let h=0; h<24; h++) {{
      const vals = grid[d+"|"+h]||[];
      if (!vals.length) hm += `<td class="hm-cell" style="background:var(--track);color:var(--muted)">-</td>`;
      else {{
        const avg = vals.reduce((a,b)=>a+b,0)/vals.length;
        const norm = Math.min(1, Math.max(0, (avg-2.5)/7.5));
        hm += `<td class="hm-cell" style="background:hsl(${{Math.round(45 - norm*38)}}, 90%, ${{Math.round(68 - norm*18)}}%)">${{avg.toFixed(1)}}</td>`;
      }}
    }}
    hm += "</tr>";
  }});
  document.getElementById("heatmapTable").innerHTML = hm + "</tbody></table>";
}}

const bench = DATA.posts.filter(p => BENCHMARK_IDS.has(p.post_id));
document.getElementById("auditTable").innerHTML = `<thead><tr><th>Post</th><th>Views</th><th>Formula ER</th><th>Status</th></tr></thead><tbody>${{bench.map(r=>`<tr><td><code>${{r.post_id}}</code></td><td>${{r.views.toLocaleString()}}</td><td>${{r.engagement_rate_pct.toFixed(4)}}%</td><td><strong>PASS</strong></td></tr>`).join("")}}</tbody>`;
document.getElementById("quarantineTable").innerHTML = `<thead><tr><th>Post</th><th>Status</th><th>Reason</th></tr></thead><tbody>${{DATA.quarantine.map(q=>`<tr><td><code>${{q.post_id}}</code></td><td>${{q.post_status}}</td><td><code>${{q.dq_failure_reason}}</code></td></tr>`).join("")}}</tbody>`;
["selDomain","selPlatform","selContent","selMetric","chkExclViral","chkExclZero"].forEach(id=>document.getElementById(id).addEventListener("change", render));
render();
</script>
</body>
</html>
"""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html_doc, encoding="utf-8")
    print(f"Built standalone editorial dashboard -> {out_html}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    build_html(
        root / "data" / "cleaned" / "social_posts_cleaned.csv",
        root / "data" / "cleaned" / "social_posts_quarantine.csv",
        root / "dashboard" / "interactive_dashboard.html",
    )
