# -*- coding: utf-8 -*-
"""Render the full review screenshot set from an S3-MINI page stub.

Every string is fictional. No debug/toolbar/test-account marker is drawn.
A single status-bar template is applied to every image. Two resolutions are
produced from the same page list: review set and high-resolution set.
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT_PATH = "C:/Windows/Fonts/msyh.ttc"
FONT_BD = "C:/Windows/Fonts/msyhbd.ttc"

REVIEW_W, REVIEW_H = 375, 812
HIRES_W, HIRES_H = 1170, 2532  # 3x review, for web/promotional use

# Fictional enterprises only. No real person or enterprise names.
PAGES = [
    ("01", "Splash & brand entry", "Brand splash with fictional tagline"),
    ("02", "Login & member auth", "Sign-in with a fictional member account"),
    ("03", "Home dashboard", "Today's highlights across the member space"),
    ("04", "Resource hall", "Fictional supply/demand listings"),
    ("05", "Resource detail", "One fictional resource listing detail"),
    ("06", "Resource map", "Street-level fictional map markers"),
    ("07", "Event list", "Upcoming fictional member events"),
    ("08", "Event registration", "Registration form with fictional data"),
    ("09", "Event ticket", "Electronic ticket for a fictional event"),
    ("10", "Member feed", "Fictional member posts and updates"),
    ("11", "My membership", "Membership card with fictional ID"),
    ("12", "Assistant chat", "Fictional Q&A with the member assistant"),
]

BG = (247, 249, 252)
PRIMARY = (0, 82, 217)
TEXT = (31, 38, 52)
MUTED = (110, 119, 138)
CARD = (255, 255, 255)
LINE = (224, 230, 240)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    # Fail closed: a fallback font has no CJK glyphs and would silently render
    # blank text into the screenshots.
    return ImageFont.truetype(FONT_BD if bold else FONT_PATH, size)


# Single source of truth for every string drawn into an image. The gate scans
# this list directly, so a debug/marker string cannot hide in a drawing branch.
DRAWN_TEXTS: list[str] = [
    "9:41", "会员空间 · 虚构演示数据", "连接资源 · 赋能会员", "示例会员空间（虚构）",
    "示例条目 · 无真实企业或个人信息", "首页", "资源", "活动", "我的",
]
DRAWN_TEXTS += [title for _no, title, _purpose in PAGES]

# Per-page fictional line items (also drawn text, registered for the gate).
DETAILS: dict[str, list[str]] = {
    "01": ["欢迎使用示例会员空间", "仅供界面展示的虚构内容"],
    "02": ["账号：demo_member（虚构）", "登录后可浏览会员专属内容"],
    "03": ["今日活动 3 场（虚构）", "待处理对接 2 条（虚构）"],
    "04": ["示例科技 · 供需对接（虚构）", "云栖制造 · 场地合作（虚构）"],
    "05": ["资源编号 EX-0007（虚构）", "联系人：示例联系人（虚构）"],
    "06": ["街道级示例标记 A / B / C", "地图数据均为虚构示例"],
    "07": ["示例行业沙龙 · 周六（虚构）", "会员交流茶歇 · 周日（虚构）"],
    "08": ["姓名：示例姓名（虚构）", "参与企业：示例企业（虚构）"],
    "09": ["电子票号 TK-0001（虚构）", "场次：示例活动（虚构）"],
    "10": ["示例会员发布了新动态（虚构）", "资源对接成功案例（虚构）"],
    "11": ["会员卡号 MC-0001（虚构）", "会员等级：示例等级（虚构）"],
    "12": ["您好，请问如何发布资源？（示例）", "可在资源大厅点击发布（示例）"],
}
for _lines in DETAILS.values():
    DRAWN_TEXTS.extend(_lines)


def draw_status_bar(d: ImageDraw.ImageDraw, w: int, scale: float) -> None:
    """One unified status-bar template; identical across every screenshot."""
    h = int(44 * scale)
    f = font(int(14 * scale), bold=True)
    d.text((int(18 * scale), int(10 * scale)), "9:41", font=f, fill=TEXT)
    # signal bars (four ascending) + Wi-Fi arc + battery, all drawn identically.
    x = w - int(96 * scale)
    for i in range(4):
        bh = int((4 + i * 3) * scale)
        d.rectangle([x + i * int(7 * scale), h - int(12 * scale) - bh,
                     x + i * int(7 * scale) + int(4 * scale), h - int(12 * scale)], fill=TEXT)
    wx = x + int(36 * scale)
    for r in (3, 6, 9):
        d.arc([wx - r * scale, h - int(10 * scale) - r * scale,
               wx + r * scale, h - int(10 * scale) + r * scale], 200, 340, fill=TEXT, width=max(1, int(1.5 * scale)))
    bx = x + int(62 * scale)
    d.rounded_rectangle([bx, h - int(20 * scale), bx + int(24 * scale), h - int(8 * scale)],
                        radius=int(3 * scale), outline=TEXT, width=max(1, int(1.2 * scale)))
    d.rectangle([bx + int(2 * scale), h - int(18 * scale), bx + int(19 * scale), h - int(10 * scale)], fill=TEXT)


def card(d, x, y, w, h, scale):
    d.rounded_rectangle([x, y, x + w, y + h], radius=int(10 * scale), fill=CARD, outline=LINE,
                        width=max(1, int(1 * scale)))


def render_page(no: str, title: str, w: int, h: int, out: Path) -> None:
    scale = w / REVIEW_W
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    draw_status_bar(d, w, scale)

    pad = int(16 * scale)
    top = int(56 * scale)
    # header
    d.text((pad, top), title, font=font(int(20 * scale), bold=True), fill=TEXT)
    d.text((pad, top + int(30 * scale)), "会员空间 · 虚构演示数据", font=font(int(12 * scale)), fill=MUTED)

    # header accent
    d.rounded_rectangle([pad, top + int(58 * scale), w - pad, top + int(112 * scale)],
                        radius=int(10 * scale), fill=PRIMARY)
    d.text((pad + int(14 * scale), top + int(70 * scale)), "连接资源 · 赋能会员", font=font(int(17 * scale), bold=True), fill=(255, 255, 255))
    d.text((pad + int(14 * scale), top + int(94 * scale)), "示例会员空间（虚构）", font=font(int(11 * scale)), fill=(225, 235, 255))

    # three fictional cards with page-specific line items
    y = top + int(126 * scale)
    for i, line in enumerate(DETAILS[no]):
        ch = int(74 * scale)
        card(d, pad, y + i * (ch + int(10 * scale)), w - 2 * pad, ch, scale)
        d.rounded_rectangle([pad + int(12 * scale), y + i * (ch + int(10 * scale)) + int(14 * scale),
                             pad + int(52 * scale), y + i * (ch + int(10 * scale)) + int(48 * scale)],
                            radius=int(8 * scale), fill=(232, 240, 255))
        d.text((pad + int(66 * scale), y + i * (ch + int(10 * scale)) + int(16 * scale)),
               line, font=font(int(14 * scale)), fill=TEXT)
        d.text((pad + int(66 * scale), y + i * (ch + int(10 * scale)) + int(42 * scale)),
               "示例条目 · 无真实企业或个人信息", font=font(int(10 * scale)), fill=MUTED)

    # bottom tab bar, same across pages
    ty = h - int(56 * scale)
    d.line([(0, ty), (w, ty)], fill=LINE, width=max(1, int(1 * scale)))
    for i, label in enumerate(("首页", "资源", "活动", "我的")):
        cx = int((i + 0.5) * w / 4)
        col = PRIMARY if i == 0 else MUTED
        d.text((cx - int(14 * scale), ty + int(16 * scale)), label, font=font(int(12 * scale)), fill=col)

    img.save(out)


def main() -> None:
    for set_name, (w, h) in {
        "review": (REVIEW_W, REVIEW_H),
        "hires": (HIRES_W, HIRES_H),
    }.items():
        outdir = ROOT / "screenshots" / set_name
        outdir.mkdir(parents=True, exist_ok=True)
        for no, title, _purpose in PAGES:
            render_page(no, title, w, h, outdir / f"{no}_{set_name}.png")
    manifest = [
        {"no": no, "page": title, "purpose": purpose,
         "review_file": f"screenshots/review/{no}_review.png",
         "hires_file": f"screenshots/hires/{no}_hires.png",
         "data_source": "fictional stub",
         "debug_hidden": "Y", "status_bar_unified": "Y"}
        for no, title, purpose in PAGES
    ]
    (ROOT / "docs" / "checklist.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"rendered {len(PAGES)} pages x 2 sets; checklist {len(manifest)} rows")


if __name__ == "__main__":
    main()
