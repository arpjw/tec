"""Render content/policies/*.md to /<route>/index.html and write the shared footer into every page.

Run from the repo root: python3 tools/build_pages.py
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICIES = ROOT / "content" / "policies"
EFFECTIVE = "November 28, 2026"
UPDATED = "November 28, 2026"

FOOTER_ROWS = [
    [("legal", "Legal Disclosures"), ("risk", "Investment Risk"), ("conflicts", "Conflicts of Interest")],
    [("terms", "Terms of Use"), ("privacy", "Privacy Policy"), ("cookies", "Cookie Policy"), ("accessibility", "Accessibility")],
    [("editorial", "Editorial Standards"), ("copyright", "Copyright"), ("security", "Security"), ("contact", "Contact")],
]
DISCLAIMER = (
    "The Epistemic Century is privately capitalized and does not accept external investor capital. "
    "Publications are provided for informational and research purposes and do not constitute personalized "
    "investment advice or an offer to buy or sell securities."
)


def footer(current=None):
    rows = []
    for row in FOOTER_ROWS:
        links = []
        for route, label in row:
            attr = ' aria-current="page"' if route == current else ""
            links.append(f'<li><a href="/{route}/"{attr}>{label}</a></li>')
        rows.append(f'        <ul class="foot__row">{"".join(links)}</ul>')
    return (
        '<!-- footer:start -->\n'
        '    <footer class="foot">\n'
        '      <nav class="foot__links" aria-label="Legal and policies">\n'
        + "\n".join(rows) + "\n"
        '      </nav>\n'
        f'      <p class="foot__disclaimer">{DISCLAIMER}</p>\n'
        '      <p class="foot__copy">&copy; 2026 The Epistemic Century LLC. All rights reserved.</p>\n'
        '    </footer>\n'
        '    <!-- footer:end -->'
    )


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(https://[^\s<]+?)(?=[.,;:]?(?:\s|$))", r'<a href="\1">\1</a>', text)
    text = re.sub(r"\b([\w.+-]+@[\w-]+\.[\w.]+\w)", r'<a href="mailto:\1">\1</a>', text)
    return text


def render(md):
    blocks = [b.strip() for b in md.strip().split("\n\n") if b.strip()]
    title = blocks.pop(0).lstrip("# ").strip()
    out = []
    for b in blocks:
        if b.startswith("### "):
            heading = b[4:].strip()
            slug = re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")
            out.append(f'<h2 id="{slug}">{inline(heading)}</h2>')
        elif b.startswith("- "):
            items = "".join(f"<li>{inline(line[2:])}</li>" for line in b.splitlines())
            out.append(f"<ul>{items}</ul>")
        elif b.startswith("> "):
            out.append(f"<blockquote><p>{inline(b[2:])}</p></blockquote>")
        else:
            out.append(f"<p>{inline(' '.join(b.splitlines()))}</p>")
    return title, "\n        ".join(out)


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#1c1c1c">
  <title>{title} · The Epistemic Century</title>
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon.png" type="image/png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="stylesheet" href="/styles.css">
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <div class="page page--doc">
    <a class="home-link" href="/">&larr; Home</a>
    <main class="doc" id="main">
      <header class="doc__head">
        <h1>{title}</h1>
        <dl class="doc__dates"><div><dt>Effective</dt><dd>{effective}</dd></div><div><dt>Last updated</dt><dd>{updated}</dd></div></dl>
      </header>
      <div class="doc__body">
        {body}
      </div>
    </main>
    {footer}
  </div>
</body>
</html>
"""


def main():
    for md in sorted(POLICIES.glob("*.md")):
        route = md.stem
        title, body = render(md.read_text())
        out = ROOT / route / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(PAGE.format(title=html.escape(title), body=body, effective=EFFECTIVE, updated=UPDATED, footer=footer(route)))
        print(out.relative_to(ROOT))
    index = ROOT / "index.html"
    text = index.read_text()
    text = re.sub(r"<!-- footer:start -->.*?<!-- footer:end -->", lambda _: footer(), text, flags=re.S)
    index.write_text(text)


if __name__ == "__main__":
    main()
