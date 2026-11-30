# -*- coding: utf-8 -*-
"""Build the screenshot checklist/specification package (Excel workbook)."""
from __future__ import annotations

import json
from pathlib import Path

from openpyxl import Workbook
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

out = ROOT / "screenshot_package.xlsx"
wb.save(out)
print("wrote", out.name, "sheets:", wb.sheetnames)
