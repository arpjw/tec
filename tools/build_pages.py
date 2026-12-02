"""Render content/policies/*.md to /<route>/index.html, each WRITING entry to /writing/<slug>/index.html,
write feed.xml, sitemap.xml, robots.txt and 404.html, and write the shared header and footer into every page.

Run from the repo root: python3 tools/build_pages.py
"""
import html
import json
import re
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICIES = ROOT / "content" / "policies"
EFFECTIVE = "November 28, 2026"
UPDATED = "November 28, 2026"

FOOTER_COLUMNS = [
    ("Disclosures", [("legal", "Legal Disclosures"), ("risk", "Investment Risk"), ("conflicts", "Conflicts of Interest"), ("editorial", "Editorial Standards")]),
    ("Policies", [("terms", "Terms of Use"), ("privacy", "Privacy Policy"), ("cookies", "Cookie Policy"), ("accessibility", "Accessibility"), ("copyright", "Copyright"), ("security", "Security")]),
    ("Firm", [("#firm", "The Firm"), ("#writing", "Writing"), ("research", "Research Agenda"), ("#faq", "Questions"), ("contact", "Contact"), ("feed.xml", "RSS")]),
]
NAV = [("#firm", "Firm"), ("#writing", "Writing"), ("research", "Research"), ("#disclosures", "Disclosures"), ("#faq", "Questions")]
SITE = "https://theepistemiccentury.com"
EMAIL = "contact@theepistemiccentury.com"
X_URL = "https://x.com/EpistemicXXI"
AUTHOR = {"@type": "Person", "name": "Arya Somu", "url": "https://aryasomu.com"}
PUBLISHER = {"@type": "Organization", "name": "The Epistemic Century", "url": f"{SITE}/", "logo": f"{SITE}/favicon.png"}

# Newest first. Each entry renders to /writing/<slug>/ from its HTML source's <article class="essay">.
WRITING = [
    {
        "slug": "the-epistemic-century",
        "volume": "I",
        "title": "The Epistemic Century",
        "dek": "How AI could change the institutions that generate, test, fund, and act on claims.",
        "author": "Arya Somu",
        "published": "2026-10-11",
        "pages": 20,
        "pdf": "/essay/the-epistemic-century.pdf",
        "src": "essay/src/essay.html",
    },
]
AGENDA = [
    ('Intelligence and labor', [
        'The economics of artificial intelligence and machine abundance',
        'The commoditization of cognitive labor',
        'The changing economic value of human intelligence',
        'The economics of autonomous enterprises',
        'Robotics and the automation of the physical economy',
        'The future of employment, wages, and wealth distribution',
        'Monetary and fiscal policy in a post-labor economy',
    ]),
    ('Power and governance', [
        'The political economy of artificial general intelligence',
        'Recursive self-improvement and the intelligence explosion',
        'The emergence of sovereign artificial intelligence',
        'The concentration of capital, intelligence, and institutional power',
        'The empirical foundations and shortcomings of AI existential risk',
        'The geopolitical implications of technological acceleration',
    ]),
    ('Knowledge and institutions', [
        'Epistemic scarcity in an age of abundant information',
        'The economics of knowledge production and discovery',
        'Scientific discovery in the age of machine intelligence',
        'Prediction markets as institutions of collective intelligence',
        'The reliability of expert consensus under paradigm shifts',
        'The limits of long-horizon forecasting',
        'Institutional adaptation to accelerating technological change',
        'The transition from an industrial civilization to an epistemic civilization',
    ]),
    ('Markets and capital', [
        'Information asymmetry and the future of financial markets',
        'The evolution of systematic investing in an AI-native economy',
        'Capital allocation under radical technological uncertainty',
        'The sustainability of frontier AI capital expenditure',
        'The emergence of new asset classes in the intelligence economy',
        'The long-term investment implications of technological discontinuities',
    ]),
    ('Compute, energy, and industry', [
        'Semiconductor supply chains and computational sovereignty',
        'Energy abundance as a prerequisite for technological progress',
        'The economics of nuclear power and next-generation energy infrastructure',
        'Physical bottlenecks to digital progress',
        'American industrial competitiveness and technological leadership',
        'Space industrialization and extraterrestrial economic development',
        'Technological acceleration and environmental sustainability',
    ]),
    ('Progress and civilization', [
        'The opportunity costs of technological stagnation',
        'Longevity, biotechnology, and the economics of human health',
        'Demographic decline and the future of economic growth',
        'The philosophy of progress and civilizational optimism',
        'The measurement of civilizational progress',
        'The relationship between technological abundance and human flourishing',
    ]),
]

DISCLAIMER = (
    "The Epistemic Century is privately capitalized and does not accept external investor capital. "
    "Publications are provided for informational and research purposes and do not constitute personalized "
    "investment advice or an offer to buy or sell securities."
)


def href(route, home):
    if route.startswith("#"):
        return route if home else f"/{route}"
    return f"/{route}" if "." in route else f"/{route}/"


def header(current=None):
    home = current is None
    links = "".join(f'<a href="{href(r, home)}"{' aria-current="page"' if r == current else ""}>{label}</a>' for r, label in NAV)
    contact_attr = ' aria-current="page"' if current == "contact" else ""
    return (
        '<!-- header:start -->\n'
        '  <header class="nav">\n'
        '    <div class="nav__inner wrap">\n'
        '      <a class="brand" href="/"><img src="/assets/tec-mark.svg" alt="" width="26" height="24"><span>The Epistemic Century</span></a>\n'
        f'      <nav class="nav__links" aria-label="Primary">{links}</nav>\n'
        f'      <a class="button button--light nav__cta" href="/contact/"{contact_attr}>Contact</a>\n'
        '    </div>\n'
        '  </header>\n'
        '  <!-- header:end -->'
    )


def footer(current=None):
    home = current is None
    cols = []
    for title, links in FOOTER_COLUMNS:
        items = []
        for route, label in links:
            attr = ' aria-current="page"' if route == current else ""
            items.append(f'<li><a href="{href(route, home)}"{attr}>{label}</a></li>')
        cols.append(f'        <div><p class="foot__label">{title}</p><ul>{"".join(items)}</ul></div>')
    return (
        '<!-- footer:start -->\n'
        '  <footer class="foot">\n'
        '    <div class="wrap">\n'
        '      <div class="foot__top">\n'
        '        <p class="foot__motto">Understanding precedes conviction.</p>\n'
        '        <p class="foot__links">\n'
        f'          <a class="foot__mail" href="mailto:{EMAIL}">{EMAIL} <span aria-hidden="true">&nearr;</span></a>\n'
        f'          <a class="foot__mail" href="{X_URL}" rel="me">X @EpistemicXXI <span aria-hidden="true">&nearr;</span></a>\n'
        '        </p>\n'
        '      </div>\n'
        '      <nav class="foot__cols" aria-label="Legal and policies">\n'
        + "\n".join(cols) + "\n"
        '      </nav>\n'
        f'      <p class="foot__disclaimer">{DISCLAIMER}</p>\n'
        '      <div class="foot__base">\n'
        '        <img class="foot__logo" src="/assets/tec-logo.svg" alt="The Epistemic Century" width="1566" height="484">\n'
        '        <p class="foot__copy">&copy; 2026 The Epistemic Century LLC.<br>All rights reserved.</p>\n'
        '      </div>\n'
        '    </div>\n'
        '  </footer>\n'
        '  <!-- footer:end -->'
    )


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\[(.+?)\]\((https://[^)\s]+)\)", r'<a href="\2">\1</a>', text)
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
  {canonical}
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon.png" type="image/png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="alternate" type="application/rss+xml" title="The Epistemic Century" href="/feed.xml">
  <link rel="stylesheet" href="/styles.css">
</head>
<body class="doc-page">
  <a class="skip-link" href="#main">Skip to content</a>
  {header}
  <main class="doc" id="main">
    <header class="doc__head">
      <div class="wrap">
        <p class="kicker">The Epistemic Century</p>
        <h1>{title}</h1>
        {dates}
      </div>
    </header>
    <div class="wrap doc__layout">
      <div class="doc__body{wide}">
        {body}
      </div>
    </div>
  </main>
  {footer}
</body>
</html>
"""


DATES = f'<dl class="doc__dates"><div><dt>Effective</dt><dd>{EFFECTIVE}</dd></div><div><dt>Last updated</dt><dd>{UPDATED}</dd></div></dl>'
NOT_FOUND = (
    '<p>The page you are looking for does not exist or has moved.</p>\n'
    '        <p><a href="/">Return to the home page</a> or <a href="/essay/the-epistemic-century.pdf">read Volume I (PDF)</a>.</p>'
)

ESSAY_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#1c1c1c">
  <title>{title} · The Epistemic Century</title>
  <meta name="description" content="{dek}">
  <meta name="author" content="{author}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{dek}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{site}/assets/og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="article:published_time" content="{published}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:site" content="@EpistemicXXI">
  <meta name="twitter:image" content="{site}/assets/og.png">
  <link rel="canonical" href="{url}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="icon" href="/favicon.png" type="image/png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="alternate" type="application/rss+xml" title="The Epistemic Century" href="/feed.xml">
  <link rel="preload" href="/fonts/crimson-pro-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="/styles.css">
  <script type="application/ld+json">{ld}</script>
</head>
<body class="doc-page">
  <a class="skip-link" href="#main">Skip to content</a>
  {header}
  <main class="doc" id="main">
    <header class="doc__head">
      <div class="wrap">
        <p class="kicker">Volume {volume} &middot; {date}</p>
        <h1>{title}</h1>
        <p class="doc__dek">{dek}</p>
        <dl class="doc__dates"><div><dt>By</dt><dd>{author}</dd></div><div><dt>Length</dt><dd>{pages} pages</dd></div><div><dt>PDF</dt><dd><a href="{pdf}" download>Download</a></dd></div></dl>
      </div>
    </header>
    <div class="wrap essay-layout">
      <nav class="essay-toc" aria-label="Contents">
        <p class="essay-toc__title">Contents</p>
        <ol>{toc}</ol>
      </nav>
      <article class="prose">
        {body}
        <p class="prose__end"><a href="/#disclosures">Publication disclosures</a> &middot; <a href="{pdf}" download>Download the PDF</a></p>
      </article>
    </div>
  </main>
  {footer}
</body>
</html>
"""


def essay(entry):
    src = (ROOT / entry["src"]).read_text()
    body = re.search(r'<article class="essay">(.*?)</article>', src, re.S).group(1)
    body = re.sub(r'\s*<header class="essay-head">.*?</header>', "", body, flags=re.S).strip()
    toc = "".join(
        f'<li><a href="#{id_}">{re.sub(r"<.*?>", "", short or full)}</a></li>'
        for id_, short, full in re.findall(r'<h2 id="([^"]+)"(?: data-short="([^"]+)")?>(.*?)</h2>', body)
    ) + '<li><a href="#notes">Notes</a></li>'
    url = f"{SITE}/writing/{entry['slug']}/"
    published = datetime.fromisoformat(entry["published"])
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": entry["title"],
        "description": entry["dek"],
        "author": AUTHOR,
        "publisher": PUBLISHER,
        "datePublished": entry["published"],
        "image": f"{SITE}/assets/og.png",
        "url": url,
        "mainEntityOfPage": url,
        "encoding": {"@type": "MediaObject", "contentUrl": SITE + entry["pdf"], "encodingFormat": "application/pdf"},
    }
    return ESSAY_PAGE.format(
        title=html.escape(entry["title"]), dek=html.escape(entry["dek"]), author=html.escape(entry["author"]),
        volume=entry["volume"], date=published.strftime("%B %Y"), published=entry["published"], pages=entry["pages"],
        pdf=entry["pdf"], url=url, site=SITE, toc=toc, body=body, ld=json.dumps(ld, ensure_ascii=False),
        header=header("writing"), footer=footer("writing"),
    )


def feed():
    items = []
    for e in WRITING:
        url = f"{SITE}/writing/{e['slug']}/"
        date = format_datetime(datetime.fromisoformat(e["published"]).replace(tzinfo=timezone.utc))
        items.append(
            f"    <item>\n      <title>{html.escape(e['title'])}</title>\n      <link>{url}</link>\n      <guid>{url}</guid>\n"
            f"      <pubDate>{date}</pubDate>\n      <author>{EMAIL} ({html.escape(e['author'])})</author>\n"
            f"      <description>{html.escape(e['dek'])}</description>\n"
            f'      <enclosure url="{SITE}{e["pdf"]}" length="{(ROOT / e["pdf"].lstrip("/")).stat().st_size}" type="application/pdf"/>\n    </item>\n'
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n  <channel>\n'
        "    <title>The Epistemic Century</title>\n"
        f"    <link>{SITE}/</link>\n"
        f'    <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>\n'
        "    <description>Writing from The Epistemic Century, a private investment and research firm.</description>\n"
        "    <language>en</language>\n"
        f"{''.join(items)}  </channel>\n</rss>\n"
    )


def research():
    themes = "\n".join(
        f'          <section class="agenda__theme"><h2>{html.escape(name)}</h2><ul>{"".join(f"<li>{html.escape(t)}</li>" for t in topics)}</ul></section>'
        for name, topics in AGENDA
    )
    body = (
        '<p class="agenda__intro">Questions we intend to work on in future volumes. Topics are listed by theme, not in order of publication.</p>\n'
        f'        <div class="agenda__grid">\n{themes}\n        </div>'
    )
    return PAGE.format(title="Research Agenda", body=body, dates="", canonical=f'<link rel="canonical" href="{SITE}/research/">', header=header("research"), footer=footer("research"), wide=" doc__body--wide")


def main():
    routes = []
    for md in sorted(POLICIES.glob("*.md")):
        route = md.stem
        title, body = render(md.read_text())
        out = ROOT / route / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(PAGE.format(title=html.escape(title), body=body, dates=DATES, canonical=f'<link rel="canonical" href="{SITE}/{route}/">', header=header(route), footer=footer(route), wide=""))
        print(out.relative_to(ROOT))
        routes.append(route)
    (ROOT / "404.html").write_text(PAGE.format(title="Page not found", body=NOT_FOUND, dates="", canonical='<meta name="robots" content="noindex">', header=header("404"), footer=footer("404"), wide=""))
    out = ROOT / "research" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(research())
    print(out.relative_to(ROOT))
    routes.append("research")
    for entry in WRITING:
        out = ROOT / "writing" / entry["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(essay(entry))
        print(out.relative_to(ROOT))
        routes.append(f"writing/{entry['slug']}")
    (ROOT / "feed.xml").write_text(feed())
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    urls = "".join(f"  <url><loc>{SITE}/{r + '/' if r else ''}</loc></url>\n" for r in [""] + routes)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    print("404.html feed.xml robots.txt sitemap.xml")
    index = ROOT / "index.html"
    text = index.read_text()
    text = re.sub(r"<!-- header:start -->.*?<!-- header:end -->", lambda _: header(), text, flags=re.S)
    text = re.sub(r"<!-- footer:start -->.*?<!-- footer:end -->", lambda _: footer(), text, flags=re.S)
    index.write_text(text)


if __name__ == "__main__":
    main()
