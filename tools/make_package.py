# -*- coding: utf-8 -*-
"""Build the screenshot checklist/specification package (Excel workbook).

Rework v2 (2026-12-01): the package now embeds every screenshot, one page
per row with its checklist number, page name and purpose — review set on
the "Review screenshots" sheet, high-resolution set on the "Hi-res
screenshots" sheet. The two text sheets (checklist / specification) are
kept. Gate G5c verifies the embedded images from the zip point of view
(xl/media/) and gate G5d keeps the pages visually distinct.
"""
from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
checklist = json.loads((ROOT / "docs/checklist.json").read_text(encoding="utf-8"))

wb = Workbook()

# Sheet 1: checklist
ws = wb.active
ws.title = "Screenshot checklist"
headers = ["No.", "Page / function", "Purpose", "Review file", "Hi-res file",
           "Dimensions (review)", "Dimensions (hi-res)", "Format", "Data source",
           "Debug hidden", "Status bar unified"]
ws.append(headers)
for c in ws[1]:
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="0052D9")
    c.alignment = Alignment(vertical="center")
for r in checklist:
    ws.append([
        r["no"], r["page"], r["purpose"], r["review_file"], r["hires_file"],
        "375x812 px", "1170x2532 px", "PNG", r["data_source"],
        r["debug_hidden"], r["status_bar_unified"],
    ])
widths = [6, 26, 34, 28, 28, 18, 18, 10, 18, 14, 18]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.freeze_panes = "A2"

# Sheet 2: specification
spec = wb.create_sheet("Screenshot specification")
spec_rows = [
    ["Item", "Specification"],
    ["Review set dimensions", "375 x 812 px (mini-program viewport, 9:16 portait)"],
    ["Hi-res set dimensions", "1170 x 2532 px (3x review, for website and promotional use)"],
    ["Format", "PNG, RGB, no transparency"],
    ["Status bar", "Single unified template on every page: 9:41, identical signal/Wi-Fi/battery drawing; verified byte-identical strip via ImageChops"],
    ["Data filling", "All fields populated with fictional stub data. Every enterprise/person entry labelled 'fictional'. No real personal or enterprise information."],
    ["Debug information", "No debug toolbar, no vConsole, no mock labels, no test-account watermark, no development badge. Renderer draws none; gate G5 scans drawn strings."],
    ["Filename rule", "One file per checklist number: <number>_review.png and <number>_hires.png. Set equality asserted by gate G2/G8."],
    ["Page coverage", "12 pages (>= 10 required), same page set in both resolutions."],
    ["Page layouts", "One distinct layout per checklist page (splash, login form, dashboard, listing hall, detail, street-level map with markers, dated event list, registration form, ticket face, feed, membership card, chat); pairwise pixel-difference asserted by gate G5d."],
    ["Embedded images", "Sheets 'Review screenshots' and 'Hi-res screenshots' embed one image per checklist row, labelled with number, page name and purpose. Embedded-image count verified from the zip point of view (gate G5c)."],
    ["Client name", "Not present. 'Example member space (fictional)' used in all screenshots."],
    ["S3-MINI integration", "Screenshots rendered from a local page stub (tools/make_screenshots.py); swap point: replace stub page data with S3-MINI running build when available."],
]
for row in spec_rows:
    spec.append(row)
for c in spec[1]:
    c.font = Font(bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="0052D9")
spec.column_dimensions["A"].width = 26
spec.column_dimensions["B"].width = 96
for row in spec.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top")


def embed_sheet(title: str, file_key: str, img_h: int) -> None:
    """One row per checklist page: number/page/purpose text + embedded image."""
    sh = wb.create_sheet(title)
    sh.column_dimensions["A"].width = 14
    sh.column_dimensions["B"].width = 30
    sh.column_dimensions["C"].width = 52
    sh.column_dimensions["D"].width = 24
    for c, t in zip(sh[1], ("No.", "Page / function", "Purpose", "Screenshot")):
        c.value = t
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="0052D9")
    row_h = img_h * 0.75 + 8  # px -> pt
    for i, r in enumerate(checklist):
        excel_row = i + 2
        sh.cell(excel_row, 1, r["no"])
        sh.cell(excel_row, 2, r["page"])
        sh.cell(excel_row, 3, r["purpose"])
        sh.cell(excel_row, 4, r[file_key])
        sh.row_dimensions[excel_row].height = row_h
        img_path = ROOT / r[file_key]
        img = XLImage(str(img_path))
        scale = img_h / img.height
        img.width = int(img.width * scale)
        img.height = img_h
        sh.add_image(img, f"E{excel_row}")


embed_sheet("Review screenshots", "review_file", 480)
embed_sheet("Hi-res screenshots", "hires_file", 480)

out = ROOT / "screenshot_package.xlsx"
wb.save(out)
print("wrote", out.name, "sheets:", wb.sheetnames)
