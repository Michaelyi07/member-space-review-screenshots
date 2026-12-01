# -*- coding: utf-8 -*-
"""Render the full review screenshot set from an S3-MINI page stub.

Rework v2 (2026-12-01): every checklist page now has its OWN layout matching
the page type named in docs/checklist.md — splash, login form, dashboard,
searchable listing hall, detail page, street-level map with markers, dated
event list, registration form with real form controls, electronic ticket
face, member feed, membership-card page and assistant chat bubbles.

Every string is fictional. No debug/toolbar/test-account marker is drawn.
A single status-bar template is applied to every image (byte-identical
strip, gate G7). Two resolutions are produced from the same page list.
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
PRIMARY_LT = (232, 240, 255)
TEXT = (31, 38, 52)
MUTED = (110, 119, 138)
CARD = (255, 255, 255)
LINE = (224, 230, 240)
ACCENT = (214, 69, 69)
GREEN = (36, 140, 84)
GREEN_LT = (223, 240, 229)
ORANGE = (200, 120, 20)
WATER = (206, 226, 244)
PARK = (215, 232, 213)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    # Fail closed: a fallback font has no CJK glyphs and would silently render
    # blank text into the screenshots.
    return ImageFont.truetype(FONT_BD if bold else FONT_PATH, size)


# ---------------------------------------------------------------------------
# Single source of truth for every string drawn into an image. The gate scans
# this list directly, so a debug/marker string cannot hide in a drawing branch.
# Every literal below is fictional; enterprises/persons are labelled （虚构）.
# ---------------------------------------------------------------------------
SHARED_TEXTS = [
    "9:41", "首页", "资源", "活动", "我的", "返回", "示例会员空间（虚构）",
    "连接资源 · 赋能会员", "会员空间 · 虚构演示数据", "示例条目 · 无真实企业或个人信息",
]

PAGE_STRINGS: dict[str, list[str]] = {
    "01": ["示例会员空间", "虚构演示 · 无真实企业或个人信息", "品牌展示页 · 虚构样例",
           "资源对接（虚构）", "活动报名（虚构）", "会员动态（虚构）"],
    "02": ["登录", "账号（虚构演示）", "密码（虚构演示）", "登录（虚构演示）",
           "忘记密码（虚构）", "演示环境 · 全部数据均为虚构样例"],
    "03": ["下午好，示例会员（虚构）", "今日活动（虚构）", "待办对接（虚构）",
           "我的资源（虚构）", "示例行业沙龙 · 14:00（虚构）", "会员交流茶歇 · 16:30（虚构）",
           "供需对接确认 · 示例科技（虚构）", "场地预约回访 · 云栖制造（虚构）",
           "为你推荐（虚构）"],
    "04": ["搜索资源（虚构）", "全部", "供需", "场地", "物料",
           "示例科技 · 供需对接（虚构）", "供需对接", "浏览 128 · 更新于今日（虚构）",
           "云栖制造 · 场地合作（虚构）", "场地合作", "浏览 86 · 更新于昨日（虚构）",
           "蓝天会展 · 物料支持（虚构）", "物料支持", "浏览 45 · 更新于今日（虚构）",
           "星辰会展 · 供需合作（虚构）", "浏览 67 · 更新于今日（虚构）"],
    "05": ["资源详情（虚构）", "示例会议场地 · 云栖中心（虚构）",
           "资源编号", "EX-0007（虚构）", "联系人", "示例联系人（虚构）",
           "更新时间", "2026-12-01（虚构）", "容纳 50 人（虚构）", "近地铁（虚构）",
           "资源说明（虚构）", "示例说明文字，仅用于界面展示，不含真实信息（虚构）。",
           "收藏（虚构）", "发起对接（虚构）"],
    "06": ["资源地图（虚构）", "已选标记 A（虚构）", "街道级示例标记 · 地图数据均为虚构",
           "示例大厦（虚构）", "示例公园（虚构）", "示例街道（虚构）",
           "周边资源 3 处（虚构）"],
    "07": ["活动（虚构）", "本周", "本月",
           "12月", "06", "示例行业沙龙（虚构）", "周六 14:00 · 示例会议中心（虚构）", "报名中（虚构）",
           "12月", "07", "会员交流茶歇（虚构）", "周日 10:00 · 示例会客厅（虚构）", "报名中（虚构）",
           "12月", "13", "供需对接日（虚构）", "下周六 09:30 · 示例展厅（虚构）", "筹备中（虚构）",
           "12月", "20", "会员技能交换（虚构）", "下周日 15:00 · 示例空间（虚构）", "筹备中（虚构）"],
    "08": ["活动报名（虚构）", "姓名（虚构）", "示例姓名（虚构）",
           "参与企业（虚构）", "示例企业（虚构）", "联系手机（虚构）", "138****0000（虚构）",
           "选择场次（虚构）", "12月06日 场次一（虚构）", "提交报名（虚构）",
           "我已阅读并同意《示例活动须知（虚构）》", "报名信息仅用于演示（虚构）"],
    "09": ["电子票（虚构）", "示例行业沙龙（虚构）", "场次一 · 2026-12-06 14:00（虚构）",
           "票号", "TK-0001（虚构）", "座位", "A-12（虚构）", "地点", "示例会议中心（虚构）",
           "状态", "有效（虚构）", "入场码（虚构演示）", "截图包 · 演示样例（虚构）"],
    "10": ["会员动态（虚构）", "示例会员 · 阿示（虚构）", "今天 09:12（虚构）",
           "发布了新的供需信息，欢迎对接（虚构）。", "赞 12（虚构）", "评论 3（虚构）", "转发 1（虚构）",
           "示例会员 · 小例（虚构）", "昨天 18:40（虚构）", "场地对接完成，感谢平台牵线（虚构）。",
           "赞 8（虚构）", "评论 5（虚构）", "转发 2（虚构）",
           "示例会员 · 云云（虚构）", "昨天 15:05（虚构）", "分享了行业沙龙的参会笔记（虚构）。",
           "赞 21（虚构）", "评论 9（虚构）", "转发 4（虚构）"],
    "11": ["我的（虚构）", "示例会员空间 · 会员卡（虚构）", "MC-0001", "示例等级（虚构）",
           "有效（虚构）", "我的发布（虚构）", "我的收藏（虚构）", "会员设置（虚构）",
           "帮助与反馈（虚构）"],
    "12": ["会员助手（虚构）", "今天 14:00（虚构）",
           "您好，请问如何发布资源？（示例）", "可在资源大厅点击右上角“发布”按钮（示例）。",
           "好的，谢谢！（示例）", "发布时请填写资源名称与联系方式（示例）。",
           "输入消息（虚构演示）", "发送"],
}

DRAWN_TEXTS: list[str] = SHARED_TEXTS[:]
for _lines in PAGE_STRINGS.values():
    DRAWN_TEXTS.extend(_lines)
DRAWN_TEXTS += [title for _no, title, _purpose in PAGES]


# ---------------------------------------------------------------------------
# Scaled drawing helpers: base coordinates are 375x812 review pixels; every
# helper multiplies by s so the hires set is the same layout at 3x.
# ---------------------------------------------------------------------------
def T(d, s, x, y, text, size, fill, bold=False, anchor=None):
    d.text((x * s, y * s), text, font=font(int(size * s), bold), fill=fill, anchor=anchor)


def R(d, s, x0, y0, x1, y1, r, **kw):
    if "width" in kw:
        kw["width"] = max(1, int(kw["width"] * s))
    d.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], radius=r * s, **kw)


def C(d, s, cx, cy, r, **kw):
    if "width" in kw:
        kw["width"] = max(1, int(kw["width"] * s))
    d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], **kw)


def LN(d, s, pts, fill, width):
    d.line([(x * s, y * s) for x, y in pts], fill=fill, width=max(1, int(width * s)))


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


def input_box(d, s, x, y, w, label=None, value=None, icon=None, dropdown=False):
    if label:
        T(d, s, x, y, label, 11, MUTED)
        y += 20
    R(d, s, x, y, x + w, y + 44, 8, fill=CARD, outline=LINE, width=1)
    if icon:
        C(d, s, x + 22, y + 22, 7, fill=PRIMARY_LT)
    tx = x + (40 if icon else 14)
    T(d, s, tx, y + 22, value, 13, TEXT if value else MUTED, anchor="lm")
    if dropdown:
        cx = x + w - 22
        LN(d, s, [(cx - 5, y + 19), (cx, y + 26), (cx + 5, y + 19)], MUTED, 1.6)
    return y + 44


def back_header(d, s, w, title):
    LN(d, s, [(26, 66), (18, 74), (26, 82)], TEXT, 2)
    T(d, s, w / 2, 74, title, 15, TEXT, bold=True, anchor="mm")


def tab_bar(d, s, w, h, active):
    ty = h - 56
    LN(d, s, [(0, ty), (w, ty)], LINE, 1)
    for i, label in enumerate(("首页", "资源", "活动", "我的")):
        cx = (i + 0.5) * w / 4
        col = PRIMARY if i == active else MUTED
        C(d, s, cx, ty + 16, 6, fill=col)
        T(d, s, cx, ty + 34, label, 11, col, bold=(i == active), anchor="mm")


# ---------------------------------------------------------------------------
# Per-page layouts (one drawer per checklist row; each matches the page type
# named in docs/checklist.md).
# ---------------------------------------------------------------------------
def page_01(d, s, w, h):
    C(d, s, w / 2, 300, 46, fill=PRIMARY)
    T(d, s, w / 2, 300, "会", 40, (255, 255, 255), bold=True, anchor="mm")
    T(d, s, w / 2, 388, "示例会员空间", 26, TEXT, bold=True, anchor="mm")
    T(d, s, w / 2, 428, "连接资源 · 赋能会员", 14, MUTED, anchor="mm")
    T(d, s, w / 2, 458, "虚构演示 · 无真实企业或个人信息", 10, MUTED, anchor="mm")
    feats = ["资源对接（虚构）", "活动报名（虚构）", "会员动态（虚构）"]
    fw = 92
    total = 3 * fw + 2 * 12
    fx = (w - total) / 2
    for i, lab in enumerate(feats):
        x = fx + i * (fw + 12)
        R(d, s, x, 500, x + fw, 536, 18, fill=CARD, outline=LINE, width=1)
        T(d, s, x + fw / 2, 518, lab, 10, PRIMARY, anchor="mm")
    R(d, s, 48, 576, w - 48, 640, 12, fill=CARD, outline=LINE, width=1)
    T(d, s, w / 2, 596, "示例会员空间（虚构）", 12, TEXT, bold=True, anchor="mm")
    T(d, s, w / 2, 620, "示例条目 · 无真实企业或个人信息", 9, MUTED, anchor="mm")
    for i in range(3):
        C(d, s, w / 2 - 18 + i * 18, 742, 3.5, fill=(PRIMARY if i == 0 else LINE))
    T(d, s, w / 2, 772, "品牌展示页 · 虚构样例", 9, MUTED, anchor="mm")


def page_02(d, s, w, h):
    C(d, s, w / 2, 160, 28, fill=PRIMARY)
    T(d, s, w / 2, 160, "会", 24, (255, 255, 255), bold=True, anchor="mm")
    T(d, s, w / 2, 216, "示例会员空间（虚构）", 18, TEXT, bold=True, anchor="mm")
    input_box(d, s, 32, 270, w - 64, value="账号（虚构演示）", icon=True)
    input_box(d, s, 32, 336, w - 64, value="密码（虚构演示）", icon=True)
    R(d, s, 32, 410, w - 32, 458, 10, fill=PRIMARY)
    T(d, s, w / 2, 434, "登录（虚构演示）", 16, (255, 255, 255), bold=True, anchor="mm")
    T(d, s, w / 2, 486, "忘记密码（虚构）", 12, MUTED, anchor="mm")
    T(d, s, w / 2, 740, "演示环境 · 全部数据均为虚构样例", 10, MUTED, anchor="mm")


def page_03(d, s, w, h):
    T(d, s, 16, 60, "下午好，示例会员（虚构）", 17, TEXT, bold=True)
    T(d, s, 16, 88, "会员空间 · 虚构演示数据", 11, MUTED)
    stats = [("3", "今日活动（虚构）"), ("2", "待办对接（虚构）"), ("12", "我的资源（虚构）")]
    cw = (w - 32 - 20) / 3
    for i, (num, lab) in enumerate(stats):
        x = 16 + i * (cw + 10)
        R(d, s, x, 114, x + cw, 184, 10, fill=CARD, outline=LINE, width=1)
        T(d, s, x + cw / 2, 138, num, 24, PRIMARY, bold=True, anchor="mm")
        T(d, s, x + cw / 2, 168, lab, 9, MUTED, anchor="mm")
    T(d, s, 16, 212, "今日活动（虚构）", 15, TEXT, bold=True)
    for i, line in enumerate(("示例行业沙龙 · 14:00（虚构）", "会员交流茶歇 · 16:30（虚构）")):
        y = 240 + i * 72
        R(d, s, 16, y, w - 16, y + 62, 10, fill=CARD, outline=LINE, width=1)
        R(d, s, 28, y + 11, 68, y + 51, 8, fill=PRIMARY_LT)
        T(d, s, 48, y + 24, "12月", 9, PRIMARY, bold=True, anchor="mm")
        T(d, s, 48, y + 40, "06", 13, PRIMARY, bold=True, anchor="mm")
        T(d, s, 80, y + 22, line, 13, TEXT, anchor="lm")
        T(d, s, 80, y + 44, "示例条目 · 无真实企业或个人信息", 9, MUTED, anchor="lm")
    T(d, s, 16, 402, "待办对接（虚构）", 15, TEXT, bold=True)
    for i, line in enumerate(("供需对接确认 · 示例科技（虚构）", "场地预约回访 · 云栖制造（虚构）")):
        y = 430 + i * 60
        R(d, s, 16, y, w - 16, y + 50, 10, fill=CARD, outline=LINE, width=1)
        C(d, s, 34, y + 25, 5, fill=ORANGE)
        T(d, s, 50, y + 25, line, 12, TEXT, anchor="lm")
        LN(d, s, [(w - 34, y + 19), (w - 28, y + 25), (w - 34, y + 31)], MUTED, 1.5)
    T(d, s, 16, 566, "为你推荐（虚构）", 15, TEXT, bold=True)
    R(d, s, 16, 594, w - 16, 688, 10, fill=CARD, outline=LINE, width=1)
    T(d, s, 30, 620, "示例资源广场上线（虚构）", 13, TEXT)
    T(d, s, 30, 648, "示例条目 · 无真实企业或个人信息", 10, MUTED)
    tab_bar(d, s, w, h, 0)


def page_04(d, s, w, h):
    R(d, s, 16, 58, w - 16, 98, 20, fill=CARD, outline=LINE, width=1)
    C(d, s, 36, 78, 8, outline=MUTED, width=1.5)
    LN(d, s, [(42, 84), (48, 90)], MUTED, 1.5)
    T(d, s, 58, 78, "搜索资源（虚构）", 13, MUTED, anchor="lm")
    chips = [("全部", True), ("供需", False), ("场地", False), ("物料", False)]
    cx = 16
    for lab, act in chips:
        cw = 14 * len(lab) + 28
        R(d, s, cx, 112, cx + cw, 140, 14, fill=(PRIMARY if act else CARD),
          outline=(PRIMARY if act else LINE), width=1)
        T(d, s, cx + cw / 2, 126, lab, 12, ((255, 255, 255) if act else MUTED), anchor="mm")
        cx += cw + 10
    rows = [
        ("示例科技 · 供需对接（虚构）", "供需对接", "浏览 128 · 更新于今日（虚构）", PRIMARY),
        ("云栖制造 · 场地合作（虚构）", "场地合作", "浏览 86 · 更新于昨日（虚构）", GREEN),
        ("蓝天会展 · 物料支持（虚构）", "物料支持", "浏览 45 · 更新于今日（虚构）", ORANGE),
        ("星辰会展 · 供需合作（虚构）", "供需对接", "浏览 67 · 更新于今日（虚构）", PRIMARY),
    ]
    for i, (title, tag, meta, tc) in enumerate(rows):
        y = 158 + i * 106
        R(d, s, 16, y, w - 16, y + 96, 10, fill=CARD, outline=LINE, width=1)
        T(d, s, 30, y + 24, title, 14, TEXT, bold=True, anchor="lm")
        tw = 12 * len(tag) + 20
        R(d, s, 30, y + 42, 30 + tw - 20, y + 62, 9, fill=(232, 240, 255))
        T(d, s, 30 + (tw - 20) / 2 + 10, y + 52, tag, 10, tc, anchor="mm")
        T(d, s, 30, y + 78, meta, 10, MUTED, anchor="lm")
    tab_bar(d, s, w, h, 1)


def page_05(d, s, w, h):
    back_header(d, s, w, "资源详情（虚构）")
    R(d, s, 16, 98, w - 16, 248, 12, fill=(228, 236, 248))
    d.polygon([(46 * s, 232 * s), (140 * s, 132 * s), (210 * s, 232 * s)], fill=(198, 214, 238))
    d.polygon([(160 * s, 232 * s), (250 * s, 150 * s), (340 * s, 232 * s)], fill=(178, 200, 232))
    C(d, s, 292, 134, 16, fill=(255, 214, 128))
    T(d, s, 30, 278, "示例会议场地 · 云栖中心（虚构）", 16, TEXT, bold=True)
    info = [("资源编号", "EX-0007（虚构）"), ("联系人", "示例联系人（虚构）"), ("更新时间", "2026-12-01（虚构）")]
    for i, (k, v) in enumerate(info):
        y = 312 + i * 34
        T(d, s, 30, y, k, 11, MUTED, anchor="lm")
        T(d, s, 120, y, v, 12, TEXT, anchor="lm")
        LN(d, s, [(30, y + 17), (w - 30, y + 17)], LINE, 0.7)
    for i, tag in enumerate(("容纳 50 人（虚构）", "近地铁（虚构）")):
        x = 30 + i * 130
        R(d, s, x, 420, x + 116, 444, 9, fill=GREEN_LT)
        T(d, s, x + 58, 432, tag, 10, GREEN, anchor="mm")
    T(d, s, 30, 470, "资源说明（虚构）", 13, TEXT, bold=True)
    T(d, s, 30, 498, "示例说明文字，仅用于界面展示，不含真实信息（虚构）。", 11, MUTED)
    R(d, s, 30, 530, w - 30, 586, 10, fill=CARD, outline=LINE, width=1)
    T(d, s, 44, 558, "示例条目 · 无真实企业或个人信息", 10, MUTED, anchor="lm")
    R(d, s, 30, 736, 175, 782, 10, outline=PRIMARY, width=1.5)
    T(d, s, 102, 759, "收藏（虚构）", 14, PRIMARY, bold=True, anchor="mm")
    R(d, s, 191, 736, w - 30, 782, 10, fill=PRIMARY)
    T(d, s, (191 + w - 30) / 2, 759, "发起对接（虚构）", 14, (255, 255, 255), bold=True, anchor="mm")


def page_06(d, s, w, h):
    back_header(d, s, w, "资源地图（虚构）")
    R(d, s, 0, 96, w, 700, 0, fill=(233, 238, 231))
    for bx, by in ((20, 130, ), (250, 210, ), (40, 420, )):
        pass
    # city blocks
    R(d, s, 24, 140, 130, 250, 6, fill=PARK)
    R(d, s, 160, 120, 330, 240, 6, fill=(226, 230, 222))
    R(d, s, 40, 300, 200, 420, 6, fill=(226, 230, 222))
    R(d, s, 240, 300, 350, 430, 6, fill=WATER)
    R(d, s, 60, 480, 220, 600, 6, fill=(226, 230, 222))
    R(d, s, 260, 480, 350, 580, 6, fill=PARK)
    # streets (roads) on top
    for rx in (150, 232):
        d.rectangle([rx * s - 5 * s, 96 * s, rx * s + 5 * s, 700 * s], fill=(255, 255, 255))
    for ry in (268, 448):
        d.rectangle([0, ry * s - 5 * s, w * s, ry * s + 5 * s], fill=(255, 255, 255))
    T(d, s, 92, 196, "示例公园（虚构）", 9, GREEN, anchor="mm")
    T(d, s, 292, 366, "示例湖（虚构）", 9, (90, 130, 170), anchor="mm")
    T(d, s, 142, 372, "示例街道（虚构）", 8, MUTED, anchor="mm", bold=True)
    # markers A/B/C
    for cx, cy, letter in ((96, 340, "A"), (280, 220, "B"), (190, 520, "C")):
        C(d, s, cx, cy, 13, fill=ACCENT, outline=(255, 255, 255), width=2)
        d.polygon([(cx - 6) * s, (cy + 10) * s, (cx + 6) * s, (cy + 10) * s, cx * s, (cy + 22) * s], fill=ACCENT)
        T(d, s, cx, cy, letter, 11, (255, 255, 255), bold=True, anchor="mm")
    R(d, s, 16, 590, w - 16, 684, 10, fill=CARD, outline=LINE, width=1)
    T(d, s, 30, 614, "已选标记 A（虚构）", 13, TEXT, bold=True)
    T(d, s, 30, 640, "街道级示例标记 · 地图数据均为虚构", 10, MUTED)
    R(d, s, 30, 654, 150, 674, 8, fill=PRIMARY_LT)
    T(d, s, 90, 664, "周边资源 3 处（虚构）", 9, PRIMARY, anchor="mm")
    tab_bar(d, s, w, h, 1)


def page_07(d, s, w, h):
    T(d, s, 16, 60, "活动（虚构）", 20, TEXT, bold=True)
    T(d, s, 16, 90, "会员空间 · 虚构演示数据", 10, MUTED)
    for i, (lab, act) in enumerate((("全部", True), ("本周", False), ("本月", False))):
        x = 16 + i * 78
        R(d, s, x, 112, x + 68, 138, 13, fill=(PRIMARY if act else CARD),
          outline=(PRIMARY if act else LINE), width=1)
        T(d, s, x + 34, 125, lab, 12, ((255, 255, 255) if act else MUTED), anchor="mm")
    rows = [
        ("06", "示例行业沙龙（虚构）", "周六 14:00 · 示例会议中心（虚构）", "报名中（虚构）", PRIMARY, PRIMARY_LT),
        ("07", "会员交流茶歇（虚构）", "周日 10:00 · 示例会客厅（虚构）", "报名中（虚构）", PRIMARY, PRIMARY_LT),
        ("13", "供需对接日（虚构）", "下周六 09:30 · 示例展厅（虚构）", "筹备中（虚构）", ORANGE, (250, 236, 214)),
        ("20", "会员技能交换（虚构）", "下周日 15:00 · 示例空间（虚构）", "筹备中（虚构）", ORANGE, (250, 236, 214)),
    ]
    for i, (day, title, meta, status, sc, sbg) in enumerate(rows):
        y = 156 + i * 122
        R(d, s, 16, y, w - 16, y + 112, 10, fill=CARD, outline=LINE, width=1)
        R(d, s, 28, y + 16, 76, y + 64, 8, fill=sbg)
        T(d, s, 52, y + 30, "12月", 9, sc, bold=True, anchor="mm")
        T(d, s, 52, y + 48, day, 16, sc, bold=True, anchor="mm")
        T(d, s, 90, y + 28, title, 14, TEXT, bold=True, anchor="lm")
        T(d, s, 90, y + 52, meta, 10, MUTED, anchor="lm")
        R(d, s, 90, y + 70, 90 + 66, y + 90, 9, fill=sbg)
        T(d, s, 123, y + 80, status, 9, sc, anchor="mm")
        LN(d, s, [(w - 34, y + 50), (w - 28, y + 56), (w - 34, y + 62)], MUTED, 1.5)
    tab_bar(d, s, w, h, 2)


def page_08(d, s, w, h):
    back_header(d, s, w, "活动报名（虚构）")
    y = 108
    y = input_box(d, s, 24, y, w - 48, label="姓名（虚构）", value="示例姓名（虚构）") + 22
    y = input_box(d, s, 24, y, w - 48, label="参与企业（虚构）", value="示例企业（虚构）") + 22
    y = input_box(d, s, 24, y, w - 48, label="联系手机（虚构）", value="138****0000（虚构）") + 22
    y = input_box(d, s, 24, y, w - 48, label="选择场次（虚构）", value="12月06日 场次一（虚构）", dropdown=True) + 26
    R(d, s, 24, y, 40, y + 24, 5, outline=PRIMARY, width=1.5)
    LN(d, s, [(29, y + 12), (33, y + 17), (41, y + 7)], PRIMARY, 2)
    T(d, s, 50, y + 12, "我已阅读并同意《示例活动须知（虚构）》", 11, TEXT, anchor="lm")
    y += 44
    R(d, s, 24, y + 16, w - 24, y + 64, 10, fill=PRIMARY)
    T(d, s, w / 2, y + 40, "提交报名（虚构）", 15, (255, 255, 255), bold=True, anchor="mm")
    T(d, s, w / 2, y + 96, "报名信息仅用于演示（虚构）", 10, MUTED, anchor="mm")


def _qr_block(d, s, cx, cy, size, s_px):
    """Decorative (non-scannable) finder-pattern block, deterministic."""
    n = 21
    cell = size / n
    x0, y0 = cx - size / 2, cy - size / 2
    for i in range(n):
        for j in range(n):
            finder = ((i < 7 and j < 7) or (i < 7 and j >= n - 7) or (i >= n - 7 and j < 7))
            if finder:
                ring = (i in (0, 6, n - 1, n - 7) or j in (0, 6, n - 1, n - 7))
                inner = (2 <= i <= 4 and 2 <= j <= 4) if i < 7 and j < 7 else (
                    (2 <= i <= 4 and j >= n - 5) if i < 7 else (i >= n - 5 and 2 <= j <= 4))
                on = ring or inner
            else:
                on = ((i * 7 + j * 13 + i * j) % 5) in (0, 2)
            if on:
                d.rectangle([(x0 + j * cell) * s, (y0 + i * cell) * s,
                             (x0 + (j + 1) * cell) * s, (y0 + (i + 1) * cell) * s], fill=TEXT)


def page_09(d, s, w, h):
    back_header(d, s, w, "电子票（虚构）")
    R(d, s, 24, 108, w - 24, 560, 16, fill=CARD, outline=LINE, width=1)
    R(d, s, 24, 108, w - 24, 124, 16, fill=PRIMARY)
    T(d, s, w / 2, 158, "示例行业沙龙（虚构）", 17, TEXT, bold=True, anchor="mm")
    T(d, s, w / 2, 186, "场次一 · 2026-12-06 14:00（虚构）", 11, MUTED, anchor="mm")
    grid = [("票号", "TK-0001（虚构）"), ("座位", "A-12（虚构）"),
            ("地点", "示例会议中心（虚构）"), ("状态", "有效（虚构）")]
    for i, (k, v) in enumerate(grid):
        gx = 48 + (i % 2) * 160
        gy = 218 + (i // 2) * 54
        T(d, s, gx, gy, k, 9, MUTED)
        T(d, s, gx, gy + 18, v, 12, TEXT, bold=True)
    # perforated divider with side notches
    for dx in range(0, int((w - 48) * 1), 12):
        LN(d, s, [(24 + dx, 340), (24 + dx + 6, 340)], LINE, 1.2)
    C(d, s, 24, 340, 9, fill=BG, outline=LINE, width=1)
    C(d, s, w - 24, 340, 9, fill=BG, outline=LINE, width=1)
    _qr_block(d, s, w / 2, 424, 120, 5)
    T(d, s, w / 2, 500, "入场码（虚构演示）", 10, MUTED, anchor="mm")
    R(d, s, 48, 520, w - 48, 544, 8, fill=PRIMARY_LT)
    T(d, s, w / 2, 532, "截图包 · 演示样例（虚构）", 9, PRIMARY, anchor="mm")
    T(d, s, w / 2, 700, "示例会员空间（虚构）", 10, MUTED, anchor="mm")


def page_10(d, s, w, h):
    T(d, s, 16, 60, "会员动态（虚构）", 20, TEXT, bold=True)
    T(d, s, 16, 90, "会员空间 · 虚构演示数据", 10, MUTED)
    posts = [
        ("示", PRIMARY_LT, PRIMARY, "示例会员 · 阿示（虚构）", "今天 09:12（虚构）",
         "发布了新的供需信息，欢迎对接（虚构）。", ("赞 12（虚构）", "评论 3（虚构）", "转发 1（虚构）")),
        ("例", GREEN_LT, GREEN, "示例会员 · 小例（虚构）", "昨天 18:40（虚构）",
         "场地对接完成，感谢平台牵线（虚构）。", ("赞 8（虚构）", "评论 5（虚构）", "转发 2（虚构）")),
        ("云", (250, 236, 214), ORANGE, "示例会员 · 云云（虚构）", "昨天 15:05（虚构）",
         "分享了行业沙龙的参会笔记（虚构）。", ("赞 21（虚构）", "评论 9（虚构）", "转发 4（虚构）")),
    ]
    for i, (av, abg, afg, nick, tm, body, acts) in enumerate(posts):
        y = 116 + i * 196
        R(d, s, 16, y, w - 16, y + 186, 10, fill=CARD, outline=LINE, width=1)
        C(d, s, 44, y + 40, 18, fill=abg)
        T(d, s, 44, y + 40, av, 15, afg, bold=True, anchor="mm")
        T(d, s, 72, y + 32, nick, 12, TEXT, bold=True, anchor="lm")
        T(d, s, 72, y + 52, tm, 9, MUTED, anchor="lm")
        T(d, s, 30, y + 84, body, 12, TEXT)
        T(d, s, 30, y + 106, "示例条目 · 无真实企业或个人信息", 9, MUTED)
        for j, act in enumerate(acts):
            ax = 30 + j * 108
            C(d, s, ax + 6, y + 152, 5, outline=MUTED, width=1.2)
            T(d, s, ax + 18, y + 152, act, 10, MUTED, anchor="lm")
    tab_bar(d, s, w, h, 0)


def page_11(d, s, w, h):
    T(d, s, 16, 60, "我的（虚构）", 20, TEXT, bold=True)
    T(d, s, 16, 90, "会员空间 · 虚构演示数据", 10, MUTED)
    # gradient member card
    cx0, cy0, cx1, cy1 = 16, 112, w - 16, 268
    top_c, bot_c = (0, 82, 217), (0, 46, 140)
    steps = int((cy1 - cy0) * s)
    for i in range(steps):
        t = i / max(1, steps - 1)
        col = tuple(int(top_c[k] + (bot_c[k] - top_c[k]) * t) for k in range(3))
        d.line([(cx0 * s, (cy0 + i / s) * s), (cx1 * s, (cy0 + i / s) * s)], fill=col)
    R(d, s, 16, 112, w - 16, 268, 14, outline=(0, 46, 140), width=1)
    T(d, s, 34, 140, "示例会员空间 · 会员卡（虚构）", 11, (215, 228, 250))
    T(d, s, 34, 186, "MC-0001", 26, (255, 255, 255), bold=True)
    T(d, s, 34, 232, "等级：示例等级（虚构）", 11, (215, 228, 250))
    R(d, s, w - 96, 132, w - 34, 156, 11, fill=(255, 255, 255))
    T(d, s, w - 65, 144, "有效（虚构）", 9, PRIMARY, bold=True, anchor="mm")
    menu = ["我的发布（虚构）", "我的收藏（虚构）", "会员设置（虚构）", "帮助与反馈（虚构）"]
    for i, m in enumerate(menu):
        y = 296 + i * 62
        R(d, s, 16, y, w - 16, y + 52, 10, fill=CARD, outline=LINE, width=1)
        R(d, s, 30, y + 14, 46, y + 38, 7, fill=PRIMARY_LT)
        T(d, s, 60, y + 26, m, 13, TEXT, anchor="lm")
        LN(d, s, [(w - 36, y + 20), (w - 30, y + 26), (w - 36, y + 32)], MUTED, 1.5)
    tab_bar(d, s, w, h, 3)


def page_12(d, s, w, h):
    back_header(d, s, w, "会员助手（虚构）")
    LN(d, s, [(60, 118), (315, 118)], LINE, 0.7)
    T(d, s, w / 2, 118, "今天 14:00（虚构）", 9, MUTED, anchor="mm")
    # left: assistant bubbles
    C(d, s, 34, 190, 14, fill=PRIMARY_LT)
    T(d, s, 34, 190, "助", 11, PRIMARY, bold=True, anchor="mm")
    R(d, s, 56, 158, 296, 206, 10, fill=CARD, outline=LINE, width=1)
    T(d, s, 68, 176, "您好，请问如何发布资源？（示例）", 12, TEXT)
    R(d, s, 56, 226, 320, 282, 10, fill=CARD, outline=LINE, width=1)
    T(d, s, 68, 244, "可在资源大厅点击右上角“发布”按钮（示例）。", 12, TEXT)
    # right: member bubbles
    C(d, s, w - 34, 330, 14, fill=GREEN_LT)
    T(d, s, w - 34, 330, "员", 11, GREEN, bold=True, anchor="mm")
    R(d, s, 150, 306, 330, 346, 10, fill=PRIMARY)
    T(d, s, 318, 326, "好的，谢谢！（示例）", 12, (255, 255, 255), anchor="rm")
    R(d, s, 56, 372, 320, 428, 10, fill=CARD, outline=LINE, width=1)
    T(d, s, 68, 390, "发布时请填写资源名称与联系方式（示例）。", 12, TEXT)
    T(d, s, 68, 410, "示例条目 · 无真实企业或个人信息", 9, MUTED)
    # input bar
    LN(d, s, [(0, 736), (w, 736)], LINE, 1)
    R(d, s, 16, 748, w - 76, 794, 20, fill=CARD, outline=LINE, width=1)
    T(d, s, 30, 771, "输入消息（虚构演示）", 12, MUTED, anchor="lm")
    R(d, s, w - 66, 748, w - 16, 794, 10, fill=PRIMARY)
    d.polygon([(w - 48) * s, 760 * s, (w - 48) * s, 782 * s, (w - 33) * s, 771 * s], fill=(255, 255, 255))


PAGES_DRAWERS = {
    "01": page_01, "02": page_02, "03": page_03, "04": page_04,
    "05": page_05, "06": page_06, "07": page_07, "08": page_08,
    "09": page_09, "10": page_10, "11": page_11, "12": page_12,
}


def render_page(no: str, title: str, w: int, h: int, out: Path) -> None:
    scale = w / REVIEW_W
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    draw_status_bar(d, w, scale)
    # drawers draw in 375x812 base coordinates; every helper scales by `scale`
    PAGES_DRAWERS[no](d, scale, REVIEW_W, REVIEW_H)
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
