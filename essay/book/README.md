# TEC hardcover series

These files build each volume of *The Epistemic Century* as a Lulu 6 x 9 in Hardcover Casewrap: a print-ready interior PDF and a one-piece cover PDF. Volume I (Founder's Edition, December 2026) set the series design. That design is fixed, so new volumes change content only.

| File | Holds | Change per volume? |
|---|---|---|
| `series.py` | Trim, bleed, margins, opening-page sink, frontispiece size, cover colors and positions, Lulu hardcover spine table | No |
| `book.css` | Typography: Crimson Pro, sizes, headings, running heads, folios, front matter, colophon | No |
| `volume_<n>.py` | Volume number, title, subtitle (`DEK`), author, dates, manuscript path, preface, dedication, motto, imprint, edition | Yes |
| `build.py` | Renders the interior and cover. Resolves words hyphenated across page turns and pads to an even page count | No |
| `verify.py` | Checks the built interior against the manuscript, notes, contents, and recto/verso placement | No |
| `manuscripts/` | Archived published manuscripts and the print edits applied to them | Add one per volume |

## Making a new volume

1. Write the essay as HTML in the same format as `essay/src/essay.html`. It needs:
   - a `<section class="contents">` list
   - `<h2>` sections
   - `class="fn"` note markers that link to `<li id>` entries in `<section class="notes">`
2. Copy `volume_i.py` to `volume_ii.py`. Set:
   - `NUMBER = 2`, `TITLE`, `TITLE_LINES` (the cover/title-page lines: an italic article, then the capitalized lines), `DEK`, `SOURCE`
   - `FIRST_PUBLISHED`, `PRINTED`, `COPYRIGHT_YEAR`
   - `PREFACE`/`DEDICATION`, or set either to `None` to leave it out
3. Edition:
   - **Standard printing:** set `EDITION = None`. This removes the edition name, the limitation and copy-number lines, the signature, and the "not for sale" footer.
   - **Limited printing:** fill in the `EDITION` dict (name, copies, copies_word, notice, footer).
4. Build the volume from the repo root:

       uv run --with weasyprint --with fonttools --with brotli --with numpy --with pillow --with img2pdf python essay/book/build.py volume_ii
       uv run python essay/book/verify.py volume_ii

   The PDFs go to `essay/book/out/volume-ii/`. The spine width is looked up from the final page count. Spine text is suppressed at 80 pages or fewer, per Lulu.
5. Upload the interior to Lulu. Download Lulu's generated cover template and confirm its total size matches the size `build.py` printed. Order a physical proof before the full run.

`out/` is gitignored. Before you overwrite them, copy the PDFs you plan to print or archive into `out/previous/`, or outside the repo.
