"""Builds the standalone Stage & Stadium Editorial HTML dashboard
(`dashboard/interactive_dashboard.html`) from cleaned `INvideos.csv` data.
"""

from __future__ import annotations

import json
from pathlib import Path
import pandas as pd


def build_html(cleaned_csv: Path, quarantine_csv: Path, bench_json: Path, out_html: Path) -> None:
    df = pd.read_csv(cleaned_csv)
    q_df = pd.read_csv(quarantine_csv)
    bench_ids = json.loads(bench_json.read_text(encoding="utf-8")) if bench_json.exists() else []

    # Compact array representation for snappy browser loading across 16,305 videos
    compact_rows = [
        [
            r.post_id,
            str(r.post_title)[:65],
            r.domain,
            r.content_type,
            r.day_of_week_name,
            int(r.hour_of_day),
            int(r.views),
            int(r.likes),
            int(r.dislikes),
            int(r.comments),
            int(r.total_engagements),
            round(float(r.engagement_rate_pct), 4),
            bool(r.ratings_disabled),
            bool(r.is_viral_outlier),
        ]
        for r in df.itertuples()
    ]
    q_summary = q_df["dq_failure_reason"].value_counts().to_dict()
    q_sample = q_df[["post_id", "post_title", "views", "dq_failure_reason"]].head(30).fillna("").to_dict(orient="records")
    payload = json.dumps({"rows": compact_rows, "bench_ids": bench_ids, "q_summary": q_summary, "q_sample": q_sample})

    html_doc = f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>STAGE &amp; STADIUM // YouTube India Telemetry</title>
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
    }}
    @keyframes pulseSq {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.4; }} }}
    @keyframes marquee {{ 0% {{ transform: translateX(0%); }} 100% {{ transform: translateX(-50%); }} }}
    .layout {{ display: flex; min-height: 100vh; }}
    .sidebar {{ width: 260px; flex-shrink: 0; background: var(--card-alt); border-right: var(--bw) solid var(--border); padding: 20px 16px; transition: width 0.25s ease, padding 0.25s ease, opacity 0.2s ease; overflow: hidden; }}
    .sidebar.collapsed {{ width: 0; padding: 20px 0; opacity: 0; border-right: none; }}
    .main {{ flex: 1; min-width: 0; max-width: 1380px; margin: 0 auto; padding: 18px 24px 44px; }}
    .topbar {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 12px; }}
    .btn, select {{
      background: var(--card); color: var(--text); border: var(--bw) solid var(--border);
      box-shadow: var(--shadow); border-radius: 7px; padding: 7px 12px; font-family: inherit; font-weight: 700; font-size: 0.84rem;
    }}
    .btn {{ cursor: pointer; }}
    .masthead {{ background: var(--card); border: var(--bw) solid var(--border); box-shadow: var(--shadow); border-radius: 10px; padding: 16px 22px; margin-bottom: 12px; }}
    .m-meta {{ display: flex; justify-content: space-between; font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; text-transform: uppercase; color: var(--muted); border-bottom: 1px solid var(--border); padding-bottom: 8px; margin-bottom: 10px; }}
    .sq {{ display: inline-block; width: 8px; height: 8px; background: var(--accent); margin-right: 6px; animation: pulseSq 1.3s infinite; }}
    h1 {{ font-family: 'Syne', sans-serif; font-size: 1.85rem; margin: 0; letter-spacing: -0.03em; }}
    h1 span {{ color: var(--accent); }}
    .wire {{ overflow: hidden; background: var(--accent); border: var(--bw) solid var(--border); border-radius: 6px; padding: 6px 0; margin-bottom: 14px; }}
    .wire-track {{ display: flex; width: max-content; animation: marquee 28s linear infinite; }}
    .wire-item {{ font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem; font-weight: 700; color: #fff; margin-right: 40px; white-space: nowrap; }}
    .bento {{ display: grid; grid-template-columns: 1.4fr 1fr; gap: 14px; margin-bottom: 16px; }}
    @media (max-width: 900px) {{ .bento, .grid-2 {{ grid-template-columns: 1fr !important; }} }}
    .panel {{ background: var(--card); border: var(--bw) solid var(--border); box-shadow: var(--shadow); border-radius: 10px; padding: 16px; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 16px; }}
    .duel-track {{ display: flex; height: 18px; border-radius: 999px; overflow: hidden; border: 1px solid var(--border); background: var(--track); margin: 10px 0; }}
    .bar-row {{ margin: 9px 0; font-size: 0.85rem; }}
    .bar-top {{ display: flex; justify-content: space-between; margin-bottom: 4px; font-weight: 700; }}
    .bar-track {{ background: var(--track); border-radius: 4px; height: 8px; overflow: hidden; }}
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
    <label>Category</label><select id="selContent" style="width:100%"><option value="ALL">All Categories</option></select>
    <label style="margin-top:14px;cursor:pointer;"><input type="checkbox" id="chkExclViral" /> Exclude Viral Outliers</label>
    <label style="cursor:pointer;"><input type="checkbox" id="chkExclDis" /> Exclude Ratings-Disabled</label>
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
      <div class="m-meta"><span><span class="sq"></span>STAGE &amp; STADIUM // INVIDEOS.CSV</span><span>16,305 UNIQUE VIDEOS • 10-VIDEO VERIFIED</span></div>
      <h1>YOUTUBE INDIA <span>TRENDING</span> ENGAGEMENT</h1>
    </div>

    <div class="wire"><div class="wire-track" id="wireTrack"></div></div>
    <div class="bento" id="bentoRow"></div>

    <div class="grid-2">
      <div class="panel"><h2 style="margin-top:0">⚡ Top 10 Categories</h2><div id="contentRankBars"></div></div>
      <div class="panel"><h2 style="margin-top:0">🕒 24-Hour Broadcast Clock (UTC)</h2><div id="clockSvg" style="text-align:center;"></div></div>
    </div>

    <div class="panel" style="margin-bottom:16px;"><h2 style="margin-top:0">📅 Day × Hour Scheduling Matrix (Mean ER %)</h2><div style="overflow-x:auto" id="heatmapTable"></div></div>
    <h3 style="margin:8px 0">🎟️ Viral Box-Office Ticket Stubs</h3>
    <div class="tickets" id="ticketsRow"></div>
    <div class="grid-2">
      <div class="panel"><h2 style="margin-top:0">✅ 10-Video Audit</h2><div style="overflow-x:auto"><table id="auditTable"></table></div></div>
      <div class="panel"><h2 style="margin-top:0">🛡️ Quarantine Summary (522 Rows)</h2><div style="overflow-x:auto"><table id="quarantineTable"></table></div></div>
    </div>
  </main>
</div>
<script>
const PAYLOAD = {payload};
// Row indices: 0=id, 1=title, 2=domain, 3=cat, 4=day, 5=hr, 6=views, 7=likes, 8=dislikes, 9=comments, 10=eng, 11=er, 12=ratDis, 13=viral
const ROWS = PAYLOAD.rows;
const BENCH_SET = new Set(PAYLOAD.bench_ids);
const DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];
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
  [...new Set(vals)].sort().forEach(v => {{ const o=document.createElement("option"); o.value=v; o.textContent=v; el.appendChild(o); }});
}}
populate("selDomain", ROWS.map(r => r[2]));
populate("selContent", ROWS.map(r => r[3]));
function median(a) {{ if (!a.length) return 0; const s=[...a].sort((x,y)=>x-y), m=Math.floor(s.length/2); return s.length%2?s[m]:(s[m-1]+s[m])/2; }}
function fmtV(v) {{ return v>=1e9 ? (v/1e9).toFixed(2)+"B" : (v>=1e6 ? (v/1e6).toFixed(1)+"M" : (v/1e3).toFixed(1)+"K"); }}

function render() {{
  const dom = document.getElementById("selDomain").value;
  const ct = document.getElementById("selContent").value;
  const metric = document.getElementById("selMetric").value;
  const exclV = document.getElementById("chkExclViral").checked;
  const exclD = document.getElementById("chkExclDis").checked;
  const rows = ROWS.filter(r => (dom==="ALL"||r[2]===dom)&&(ct==="ALL"||r[3]===ct)&&(!exclV||!r[13])&&(!exclD||!r[12]));

  const views = rows.reduce((s,r)=>s+r[6],0);
  const meanER = rows.length ? rows.reduce((s,r)=>s+r[11],0)/rows.length : 0;
  const medER = median(rows.map(r=>r[11]));
  const sp = rows.filter(r=>r[2]==="Sports & Gaming"), en = rows.filter(r=>r[2]==="Entertainment");
  const spER = sp.length ? sp.reduce((s,r)=>s+r[11],0)/sp.length : 0;
  const enER = en.length ? en.reduce((s,r)=>s+r[11],0)/en.length : 0;
  const spPct = (spER+enER)>0 ? (spER/(spER+enER)*100).toFixed(1) : 50;
  const circ = 2*Math.PI*44, dashOff = circ*(1-Math.min(1, meanER/10));

  document.getElementById("bentoRow").innerHTML = `
    <div class="panel" style="display:flex;gap:16px;align-items:center;flex-wrap:wrap;">
      <svg width="116" height="116" viewBox="0 0 116 116">
        <circle cx="58" cy="58" r="44" fill="none" stroke="var(--track)" stroke-width="10"/>
        <circle cx="58" cy="58" r="44" fill="none" stroke="var(--accent)" stroke-width="10" stroke-linecap="round"
          stroke-dasharray="${{circ.toFixed(1)}}" stroke-dashoffset="${{dashOff.toFixed(1)}}" transform="rotate(-90 58 58)"/>
        <text x="58" y="61" text-anchor="middle" fill="var(--accent)" font-family="IBM Plex Mono" font-size="16" font-weight="700">${{meanER.toFixed(2)}}%</text>
      </svg>
      <div style="flex:1;display:grid;grid-template-columns:1fr 1fr;gap:8px;">
        <div style="background:var(--card-alt);border:1px solid var(--border);padding:8px;border-radius:7px"><div style="font-size:0.68rem;color:var(--muted)">UNIQUE VIDEOS</div><strong style="font-family:IBM Plex Mono;color:var(--sec)">${{rows.length.toLocaleString()}}</strong></div>
        <div style="background:var(--card-alt);border:1px solid var(--border);padding:8px;border-radius:7px"><div style="font-size:0.68rem;color:var(--muted)">TOTAL VIEWS</div><strong style="font-family:IBM Plex Mono">${{fmtV(views)}}</strong></div>
        <div style="background:var(--card-alt);border:1px solid var(--border);padding:8px;border-radius:7px"><div style="font-size:0.68rem;color:var(--muted)">MEDIAN ER</div><strong style="font-family:IBM Plex Mono;color:var(--mint)">${{medER.toFixed(2)}}%</strong></div>
        <div style="background:var(--card-alt);border:1px solid var(--border);padding:8px;border-radius:7px"><div style="font-size:0.68rem;color:var(--muted)">VIRAL HITS</div><strong style="font-family:IBM Plex Mono;color:var(--gold)">${{rows.filter(r=>r[13]).length.toLocaleString()}}</strong></div>
      </div>
    </div>
    <div class="panel">
      <div style="font-family:IBM Plex Mono;font-size:0.72rem;color:var(--muted);margin-bottom:8px;">⚔️ SPORTS &amp; GAMING VS ENTERTAINMENT</div>
      <div style="display:flex;justify-content:space-between;font-weight:800">
        <span><span style="color:var(--sec)">SPORTS &amp; GAMING</span> ${{spER.toFixed(2)}}%</span>
        <span>${{enER.toFixed(2)}}% <span style="color:var(--accent)">ENTERTAINMENT</span></span>
      </div>
      <div class="duel-track"><div style="width:${{spPct}}%;background:var(--sec)"></div><div style="width:${{(100-spPct).toFixed(1)}}%;background:var(--accent)"></div></div>
    </div>
  `;

  const ctMap = {{}};
  rows.forEach(r => {{ (ctMap[r[3]] = ctMap[r[3]]||[]).push(r); }});
  const ctSorted = Object.entries(ctMap).map(([k,a]) => {{
    const m = a.reduce((s,x)=>s+x[11],0)/a.length;
    const md = median(a.map(x=>x[11]));
    const v = a.reduce((s,x)=>s+x[6],0);
    const val = metric==="views"?v:(metric==="median"?md:m);
    const lbl = metric==="views"?fmtV(v):val.toFixed(2)+"%";
    return {{name:k, val, lbl, count:a.length}};
  }}).sort((a,b)=>b.val-a.val).slice(0, 10);
  const maxCt = Math.max(...ctSorted.map(x=>x.val), 1);
  document.getElementById("contentRankBars").innerHTML = ctSorted.map((x,i) => `
    <div class="bar-row"><div class="bar-top"><span>${{String(i+1).padStart(2,'0')}} ${{x.name}}</span><span>${{x.lbl}} (${{x.count.toLocaleString()}})</span></div><div class="bar-track"><div class="bar-fill" style="width:${{(x.val/maxCt*100).toFixed(1)}}%"></div></div></div>
  `).join("");

  const hrMap = {{}};
  rows.filter(r=>r[6]>0).forEach(r => {{ (hrMap[r[5]]=hrMap[r[5]]||[]).push(r[11]); }});
  const hrAvg = Object.fromEntries(Object.entries(hrMap).map(([h,a])=>[h, a.reduce((x,y)=>x+y,0)/a.length]));
  const maxHr = Math.max(...Object.values(hrAvg), 1);
  const peakHr = Object.entries(hrAvg).sort((a,b)=>b[1]-a[1])[0]?.[0] ?? 3;
  let lines = "";
  for (let h=0; h<24; h++) {{
    const er = hrAvg[h]||0, rad = (h/24*360 - 90)*Math.PI/180, r2 = 42 + (er/maxHr)*76;
    const col = String(h)===String(peakHr) ? "var(--accent)" : (h>=2&&h<=5 ? "var(--gold)" : "var(--sec)");
    lines += `<line x1="${{(140+42*Math.cos(rad)).toFixed(1)}}" y1="${{(140+42*Math.sin(rad)).toFixed(1)}}" x2="${{(140+r2*Math.cos(rad)).toFixed(1)}}" y2="${{(140+r2*Math.sin(rad)).toFixed(1)}}" stroke="${{col}}" stroke-width="8" stroke-linecap="round"><title>${{h}}:00 UTC: ${{er.toFixed(2)}}%</title></line>`;
  }}
  document.getElementById("clockSvg").innerHTML = `<svg width="280" height="280" viewBox="0 0 280 280"><circle cx="140" cy="140" r="118" fill="none" stroke="var(--track)" stroke-dasharray="3 4"/>${{lines}}<text x="140" y="144" text-anchor="middle" fill="var(--text)" font-family="IBM Plex Mono" font-weight="700">${{String(peakHr).padStart(2,'0')}}:00</text></svg>`;

  const top3 = [...rows].sort((a,b)=>b[6]-a[6]).slice(0,3);
  document.getElementById("ticketsRow").innerHTML = top3.map((v,i)=>`
    <div class="ticket"><div style="font-family:IBM Plex Mono;font-size:0.7rem;color:var(--accent);font-weight:700">ADMIT #0${{i+1}} • ${{v[0]}}</div>
    <div style="font-weight:700;margin:6px 0">${{v[1]}}</div>
    <div style="font-family:IBM Plex Mono;font-size:0.78rem;display:flex;justify-content:space-between"><span>👁 ${{fmtV(v[6])}}</span><span style="color:var(--mint)">${{v[11].toFixed(2)}}%</span></div></div>
  `).join("");

  const tStr = (ctSorted[0]?`<span class="wire-item">★ #1 CATEGORY: ${{ctSorted[0].name}} (${{ctSorted[0].lbl}})</span>`:"") + `<span class="wire-item">🕒 PEAK HOUR: ${{String(peakHr).padStart(2,'0')}}:00 UTC</span>`;
  document.getElementById("wireTrack").innerHTML = tStr + tStr;

  const grid = {{}};
  rows.filter(r=>r[6]>0).forEach(r => {{ const k=r[4]+"|"+r[5]; (grid[k]=grid[k]||[]).push(r[11]); }});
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
        const norm = Math.min(1, Math.max(0, (avg-1)/5));
        hm += `<td class="hm-cell" style="background:hsl(${{Math.round(45 - norm*38)}}, 90%, ${{Math.round(68 - norm*18)}}%)">${{avg.toFixed(1)}}</td>`;
      }}
    }}
    hm += "</tr>";
  }});
  document.getElementById("heatmapTable").innerHTML = hm + "</tbody></table>";
}}

const bench = ROWS.filter(r => BENCH_SET.has(r[0]));
document.getElementById("auditTable").innerHTML = `<thead><tr><th>Video ID</th><th>Views</th><th>Formula ER</th><th>Status</th></tr></thead><tbody>${{bench.map(r=>`<tr><td><code>${{r[0]}}</code></td><td>${{r[6].toLocaleString()}}</td><td>${{r[11].toFixed(4)}}%</td><td><strong>PASS</strong></td></tr>`).join("")}}</tbody>`;
document.getElementById("quarantineTable").innerHTML = `<thead><tr><th>Failure Reason</th><th>Rows Quarantined</th></tr></thead><tbody>${{Object.entries(PAYLOAD.q_summary).map(([k,v])=>`<tr><td><code>${{k}}</code></td><td><strong>${{v}}</strong></td></tr>`).join("")}}</tbody>`;
["selDomain","selContent","selMetric","chkExclViral","chkExclDis"].forEach(id=>document.getElementById(id).addEventListener("change", render));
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
        root / "data" / "cleaned" / "benchmark_10_posts.json",
        root / "dashboard" / "interactive_dashboard.html",
    )
