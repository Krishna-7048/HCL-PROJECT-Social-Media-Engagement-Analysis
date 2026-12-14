"""Generates an animated GIF walkthrough (`demo/walkthrough_preview.gif`)
summarizing the verified project metrics, rankings, and 10-post audit.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SUMMARY_PATH = ROOT / "data" / "cleaned" / "etl_metrics_summary.json"
OUT_GIF = ROOT / "demo" / "walkthrough_preview.gif"

W, H = 1200, 675
BG = (15, 23, 42)
CARD = (30, 41, 59)
BORDER = (51, 65, 85)
TEXT = (241, 245, 249)
MUTED = (148, 163, 184)
ACCENT = (56, 189, 248)
GREEN = (52, 211, 153)
AMBER = (251, 191, 36)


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
    draw.rounded_rectangle([W - 190, 24, W - 40, 64], radius=10, fill=BG, outline=ACCENT, width=2)
    draw.text((W - 168, 34), step, fill=ACCENT, font=load_font(18))


def main() -> None:
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    frames: list[Image.Image] = []

    # Slide 1: Overview & Data Quality Reconciliation
    img1 = Image.new("RGB", (W, H), BG)
    d1 = ImageDraw.Draw(img1)
    draw_header(d1, "Social Media Engagement Analysis (Sports & Entertainment)", "Python ETL + Oracle Star Schema + Power BI / Live Dashboard", "Slide 1 / 4")

    cards = [
        ("Raw Rows Ingested", f"{summary['raw_rows']:,}", ACCENT),
        ("Active Cleaned Posts", f"{summary['cleaned_rows']:,}", GREEN),
        ("Quarantined Rows", f"{summary['quarantined_rows']}", AMBER),
        ("Mean Engagement Rate", f"{summary['overall_mean_er_pct']:.2f}%", ACCENT),
        ("Median Engagement Rate", f"{summary['overall_median_er_pct']:.2f}%", GREEN),
        ("Viral Outliers Flagged", f"{summary['viral_outlier_posts']}", AMBER),
    ]
    for idx, (lbl, val, col) in enumerate(cards):
        col_i, row_i = idx % 3, idx // 3
        x0, y0 = 50 + col_i * 375, 140 + row_i * 170
        d1.rounded_rectangle([x0, y0, x0 + 345, y0 + 140], radius=14, fill=CARD, outline=BORDER, width=2)
        d1.text((x0 + 24, y0 + 24), lbl, fill=MUTED, font=load_font(18))
        d1.text((x0 + 24, y0 + 62), val, fill=col, font=load_font(40))

    d1.rounded_rectangle([50, 495, W - 50, 625], radius=14, fill=CARD, outline=BORDER, width=2)
    d1.text((76, 518), "Engagement Rate Formula:  (Likes + Comments + Shares) / NULLIF(Views, 0) * 100", fill=TEXT, font=load_font(22))
    d1.text((76, 560), f"Quarantined: {summary['duplicates_removed']} duplicates | {summary['deleted_or_private_quarantined']} deleted/private | 1 invalid date | 1 negative | 1 corrupted zero-view", fill=MUTED, font=load_font(17))
    frames.append(img1)

    # Slide 2: Top Content Types Ranked
    img2 = Image.new("RGB", (W, H), BG)
    d2 = ImageDraw.Draw(img2)
    draw_header(d2, "Top Content Types Ranked by Engagement Rate", "Sports & Entertainment Active Valid Posts", "Slide 2 / 4")
    cts = summary["top_content_types"]
    max_er = max(c["avg_er_pct"] for c in cts)
    for i, ct in enumerate(cts):
        y = 140 + i * 82
        d2.text((50, y + 10), f"#{ct['rank_by_avg_er']}  {ct['content_type']}", fill=TEXT, font=load_font(22))
        bar_w = int((ct["avg_er_pct"] / max_er) * 560)
        d2.rounded_rectangle([360, y + 8, 920, y + 44], radius=8, fill=CARD, outline=BORDER)
        d2.rounded_rectangle([360, y + 8, 360 + bar_w, y + 44], radius=8, fill=ACCENT)
        d2.text((940, y + 10), f"{ct['avg_er_pct']:.2f}%  ({ct['post_count']} posts)", fill=GREEN, font=load_font(20))
    frames.append(img2)

    # Slide 3: Best Posting Day & Hour
    img3 = Image.new("RGB", (W, H), BG)
    d3 = ImageDraw.Draw(img3)
    draw_header(d3, "Optimal Posting Schedule Analysis", "Peak Engagement Windows (UTC)", "Slide 3 / 4")
    bd = summary["best_day"]
    bh = summary["best_hour"]
    bs = summary["best_day_hour_slot"]
    blocks = [
        ("Best Posting Day", bd["day_of_week_name"], f"Mean ER: {bd['avg_er_pct']:.2f}%  |  Median: {bd['median_er_pct']:.2f}%  |  {int(bd['post_count'])} posts", GREEN),
        ("Best Posting Hour (UTC)", f"{int(bh['hour_of_day']):02d}:00 UTC", f"Mean ER: {bh['avg_er_pct']:.2f}%  |  Median: {bh['median_er_pct']:.2f}%  |  {int(bh['post_count'])} posts", ACCENT),
        ("Best Day × Hour Slot", f"{bs['day_of_week_name']} {int(bs['hour_of_day']):02d}:00 UTC", f"Mean ER: {bs['avg_er_pct']:.2f}%  |  {int(bs['post_count'])} posts", AMBER),
    ]
    for i, (ttl, big, sub, col) in enumerate(blocks):
        y = 135 + i * 165
        d3.rounded_rectangle([60, y, W - 60, y + 135], radius=14, fill=CARD, outline=BORDER, width=2)
        d3.text((90, y + 18), ttl, fill=MUTED, font=load_font(18))
        d3.text((90, y + 48), big, fill=col, font=load_font(36))
        d3.text((90, y + 96), sub, fill=TEXT, font=load_font(18))
    frames.append(img3)

    # Slide 4: Edge-Case & 10-Post Verification
    img4 = Image.new("RGB", (W, H), BG)
    d4 = ImageDraw.Draw(img4)
    draw_header(d4, "Live Verification & Key Edge-Case Tests", "Python ETL = SQLite Star-Schema Replica = Manual Formula Audit", "Slide 4 / 4")
    checks = [
        ("Test Case 1: Zero Views", "POST_ZERO_001 & POST_ZERO_002 safely return 0.0000% ER (no ZeroDivisionError)", GREEN),
        ("Test Case 2: Corrupted Zero Views", "POST_ZERO_003 (0 views, 21 engagements) quarantined cleanly", AMBER),
        ("Test Case 3: Deleted / Private Posts", "POST_DEL_001..003 quarantined and excluded from active fact table", GREEN),
        ("Test Case 4: Viral Outliers", "POST_VIRAL_001..003 flagged; mean vs median & non-outlier baseline tracked", ACCENT),
        ("Test Case 5: 10-Post Audit", "10 / 10 sampled posts match manual, Python & SQL engagement rates", GREEN),
    ]
    for i, (k, v, col) in enumerate(checks):
        y = 130 + i * 102
        d4.rounded_rectangle([60, y, W - 60, y + 84], radius=12, fill=CARD, outline=col, width=2)
        d4.text((88, y + 14), k, fill=col, font=load_font(20))
        d4.text((88, y + 44), v, fill=TEXT, font=load_font(17))
    frames.append(img4)

    OUT_GIF.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=frames[1:],
        duration=2600,
        loop=0,
    )
    print(f"Generated animated walkthrough -> {OUT_GIF}")


if __name__ == "__main__":
    main()
