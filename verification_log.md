# Verification Log — Review Screenshot Package

## Environment (real)

```
$ python -c "import sys,PIL,openpyxl;print('python',sys.version.split()[0],'Pillow',PIL.__version__,'openpyxl',openpyxl.__version__)"
python 3.13.14 Pillow 13.0.0 openpyxl 3.1.5
```

OS: Windows (64-bit). Screenshots rendered with Pillow; package built with
openpyxl. No browser, no login, no third-party SDK involved.

## Rework round 2 (2026-12-01) — what changed and why

The first delivery was returned with two major items, both fixed in this
revision:

1. **The Excel package contained no screenshots** (no `xl/media/` entries).
   Fix: `screenshot_package.xlsx` now has four sheets — the two original text
   sheets plus `Review screenshots` and `Hi-res screenshots`, each embedding
   one image per checklist row (image + number + page name + purpose).
   New gate **G5c** verifies the embedded images from the same zip point of
   view the reviewer used: `xl/media/` must contain >= 24 images.
2. **All 12 review screenshots were one two-card list template with a
   different title.** Fix: `tools/make_screenshots.py` was rewritten with one
   distinct layout per checklist page — brand splash, login form, dashboard
   with stat cards, searchable listing hall with filter chips, resource
   detail with info rows and action buttons, street-level map (blocks,
   roads, water, park, A/B/C marker pins), dated event list, registration
   form (labelled inputs, dropdown, consent checkbox, submit button),
   electronic ticket face (info grid, perforation with side notches,
   decorative non-scannable code block), member feed with avatars and
   action rows, membership-card page with gradient card face, assistant
   chat with left/right bubbles and input bar. New gate **G5d** prevents a
   regression: pairwise content-mask IoU across the review set must stay
   below 0.80 (a shared template with re-labelled text scores ~0.88-0.93;
   the new distinct layouts score at most 0.52).

Everything else (checklist rows, filenames, dimensions, unified status bar,
fictional data, no debug markers) is unchanged from the accepted parts of the
first delivery.

## Gate run (raw output, this revision)

```
$ python tools/verify_gates.py
==============================================================
[PASS] G1 checklist >= 10 pages
       rows=12
[PASS] G2 review verbatim filenames == checklist paths
       files=12 expected=12 missing=[] extra=[]
[PASS] G2 hires verbatim filenames == checklist paths
       files=12 expected=12 missing=[] extra=[]
[PASS] G3 every row fictional source
       rows=12
[PASS] G4 debug hidden + status unified flags
       all Y
[PASS] G5 no debug/test markers in drawn text
       scanned=164 strings hits=[]
[PASS] G5b Excel package sheets+rows+filenames
       sheets=['Screenshot checklist', 'Screenshot specification', 'Review screenshots', 'Hi-res screenshots'] rows=12 files_match=True
[PASS] G5c package embeds screenshots (xl/media)
       embedded_images=24 embed_sheets_present=True
[PASS] G5e embedded-image dimension/size caps
       images=24 all dims in [(375, 812), (1170, 2532)] per-file<=2MB package<=25MB
[PASS] G5d pages pairwise visually distinct (content-mask IoU < 0.80)
       pairs=66 too_similar=none
[PASS] G6 review resolution + non-blank
       checked=12 all ok
[PASS] G7 review unified status bar
       identical across all pages
[PASS] G9 review PNG bytes == fresh render (no post-hoc overlay)
       12 images byte-identical to renderer output
[PASS] G6 hires resolution + non-blank
       checked=12 all ok
[PASS] G7 hires unified status bar
       identical across all pages
[PASS] G9 hires PNG bytes == fresh render (no post-hoc overlay)
       12 images byte-identical to renderer output
[PASS] G8 hi-res set == review set
       review=12 hires=12
==============================================================
ALL GATES: PASS


```

## Negative control for G5d (the returned defect is actually caught)

The first delivery's renderer (commit 92b6ee8) was re-run for all 12 pages
and the full 66-pair matrix checked against the G5d metric:

```
OLD same-template set (12 pages): pairs=66, IoU range 0.878-0.932,
pairs over the 0.80 gate line: 66 of 66
-> G5d verdict on the OLD set: FAIL (correctly detects the returned defect)

NEW set (this revision): pairs=66, IoU range 0.022-0.524,
pairs over the 0.80 gate line: 0 of 66
-> G5d verdict: PASS with a wide margin (worst pair 05~11 = 0.524)
```

Notes:
- G7 compares the top status-bar strip with `ImageChops.difference` across all
  12 pages of each set; identical means a single unified status bar template.
- G5 scans the strings actually drawn into images (`DRAWN_TEXTS` /
  `PAGE_STRINGS` in the renderer are the single source of truth), not the
  renderer's own comments.
- G6 checks every PNG has the specified dimensions and >= 1% non-white pixels.
- G9 re-renders every page and requires the shipped PNG to be byte-identical,
  so no overlay/watermark can be added after rendering.

## Package build (raw output, this revision)

```
$ python tools/make_package.py
wrote screenshot_package.xlsx sheets: ['Screenshot checklist', 'Screenshot specification', 'Review screenshots', 'Hi-res screenshots']

$ python -c "import zipfile;print(len([n for n in zipfile.ZipFile('screenshot_package.xlsx').namelist() if n.startswith('xl/media/')]))"
24
```
