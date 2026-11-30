# Review Submission Screenshot Checklist, Specifications & Package

A complete screenshot set for mini-program review submission and app-store
listing, plus a matching high-resolution set for the website and promotional
materials. 12 pages (>= 10 required), all populated with fictional data.

## What is inside

| Path | Content |
|---|---|
| `docs/checklist.json` | Machine-readable checklist, 12 rows (no., page, purpose, two files, flags) |
| `docs/checklist.md` | Human-readable checklist and specification |
| `screenshot_package.xlsx` | Excel package: checklist sheet + specification sheet |
| `screenshots/review/01_review.png` … `12_review.png` | Review set, 375 x 812 px |
| `screenshots/hires/01_hires.png` … `12_hires.png` | Hi-res set, 1170 x 2532 px |
| `tools/make_screenshots.py` | Renderer from the S3-MINI page stub (fictional strings only) |
| `tools/make_package.py` | Builds the Excel package from the checklist |
| `tools/verify_gates.py` | 11 mechanical gates (counts, filenames, flags, resolution, non-blank, status bar) |
| `verification_log.md` | Real commands and raw outputs |

## Filename ↔ checklist number rule

Each checklist number N has exactly one review file `NN_review.png` and one
hi-res file `NN_hires.png`. Gates G2 and G8 assert set equality between
filenames and checklist numbers for both sets (no missing, extra or misnamed).

## Specification summary

- Review: 375 x 812 px; hi-res: 1170 x 2532 px (3x); PNG RGB.
- One unified status bar template on every page (9:41, identical signal/Wi-Fi/
  battery drawing). Gate G7 compares the top strip byte-for-byte across pages.
- No real enterprise/person names. Every data entry is a fictional stub marked
  "fictional". No debug toolbar, vConsole, mock labels, test-account watermark
  or development badge in any drawn string (gate G5).
- No client name; "example member space (fictional)" is used instead.

## S3-MINI integration point (stub)

`tools/make_screenshots.py` renders the page list from a local stub. When the
S3-MINI v1 build is available, replace the page stub data with the running
build's pages; the checklist numbers, filename rule and all gates remain the
same. No third-party SDK and no environment-specific secret is used.

## Running verification

```bash
python tools/make_screenshots.py
python tools/make_package.py
python tools/verify_gates.py
```

Requires Python 3 + Pillow + openpyxl (versions recorded in `verification_log.md`).
