"""Build a TEC hardcover volume (Lulu 6 x 9 in casewrap) from its essay HTML.

Run from the repo root:
  uv run --with weasyprint --with fonttools --with brotli --with numpy --with pillow --with img2pdf python essay/book/build.py [volume_i]

Series design: series.py (geometry, colors, cover layout) and book.css (typography).
Volume content and edition details: volume_<n>.py. Writes essay/book/out/<volume>/interior.pdf and cover.pdf.
"""
import base64
import html as htmllib
import importlib
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import img2pdf
import numpy as np
from PIL import Image, ImageCms, ImageFilter
from weasyprint import HTML

BOOK = Path(__file__).resolve().parent
ROOT = BOOK.parents[1]
sys.path.insert(0, str(BOOK.parent / "src"))
sys.path.append(str(BOOK))
from build import instance_fonts  # noqa: E402
import series as S  # noqa: E402


def svg_data_uri(path, swaps):
    svg = path.read_text()
    for old, new in swaps.items():
        svg = svg.replace(old, new)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def ink_mark():
    return svg_data_uri(ROOT / "assets" / "tec-mark.svg", {'fill="#1C1C1C"': 'fill="none"', "#F4F3EE": "#000000"})


def essay_parts(v):
    src = v.SOURCE.read_text()
    contents = re.search(r'<section class="contents">.*?<ol>(.*?)</ol>', src, re.S).group(1)
    body = re.search(r"</header>(.*?)</article>", src, re.S).group(1)
    contents = re.sub(r'<span class="toc-num">(\d+)</span>', lambda m: f'<span class="toc-num">{S.ROMANS[int(m.group(1)) - 1]}</span>', contents)
    contents = re.sub(r"(?<=>)([^<]*?)(\w+-\w+)", r'\1<span class="keep">\2</span>', contents)  # never break a compound in the contents
    return contents, body


def preface_html(v):
    """Split off the closing paragraph so it travels with the signature."""
    paras = v.PREFACE.strip().split("\n")
    return "\n".join(paras[:-1]), paras[-1]


def interior_html(v, extra_blank):
    contents, body = essay_parts(v)
    ed = v.EDITION
    vol = f"Volume {S.ROMANS[v.NUMBER - 1]}"
    logo = svg_data_uri(ROOT / "assets" / "tec-logo-ink.svg", {"#1C1C1C": "#000000"})
    mark = ink_mark()
    the, *caps = v.TITLE_LINES
    preface = dedication = ""
    if v.PREFACE:
        preface_body, preface_last = preface_html(v)
        preface = f"""<section class="front preface">
  <p class="label caps">{v.PREFACE_TITLE}</p>
  <div class="preface-body">{preface_body}
  <div class="preface-close">{preface_last}
  <p class="preface-sign">{v.PREFACE_SIGN}</p></div></div>
</section>
"""
    if v.DEDICATION:
        dedication = f'<section class="front dedication"><div class="dedication-body">{v.DEDICATION}</div></section>\n'
    edition_line = f"{ed['name']} &middot; {v.PRINTED}" if ed else v.PRINTED
    copyright_edition = f"<p>{ed['name']}, {v.PRINTED}. {ed['notice']}</p>" if ed else f"<p>First printing, {v.PRINTED}.</p>"
    limitation = f"""
  <p class="small">This {ed['name']} of <em>{v.TITLE}</em>, {vol}, was printed and bound in {v.PRINTED} in an edition of {ed['copies_word']} numbered copies. The text is set in Crimson Pro.</p>""" if ed else f"""
  <p class="small"><em>{v.TITLE}</em>, {vol}, was printed and bound in {v.PRINTED}. The text is set in Crimson Pro.</p>"""
    numbering = f"""
  <p class="copy-no">Copy<span class="line"></span>of {ed['copies']}</p>
  <div class="sign"><span class="rule"></span><span class="caps">{v.AUTHOR}</span></div>
  <p class="foot caps">{ed['footer']}</p>""" if ed else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>{v.TITLE}</title>
<meta name="author" content="{v.AUTHOR}"><style>{S.geometry_css()}</style><link rel="stylesheet" href="book.css"></head><body>

<section class="front half-title">
  <p class="book-title caps">{v.TITLE}</p>
  <p class="vol caps">{vol}</p>
</section>

<section class="frontispiece"><img src="{mark}" alt="TEC"></section>

<section class="front title-page">
  <p class="kicker caps">{vol}</p>
  <h1><span class="the">{the}</span>{"<br>".join(caps)}</h1>
  <p class="dek">{v.DEK}</p>
  <p class="author caps">{v.AUTHOR}</p>
  <div class="imprint">
    <img src="{logo}" alt="{v.TITLE}">
    <p class="date">{edition_line}</p>
  </div>
</section>

<section class="front copyright"><div class="block">
  <p><em>{v.TITLE}</em>, {vol}{"<br>" + ed["name"] if ed else ""}</p>
  <p>Copyright &copy; {v.COPYRIGHT_YEAR} {v.AUTHOR}. All rights reserved. No part of this book may be reproduced in any form without written permission from the author.</p>
  <p>First published {v.FIRST_PUBLISHED}.</p>
  {copyright_edition}
  <p>Published by {v.PUBLISHER}.</p>
</div></section>

{preface}{dedication}

<section class="front contents">
  <p class="label caps">Contents</p>
  <ol>{contents}</ol>
</section>

<article class="essay">
  <header class="essay-head">
    <p class="label caps">{vol}</p>
    <h1 class="essay-title">{v.TITLE}</h1>
    <p class="essay-byline">{v.AUTHOR}</p>
    <div class="rule"></div>
  </header>
{body}
</article>

<section class="colophon">
  <img src="{mark}" alt="TEC">
  <p class="motto">{v.MOTTO}</p>{limitation}
  <p class="small">{v.IMPRINT}</p>{numbering}
</section>
{'<section class="trailing-blank"></section>' if extra_blank else ''}
</body></html>"""


# Ways to resolve a word hyphenated across a page turn: tighten the paragraph's word spacing by an
# imperceptible amount so its lines break differently, or keep the word whole. The option leaving the
# loosest page-final line tightest wins.
TURN_FIXES = ["-0.01em", "-0.02em", "-0.03em", "keep"]


def apply_turn_fixes(html, fixes):
    """fixes maps (word before, broken word) to a TURN_FIXES entry. Edits body text and <p> tags only."""
    head, sep, body = html.partition("<body>")
    for (before, word), fix in fixes.items():
        pat = re.compile(re.escape(before) + r"(\s+)" + re.escape(word) + r"(?![\w-])")
        m = pat.search(body)
        if not m:
            continue
        if fix == "keep":
            body = body[: m.start()] + pat.sub(lambda g: f'{before}{g.group(1)}<span class="keep">{word}</span>', body[m.start():], 1)
        else:
            p = body.rfind("<p", 0, m.start())
            body = body[:p] + f'<p style="word-spacing: {fix}"' + body[p + 2:]
    return head + sep + body


def page_lines(pdf):
    """Lines of words (x0, x1, text) inside the text block, per page, from pdftotext word boxes."""
    xml = subprocess.run(["pdftotext", "-bbox", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    top = (S.BLEED + S.MARGIN["top"]) * 72 - 1
    bottom = (S.BLEED + S.TRIM_H - S.MARGIN["bottom"]) * 72 + 1
    pages = []
    for page in re.findall(r"<page .*?</page>", xml, re.S):
        lines = {}
        for x0, y0, x1, y1, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', page):
            if float(y0) > top and float(y1) < bottom:
                lines.setdefault(round(float(y0)), []).append((float(x0), float(x1), htmllib.unescape(w)))
        pages.append([sorted(lines[y]) for y in sorted(lines)])
    return pages


def page_turns(pages, html):
    """(word before, word) for every word hyphenated across a page turn."""
    text = htmllib.unescape(re.sub(r"<[^>]+>", "", html))
    found = set()
    for here, there in zip(pages, pages[1:]):
        if here and there and len(here[-1]) > 1 and here[-1][-1][2].endswith("-"):
            head = here[-1][-1][2][:-1]
            tail = re.match(r"[\w’'-]*", there[0][0][2]).group(0)
            word = f"{head}-{tail}" if f"{head}-{tail}" in text else head + tail
            found.add((re.sub(r"^\W+", "", here[-1][-2][2]), word))
    return found


def loosest_page_end(pages):
    """Worst ratio of a justified page-final line's mean word gap to its page's median gap."""
    worst = 1.0
    for lines in pages:
        gaps = sorted(sum(b[0] - a[1] for a, b in zip(l, l[1:])) / (len(l) - 1) for l in lines if len(l) > 4)
        if len(gaps) < 5 or len(lines[-1]) < 5:
            continue
        last = lines[-1]
        worst = max(worst, sum(b[0] - a[1] for a, b in zip(last, last[1:])) / (len(last) - 1) / gaps[len(gaps) // 2])
    return worst


def build_interior(v, out_dir):
    out = out_dir / "interior.pdf"
    with tempfile.TemporaryDirectory() as tmp:
        probe = Path(tmp) / "probe.pdf"

        def render(fixes):
            html = apply_turn_fixes(interior_html(v, False), fixes)
            doc = HTML(string=html, base_url=str(BOOK) + "/").render()
            if len(doc.pages) % 2:
                html = apply_turn_fixes(interior_html(v, True), fixes)
                doc = HTML(string=html, base_url=str(BOOK) + "/").render()
            doc.write_pdf(probe)
            pages = page_lines(probe)
            return doc, page_turns(pages, html), loosest_page_end(pages)

        fixes = {}
        doc, turns, _ = render(fixes)
        while turns:
            key = sorted(turns)[0]
            if key in fixes:
                raise SystemExit(f"Cannot resolve the page-turn hyphenation of {key[1]!r}")
            tried = []
            for fix in TURN_FIXES:
                trial = {**fixes, key: fix}
                d, t, loose = render(trial)
                tried.append((len(t), loose, TURN_FIXES.index(fix), fix))
            fixes[key] = min(tried)[3]
            doc, turns, _ = render(fixes)
    doc.write_pdf(out)
    for (before, word), fix in sorted(fixes.items()):
        print(f"page turn: {before} {word} -> {fix}")
    return out, len(doc.pages)


def linen(w, h, seed=7):
    """Woven-cloth texture as an RGB uint8 array, w x h px."""
    rng = np.random.default_rng(seed)
    period = 7.0

    def threads(n):
        # per-thread thickness and tone, plus slow drift so the weave isn't mechanical
        idx = np.arange(n)
        tone = rng.normal(0, 1, n // int(period) + 2)[(idx / period).astype(int)]
        slub = np.convolve(rng.normal(0, 1, n), np.ones(400) / 20, "same")
        phase = (idx / period) % 1.0
        profile = np.sin(np.pi * phase) ** 0.8
        return profile, tone, slub

    px, tx, sx = threads(w)
    py, ty, sy = threads(h)
    over = ((np.arange(h)[:, None] // period).astype(int) + (np.arange(w)[None, :] // period).astype(int)) % 2 == 0
    warp = px[None, :] * (1 + 0.25 * tx[None, :])
    weft = py[:, None] * (1 + 0.25 * ty[:, None])
    weave = np.where(over, warp, weft).astype(np.float32)
    lum = 1 + 0.16 * (weave - 0.6) + 0.012 * sx[None, :] + 0.012 * sy[:, None]
    lum += rng.normal(0, 0.025, (h, w)).astype(np.float32)
    rgb = np.clip(np.array(S.NAVY, np.float32)[None, None, :] * lum[..., None], 0, 255).astype(np.uint8)
    return np.asarray(Image.fromarray(rgb).filter(ImageFilter.GaussianBlur(0.7)))


def cover_html(v, width, height, spine):
    panel = S.TRIM_W + S.OVERHANG
    trim_top = S.WRAP + S.OVERHANG
    trim_bottom = trim_top + S.TRIM_H
    front_center = S.WRAP + panel + spine + S.HINGE + (panel - S.HINGE) / 2
    back_center = S.WRAP + (panel - S.HINGE) / 2
    c = S.COVER
    the, *caps = v.TITLE_LINES
    author_top = trim_bottom - c["author_bottom"]
    mark_w = 0.6
    mark_top = author_top + 0.115 - mark_w * 484 / 519 / 2  # mark centered on the author line
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><style>
@font-face {{ font-family: "Crimson Pro"; src: url("../src/build/fonts/CrimsonPro-400.ttf"); font-weight: 400; }}
@font-face {{ font-family: "Crimson Pro"; src: url("../src/build/fonts/CrimsonPro-Italic-400.ttf"); font-weight: 400; font-style: italic; }}
@page {{ size: {width}in {height}in; margin: 0; }}
body {{ margin: 0; font-family: "Crimson Pro"; color: #000; }}
.c {{ position: absolute; width: 5in; text-align: center; }}
.vol {{ top: {trim_top + c["volume_top"]}in; left: {front_center - 2.5}in; font-size: 8pt; letter-spacing: 0.34em; text-transform: uppercase; padding-left: 0.34em; }}
.title {{ top: {trim_top + c["title_top"]}in; left: {front_center - 2.5}in; font-size: 25pt; line-height: 1.22; letter-spacing: 0.13em; text-transform: uppercase; }}
.title .the {{ display: block; text-transform: none; letter-spacing: 0; font-style: italic; font-size: 15.5pt; margin-bottom: 0.03in; }}
.author {{ top: {author_top}in; left: {front_center - 2.5}in; font-style: italic; font-size: 12pt; line-height: 0.23in; }}
.mark {{ top: {mark_top}in; left: {back_center - mark_w / 2}in; width: {mark_w}in; }}
.mark img {{ width: {mark_w}in; display: block; }}
.motto {{ top: {trim_top + c["title_top"]}in; left: {back_center - 2.5}in; font-style: italic; font-size: 12pt; }}
</style></head><body>
<div class="c vol">Volume {S.ROMANS[v.NUMBER - 1]}</div>
<div class="c title"><span class="the">{the}</span>{"<br>".join(caps)}</div>
<div class="c author">{v.AUTHOR}</div>
<div class="c motto">{v.MOTTO}</div>
<div class="c mark"><img src="{ink_mark()}" alt=""></div>
</body></html>"""


def build_cover(v, out_dir, spine):
    """Lulu casewrap cover spread, flattened to a single sRGB image at S.DPI."""
    width = 2 * (S.WRAP + S.TRIM_W + S.OVERHANG) + spine
    height = 2 * (S.WRAP + S.OVERHANG) + S.TRIM_H
    w, h = round(width * S.DPI), round(height * S.DPI)
    ink_pdf = out_dir / "cover-ink.pdf"
    HTML(string=cover_html(v, width, height, spine), base_url=str(BOOK) + "/").write_pdf(ink_pdf)
    subprocess.run(["pdftoppm", "-r", str(S.DPI), "-gray", "-singlefile", "-png", ink_pdf, out_dir / "cover-ink"], check=True)
    ink = Image.open(out_dir / "cover-ink.png").convert("L").resize((w, h))
    alpha = (255 - np.asarray(ink, np.float32)) / 255
    cloth = linen(w, h).astype(np.float32)
    # printed ink picks up a little of the cloth's tone, like a screen-printed title on bookcloth
    grain = (cloth.mean(axis=2, keepdims=True) / np.mean(S.NAVY)) ** 0.5
    sage = np.array(S.SAGE, np.float32)[None, None, :] * (0.92 + 0.08 * grain)
    rgb = cloth * (1 - alpha[..., None]) + sage * alpha[..., None]
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=95, dpi=(S.DPI, S.DPI), subsampling=0, icc_profile=srgb)
    out = out_dir / "cover.pdf"
    out.write_bytes(img2pdf.convert(buf.getvalue(), layout_fun=img2pdf.get_fixed_dpi_layout_fun((S.DPI, S.DPI))))
    ink_pdf.unlink()
    (out_dir / "cover-ink.png").unlink()
    return out, (width, height)


def main():
    name = next((a for a in sys.argv[1:] if not a.startswith("-")), "volume_i")
    v = importlib.import_module(name)
    out_dir = BOOK / "out" / name.replace("_", "-")
    out_dir.mkdir(parents=True, exist_ok=True)
    instance_fonts()
    interior, pages = build_interior(v, out_dir)
    print(interior, pages, "pages")
    if "--interior-only" not in sys.argv:
        spine = S.spine_width(pages)
        cover, size = build_cover(v, out_dir, spine)
        note = "" if pages >= S.SPINE_TEXT_MIN_PAGES else " (no spine text: Lulu requires > 80 pages)"
        print(cover, f"{size[0]:.4f} x {size[1]:.4f} in, spine {spine} in{note}")


if __name__ == "__main__":
    main()
