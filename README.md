# The Epistemic Century

Static site for The Epistemic Century. No build step; serve the repo root (e.g. `python3 -m http.server`).

- `index.html`, `styles.css`, `reader.js`: the page. `reader.js` renders the essay PDF inline with PDF.js (falls back to an `<iframe>`).
- `assets/century.svg`: the hero grid, one column per year of the century; regenerate with `python3 tools/century_grid.py`.
- `assets/tec-logo.svg`: full lockup, cream on #1C1C1C. `assets/tec-logo-ink.svg`: ink-only, transparent background for light surfaces. `assets/tec-mark.svg`: the TEC square.
- `essay/the-epistemic-century.pdf`: Volume I. Source is `essay/src/essay.html` + `essay/src/print.css`; rebuild with

  ```sh
  uv run --with weasyprint --with fonttools --with brotli python essay/src/build.py
  ```

- `essay/book/`: the Founder's Edition hardcover (Lulu, 6 x 9 in casewrap) built from the same essay source. Edit the preface/dedication constants in `essay/book/build.py`, then run `uv run --with weasyprint --with fonttools --with brotli --with numpy --with pillow --with img2pdf python essay/book/build.py`; it writes `essay/book/out/interior.pdf` and `essay/book/out/cover.pdf` (cover spine sized from Lulu's hardcover table).
- Policy pages (`/legal/`, `/privacy/`, ...): edit `content/policies/<route>.md`, then run `python3 tools/build_pages.py`. It regenerates every `<route>/index.html` and the shared header and footer, including those in `index.html`. Effective and last-updated dates are set at the top of the script.
- Writing: each entry in `WRITING` in `tools/build_pages.py` is rendered from its HTML source (Volume I: `essay/src/essay.html`) to `/writing/<slug>/`, and listed in `feed.xml` and `sitemap.xml`. To add a volume, add an entry and a row to the Writing list in `index.html`, then run `python3 tools/build_pages.py`.
- `vendor/pdfjs/`: self-hosted PDF.js 4.10.38 (Apache-2.0), so the site makes no third-party requests.
- `fonts/`: Crimson Pro and Inter (SIL OFL, licenses alongside).
