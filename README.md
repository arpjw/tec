# The Epistemic Century

Static site for The Epistemic Century. No build step; serve the repo root (e.g. `python3 -m http.server`).

- `index.html`, `styles.css`, `reader.js`: the page. `reader.js` renders the essay PDF inline with PDF.js (falls back to an `<iframe>`).
- `assets/tec-logo.svg`: full lockup, cream on #1C1C1C. `assets/tec-logo-ink.svg`: ink-only, transparent background for light surfaces. `assets/tec-mark.svg`: the TEC square.
- `essay/the-epistemic-century.pdf`: Volume I. Source is `essay/src/essay.html` + `essay/src/print.css`; rebuild with

  ```sh
  uv run --with weasyprint --with fonttools --with brotli python essay/src/build.py
  ```

- `fonts/`: Crimson Pro and Inter (SIL OFL, licenses alongside).
