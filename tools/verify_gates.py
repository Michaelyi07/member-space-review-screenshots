# -*- coding: utf-8 -*-
"""Mechanical verification of the review submission screenshot deliverables."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageChops

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
RESULTS: list[tuple[str, bool, str]] = []


def gate(name: str, ok: bool, detail: str) -> None:
    RESULTS.append((name, ok, detail))


def main() -> None:
    checklist = json.loads((ROOT / "docs/checklist.json").read_text(encoding="utf-8"))
    numbers = [row["no"] for row in checklist]

    # AC1: no fewer than 10 pages, filenames correspond to checklist numbers.
    gate("G1 checklist >= 10 pages", len(checklist) >= 10, f"rows={len(checklist)}")
    for set_name, key in (("review", "review_file"), ("hires", "hires_file")):
        expected = {row[key] for row in checklist}
        actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "screenshots" / set_name).glob("*.png")}
        gate(f"G2 {set_name} verbatim filenames == checklist paths",
             actual == expected and len(actual) == len(numbers),
             f"files={len(actual)} expected={len(expected)} missing={sorted(expected-actual)} extra={sorted(actual-expected)}")

    # Data source + debug/status flags per checklist row.
    gate("G3 every row fictional source",
         all(r["data_source"] == "fictional stub" for r in checklist),
         f"rows={len(checklist)}")
    gate("G4 debug hidden + status unified flags",
         all(r["debug_hidden"] == "Y" and r["status_bar_unified"] == "Y" for r in checklist),
         "all Y" if all(r["debug_hidden"] == "Y" and r["status_bar_unified"] == "Y" for r in checklist) else "flag mismatch")

    # Import the renderer's single-source-of-truth drawn strings and scan ALL
    # of them (both English and Chinese debug/test markers).
    import sys as _sys
    _sys.path.insert(0, str(ROOT / "tools"))
    import make_screenshots as renderer
    drawn = " ".join(renderer.DRAWN_TEXTS).lower()
    markers = ["vconsole", "dev badge", "mock label", "test account", "watermark",
               "debug", "测试", "调试", "开发版", "内测", "测试账号", "水印"]
    hits = [m for m in markers if m in drawn]
    gate("G5 no debug/test markers in drawn text", not hits,
         f"scanned={len(renderer.DRAWN_TEXTS)} strings hits={hits}")

    # G5b: the Excel package is a required deliverable; verify it is readable,
    # has both sheets, >=10 checklist rows, and filenames match the checklist.
    try:
        from openpyxl import load_workbook
        wb = load_workbook(ROOT / "screenshot_package.xlsx")
        ws = wb["Screenshot checklist"]
        rows_in_xlsx = ws.max_row - 1
        xlsx_files = {ws.cell(r, 4).value for r in range(2, ws.max_row + 1)}
        xlsx_ok = ("Screenshot specification" in wb.sheetnames
                   and rows_in_xlsx >= 10
                   and xlsx_files == {row["review_file"] for row in checklist})
        gate("G5b Excel package sheets+rows+filenames", xlsx_ok,
             f"sheets={wb.sheetnames} rows={rows_in_xlsx} files_match={xlsx_files == {row['review_file'] for row in checklist}}")
    except Exception as e:
        gate("G5b Excel package sheets+rows+filenames", False, f"error: {e}")

    # Image checks: non-blank, resolution, unified status bar across each set.
    for set_name, (ew, eh) in (("review", (375, 812)), ("hires", (1170, 2532))):
        imgs = sorted((ROOT / "screenshots" / set_name).glob("*.png"))
        bad = []
        for p in imgs:
            im = Image.open(p).convert("RGB")
            if im.size != (ew, eh):
                bad.append(f"{p.name} size={im.size}")
            g = im.convert("L")
            nonblank = sum(1 for v in g.getdata() if v < 245) / (g.width * g.height)
            if nonblank < 0.01:
                bad.append(f"{p.name} blank={nonblank:.3f}")
        gate(f"G6 {set_name} resolution + non-blank", not bad,
             f"checked={len(imgs)} issues={bad[:3]}" if bad else f"checked={len(imgs)} all ok")

        # status-bar strip must be byte-identical across every page in a set.
        strip = None
        diffs = []
        for p in imgs:
            im = Image.open(p).convert("RGB").crop((0, 0, im.width, int(44 * im.width / 375)))
            if strip is None:
                strip = im
            elif ImageChops.difference(strip, im).getbbox() is not None:
                diffs.append(p.name)
        gate(f"G7 {set_name} unified status bar", not diffs,
             f"mismatches={diffs[:3]}" if diffs else "identical across all pages")

        # G9 (image-level): every shipped PNG must be byte-identical to a fresh
        # render from the renderer. A debug overlay/watermark added after
        # rendering would change bytes and FAIL here — no OCR needed.
        import tempfile
        mismatched = []
        for no, title, _purpose in renderer.PAGES:
            rel = f"screenshots/{set_name}/{no}_{set_name}.png"
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tf:
                tmppath = tf.name
            try:
                renderer.render_page(no, title, ew, eh, Path(tmppath))
                fresh = Path(tmppath).read_bytes()
            finally:
                Path(tmppath).unlink(missing_ok=True)
            shipped = (ROOT / rel).read_bytes()
            if fresh != shipped:
                mismatched.append(rel)
        gate(f"G9 {set_name} PNG bytes == fresh render (no post-hoc overlay)",
             not mismatched,
             f"mismatches={mismatched[:3]}" if mismatched else f"{len(imgs)} images byte-identical to renderer output")

    # Hi-res set covers the same page numbers as the review set.
    rnums = {p.stem.split("_")[0] for p in (ROOT / "screenshots/review").glob("*.png")}
    hnums = {p.stem.split("_")[0] for p in (ROOT / "screenshots/hires").glob("*.png")}
    gate("G8 hi-res set == review set", rnums == hnums, f"review={len(rnums)} hires={len(hnums)}")

    print("=" * 62)
    ok_all = True
    for name, ok, detail in RESULTS:
        ok_all = ok_all and ok
        print(f"[{'PASS' if ok else 'FAIL'}] {name}\n       {detail}")
    print("=" * 62)
    print("ALL GATES:", "PASS" if ok_all else "FAIL")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
