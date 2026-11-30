# Screenshot checklist and specification

| No. | Page / function | Purpose | Review file | Hi-res file | Data source | Debug hidden | Status bar |
|---|---|---|---|---|---|---|---|
| 01 | Splash & brand entry | Brand splash with fictional tagline | `01_review.png` | `01_hires.png` | fictional stub | Y | Y |
| 02 | Login & member auth | Sign-in with a fictional member account | `02_review.png` | `02_hires.png` | fictional stub | Y | Y |
| 03 | Home dashboard | Today's highlights across the member space | `03_review.png` | `03_hires.png` | fictional stub | Y | Y |
| 04 | Resource hall | Fictional supply/demand listings | `04_review.png` | `04_hires.png` | fictional stub | Y | Y |
| 05 | Resource detail | One fictional resource listing detail | `05_review.png` | `05_hires.png` | fictional stub | Y | Y |
| 06 | Resource map | Street-level fictional map markers | `06_review.png` | `06_hires.png` | fictional stub | Y | Y |
| 07 | Event list | Upcoming fictional member events | `07_review.png` | `07_hires.png` | fictional stub | Y | Y |
| 08 | Event registration | Registration form with fictional data | `08_review.png` | `08_hires.png` | fictional stub | Y | Y |
| 09 | Event ticket | Electronic ticket for a fictional event | `09_review.png` | `09_hires.png` | fictional stub | Y | Y |
| 10 | Member feed | Fictional member posts and updates | `10_review.png` | `10_hires.png` | fictional stub | Y | Y |
| 11 | My membership | Membership card with fictional ID | `11_review.png` | `11_hires.png` | fictional stub | Y | Y |
| 12 | Assistant chat | Fictional Q&A with the member assistant | `12_review.png` | `12_hires.png` | fictional stub | Y | Y |

## Specification

| Item | Value |
|---|---|
| Review dimensions | 375 x 812 px (mini-program viewport) |
| Hi-res dimensions | 1170 x 2532 px (3x, website and promotional materials) |
| Format | PNG, RGB, no transparency |
| Status bar | One unified template: 9:41, identical signal/Wi-Fi/battery drawing; byte-identical strip verified across pages |
| Fictional data | Every enterprise/person entry is a fictional stub labelled "fictional"; no real personal or enterprise information |
| Debug information | None: no debug toolbar, vConsole, mock labels, test-account watermark or development badge |
| Naming | `<number>_review.png` / `<number>_hires.png`, one file per checklist number |
| Coverage | 12 pages in both sets (>= 10 required) |
| Client name | Not present; "example member space (fictional)" used throughout |
| Integration point | Rendered from an S3-MINI page stub; swap to the running S3-MINI build when available |

Sizes follow a documented stub specification (the ticket did not fix numeric
dimensions). At submission time the reviewer should re-check the then-current
mini-program/store screenshot rules; the renderer's dimension constants are in
`tools/make_screenshots.py` (`REVIEW_W/H`, `HIRES_W/H`) and can be changed in
one place if the platform spec changes.
