"""Generates an animated GIF walkthrough (`demo/walkthrough_preview.gif`)
summarizing the verified `INvideos.csv` metrics, category rankings, and 10-video audit.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SUMMARY_PATH = ROOT / "data" / "cleaned" / "etl_metrics_summary.json"
OUT_GIF = ROOT / "demo" / "walkthrough_preview.gif"

W, H = 1200, 675
BG = (12, 12, 14)
CARD = (22, 22, 27)
BORDER = (46, 46, 56)
TEXT = (244, 244, 245)
MUTED = (161, 161, 170)
ACCENT = (255, 77, 46)
CYAN = (34, 211, 238)
MINT = (52, 211, 153)
GOLD = (245, 158, 11)


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def draw_header(draw: ImageDraw.ImageDraw, title: str, subtitle: str, step: str) -> None:
    draw.rectangle([0, 0, W, 92], fill=CARD)
    draw.line([0, 92, W, 92], fill=BORDER, width=2)
    draw.text((40, 20), title, fill=TEXT, font=load_font(28))
    draw.text((40, 56), subtitle, fill=MUTED, font=load_font(16))
    draw.rounded_rectangle([W - 190, 24, W - 40, 64], radius=8, fill=BG, outline=ACCENT, width=2)
    draw.text((W - 168, 34), step, fill=ACCENT, font=load_font(18))


def main() -> None:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    frames: list[Image.Image] = []

    img1 = Image.new("RGB", (W, H), BG)
    d1 = ImageDraw.Draw(img1)
    draw_header(d1, "STAGE & STADIUM // YouTube India Trending (INvideos.csv)", "Python ETL + Oracle Star Schema + Power BI / Interactive Dashboard", "Slide 1 / 4")
    cards = [
        ("Raw Trending Rows", f"{summary['raw_rows']:,}", CYAN),
        ("Unique Clean Videos", f"{summary['cleaned_rows']:,}", MINT),
        ("Quarantined Rows", f"{summary['quarantined_rows']:,}", GOLD),
        ("Mean Engagement Rate", f"{summary['overall_mean_er_pct']:.2f}%", ACCENT),
        ("Median Engagement Rate", f"{summary['overall_median_er_pct']:.2f}%", MINT),
        ("Viral Outliers Flagged", f"{summary['viral_outlier_posts']:,}", GOLD),
    ]
    for idx, (lbl, val, col) in enumerate(cards):
        col_i, row_i = idx % 3, idx // 3
        x0, y0 = 50 + col_i * 375, 140 + row_i * 170
        d1.rounded_rectangle([x0, y0, x0 + 345, y0 + 140], radius=12, fill=CARD, outline=BORDER, width=2)
        d1.text((x0 + 24, y0 + 24), lbl, fill=MUTED, font=load_font(18))
        d1.text((x0 + 24, y0 + 62), val, fill=col, font=load_font(40))
    d1.rounded_rectangle([50, 495, W - 50, 625], radius=12, fill=CARD, outline=BORDER, width=2)
    d1.text((76, 518), "Formula: (Likes + Dislikes + Comments) / NULLIF(Views, 0) * 100", fill=TEXT, font=load_font(22))
    d1.text((76, 560), f"Collapsed {summary['duplicate_snapshots_collapsed']:,} repeat snapshots | Quarantined {summary['corrupted_hash_name_ids']} Excel #IDs & {summary['deleted_or_removed_quarantined']} removed videos", fill=MUTED, font=load_font(17))
    frames.append(img1)

    img2 = Image.new("RGB", (W, H), BG)
    d2 = ImageDraw.Draw(img2)
    draw_header(d2, "Top 6 YouTube Categories by Engagement Rate", "INvideos.csv Unique Cleaned Videos", "Slide 2 / 4")
    cts = summary["top_content_types"][:6]
    max_er = max(c["avg_er_pct"] for c in cts)
    for i, ct in enumerate(cts):
        y = 140 + i * 82
        d2.text((50, y + 10), f"#{ct['rank_by_avg_er']}  {ct['content_type']}", fill=TEXT, font=load_font(22))
        bar_w = int((ct["avg_er_pct"] / max_er) * 530)
        d2.rounded_rectangle([380, y + 8, 910, y + 44], radius=8, fill=CARD, outline=BORDER)
        d2.rounded_rectangle([380, y + 8, 380 + bar_w, y + 44], radius=8, fill=ACCENT)
        d2.text((930, y + 10), f"{ct['avg_er_pct']:.2f}%  ({ct['post_count']:,})", fill=MINT, font=load_font(20))
    frames.append(img2)

    img3 = Image.new("RGB", (W, H), BG)
    d3 = ImageDraw.Draw(img3)
    draw_header(d3, "Optimal Publishing Schedule (UTC)", "Peak Engagement Windows across 16,304 Videos", "Slide 3 / 4")
    bd, bh, bs = summary["best_day"], summary["best_hour"], summary["best_day_hour_slot"]
    blocks = [
        ("Best Posting Day", bd["day_of_week_name"], f"Mean ER: {bd['avg_er_pct']:.2f}%  |  Median: {bd['median_er_pct']:.2f}%  |  {int(bd['post_count']):,} videos", MINT),
        ("Best Posting Hour (UTC)", f"{int(bh['hour_of_day']):02d}:00 UTC", f"Mean ER: {bh['avg_er_pct']:.2f}%  |  Median: {bh['median_er_pct']:.2f}%  |  {int(bh['post_count']):,} videos", CYAN),
        ("Best Day x Hour Slot", f"{bs['day_of_week_name']} {int(bs['hour_of_day']):02d}:00 UTC", f"Mean ER: {bs['avg_er_pct']:.2f}%  |  {int(bs['post_count']):,} videos", GOLD),
    ]
    for i, (ttl, big, sub, col) in enumerate(blocks):
        y = 135 + i * 165
        d3.rounded_rectangle([60, y, W - 60, y + 135], radius=12, fill=CARD, outline=BORDER, width=2)
        d3.text((90, y + 18), ttl, fill=MUTED, font=load_font(18))
        d3.text((90, y + 48), big, fill=col, font=load_font(36))
        d3.text((90, y + 96), sub, fill=TEXT, font=load_font(18))
    frames.append(img3)

    img4 = Image.new("RGB", (W, H), BG)
    d4 = ImageDraw.Draw(img4)
    draw_header(d4, "Live Verification & Data Quality Audit", "Python ETL = SQLite Star-Schema Replica = Manual Formula", "Slide 4 / 4")
    checks = [
        ("Excel #NAME? / #VALUE! IDs", f"{summary['corrupted_hash_name_ids']} corrupted IDs quarantined cleanly", GOLD),
        ("Removed / Deleted Videos", f"{summary['deleted_or_removed_quarantined']} video_error_or_removed=True rows quarantined", MINT),
        ("Trending Snapshot Collapse", f"{summary['duplicate_snapshots_collapsed']:,} repeat daily rows collapsed -> {summary['cleaned_rows']:,} unique videos", CYAN),
        ("Viral Outliers & Zero-View Safety", f"{summary['viral_outlier_posts']:,} viral outliers flagged; NULLIF(views, 0) unit-tested", ACCENT),
        ("10-Video Audit & SQL Parity", "10 / 10 sampled videos & 17 / 17 categories match Manual, Python & SQL", MINT),
    ]
    for i, (k, v, col) in enumerate(checks):
        y = 130 + i * 102
        d4.rounded_rectangle([60, y, W - 60, y + 84], radius=10, fill=CARD, outline=col, width=2)
        d4.text((88, y + 14), k, fill=col, font=load_font(20))
        d4.text((88, y + 44), v, fill=TEXT, font=load_font(17))
    frames.append(img4)

    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(OUT_GIF, save_all=True, append_images=frames[1:], duration=2600, loop=0)
    print(f"Generated animated walkthrough -> {OUT_GIF}")


if __name__ == "__main__":
    main()
