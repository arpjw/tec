# The Epistemic Century, Volume I — Founder's Edition: final production report

## Status
| Area | Status |
|---|---|
| Cover, interior design, front matter, colophon | **Design approved** by you, and unchanged in this pass |
| Interior PDF: geometry, fonts, color, blanks, contents, manuscript integrity | **Checked by me**: see the preflight table and `verify.py` |
| Cover PDF: resolution, sRGB color, flattening, safe areas, spine table | **Checked by me** against Lulu's Book Creation Guide |
| Cover total size (14.0 × 10.75 in) against Lulu's own custom template | **Waiting on Lulu**: Lulu only generates the template after the interior is uploaded |
| Paper shade, matte laminate, board wrap, color on navy cloth texture | **Waiting on a physical proof** |

This edition is **not yet fully print-ready**. Two steps remain: compare the cover to Lulu's template, and approve one physical proof.

## Production changelog (this pass)
- **Page geometry:** new margins, with running heads and folios moved inside Lulu's safety zone (see above).
- **Words split across a page turn:** none remain. The build now finds and fixes these automatically, either by tightening a paragraph's word spacing by up to 0.03 em or by keeping the word whole. With the new margins, only one fix was needed: "automatically" is kept whole. "independence," "inevitability," and "trustworthy" no longer fall at a page turn.
- **Table of contents:** hyphenated compounds can't split at the hyphen any more ("special-occasion" now stays on one line).
- **Running head:** the left-page head now comes from the volume title instead of being hard-coded.
- **Preface:** the closing paragraph is still on the same page as the signature block, and the whitespace is unchanged.
- **Unchanged:** the cover, frontispiece, dedication, colophon, edition quantity, limitation wording, and copy-number denominator. The manuscript text is also unchanged.
- **Templating:** `PREFACE`/`DEDICATION` can be set to `None`, `COPYRIGHT_YEAR` was added, and `verify.py` and `README.md` were added. I test-built a standard printing (`EDITION = None`, no preface or dedication). It had no edition, limitation, signature, or not-for-sale text, and showed VOLUME II correctly.
- **Archive:**
  - The published essay is at `manuscripts/volume-i-published.html` (the website version from before the print edits), and the print edits are in `manuscripts/volume-i-print-edits.diff`.
  - Revisions 1 and 2 of the PDFs are in `out/previous/`.

## Page geometry revision (after Lulu's interior preview)
Measured from the trim edge. "Head" and "folio" are the running header and page number; "head top edge" is the tallest letter of the header.
| | Previous (rev. 3) | Revised |
|---|---|---|
| Top / bottom margin | 0.80 / 0.95 in | 0.85 / 0.85 in |
| Inner / outer margin | 0.90 / 0.72 in | 0.95 / 0.75 in |
| Text block | 4.38 × 7.25 in | 4.30 × 7.30 in |
| Running head center (top edge) | 0.54 in (0.47 in, **inside Lulu's 0.5 in safety zone**) | 0.65 in (0.58 in) |
| Folio center (bottom edge) | 0.61 in (0.54 in) | 0.65 in (0.58 in) |
| Closest text to any trim edge | 0.47 in ✗ | 0.58 in ✓ |
| Pages | 36 | 36 (section X moves from p. 12 to p. 13; contents updated) |
| Cover | 14.0 × 10.75 in, 0.25 in spine | unchanged (same 24–84 page spine tier) |

Bleed: the interior PDF keeps 0.125 in bleed (6.25 × 9.25 in pages, 6 × 9 TrimBox), even though nothing runs to the edge. Lulu's Book Creation Guide gives this as the required page size for a 6 × 9 interior, and says Lulu "requires a 0.125 in bleed margin for all files." This also matches how Lulu's preview displayed the pages.

## Interior preflight
| Check | Result |
|---|---|
| Boxes | MediaBox = BleedBox = 6.25 × 9.25 in. TrimBox = 6 × 9 in, inset 0.125 in on every side. This matches Lulu's 6 × 9 page size and its required 0.125 in bleed ✓ |
| Margins | top 0.85, bottom 0.85, outer 0.75, inner 0.95 in (mirrored). Running heads and folios are centered 0.65 in from the trim. All text is at least 0.58 in from any trim edge, and Lulu requires at least 0.5 in safety ✓ |
| Page count | 36. Lulu's hardcover minimum is 24. Lulu's guide doesn't state a page-count increment; the build always pads to an even count ✓ |
| Blank pages | pp. 8, 10, 12, 32, 34, 36 are empty (every pixel white) and are left-hand pages or the last page ✓ |
| Openings on right-hand pages | Half-title 1, title 3, preface 5, dedication 9 (no page number), contents 11, essay 13, notes 33, colophon 35 ✓ |
| Contents | Page numbers 2 3 4 5 6 8 9 10 12 13 14 15 17 21 match the page numbers printed at the foot of each section's page ✓ |
| Fonts | Crimson Pro, Crimson Pro Italic, and Crimson Pro SemiBold Italic: all embedded and subset ✓ |
| Images | No raster images. Both emblems are vector ✓ |
| Color and transparency | Black only (prints as standard black-and-white on cream); no transparency or soft masks ✓ |
| Rendering | All 36 pages were rendered and inspected; no clipping or defects ✓ |

## Manuscript integrity (`verify.py`)
- Essay: 4,998 words match the source in order, with nothing missing, added, or duplicated. All 13 sections and the notes are present and in order.
- Preface (518 words) and dedication match the text you supplied word for word.
- Note markers 1 and 2 link to notes 1 and 2.
- The approved edits are still in place: the comma after "status or funding," the em dashes around "new drugs … legal outcomes," and three reviewers (one primary and two secondary).
- Dates and names are consistent throughout: first published October 11, 2026; printed December 2026; © 2026 Arya Somu; the firm founded November 2026; The Epistemic Century LLC; MMXXVI.

## Cover preflight
| Check | Result |
|---|---|
| Resolution | One 5600 × 4300 px image at 400 PPI over 14 × 10.75 in. Lulu requires 300–600 PPI ✓ |
| Color | sRGB with an embedded ICC profile, flattened, and no fonts (all text is part of the image) ✓ |
| Texture | JPEG quality 95 with no chroma subsampling. Inspected at 100%: no banding or blocking. The only regular pattern is the intended linen weave, about 57 threads per inch, which is too fine to beat against the press screen ✓ |
| Small type | The smallest cover type, VOLUME I, is 8 pt sage on navy and is clearly legible at 100% ✓ (proof will confirm) |
| Layout | 0.75 in wrap on each side, 6.125 in boards (6 in trim plus 0.125 in overhang), 0.25 in spine. Front type is centered on the board outside the 0.25 in hinge. All type is at least 1.25 in inside the trim, against Lulu's 0.5 in safety minimum ✓ |
| Spine | 36 pages falls in Lulu's 24–84 page tier, so the spine is 0.25 in. It has no text, following Lulu's rule of no spine text at 80 pages or fewer ✓ |
| **Unresolved** | The total size is calculated, not taken from Lulu's own template. After uploading the interior, download Lulu's template and confirm it is 14.0 × 10.75 in. Lulu's hardcover spine table depends only on page count, but confirm the template still matches once 60# cream paper is selected. |
| Finishes | No foil, embossing, or simulated finishes ✓ |

## Order settings
6 × 9 in · Hardcover Casewrap · Matte · Standard Black & White · 60# Cream. Order one proof copy before the run of three.

## Still waiting on your approval (not changed)
- "replication crisis … 1950" (anachronism)
- The ambiguous "it" in the courts section
- No citation for the claim about falling grant success rates
