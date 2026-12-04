"""Build the Founders Edition hardcover (Lulu, 6 x 9 in casewrap) from ../src/essay.html.

Run from the repo root:
  uv run --with weasyprint --with fonttools --with brotli --with numpy --with pillow --with img2pdf python essay/book/build.py

Front matter text (preface, dedication) is set in the constants below.

Writes essay/book/out/interior.pdf and essay/book/out/cover.pdf.
"""
import base64
import re
import subprocess
import sys
from pathlib import Path

import img2pdf
import numpy as np
from PIL import Image, ImageFilter
from weasyprint import HTML

BOOK = Path(__file__).resolve().parent
ROOT = BOOK.parents[1]
OUT = BOOK / "out"
sys.path.insert(0, str(BOOK.parent / "src"))
from build import instance_fonts  # noqa: E402

TITLE = "The Epistemic Century"
AUTHOR = "Arya Somu"
DEK = "How AI could change the institutions that generate, test, fund, and act on claims."
EDITION = "Founder’s Edition"
COPIES = 3
PRINTED = "December 2026"
URL = "theepistemiccentury.com/writing/the-epistemic-century"
PREFACE_PLACE = "December 2026"
PREFACE = """\
<p>Every endeavor begins with a conviction. Mine is that the pursuit of understanding is among the most consequential undertakings of our time.</p>
<p>We live at an extraordinary juncture in human history. The instruments through which we acquire knowledge, exercise judgment, and shape the future are undergoing a fundamental transformation. Developments that once unfolded over generations increasingly unfold within years, and sometimes months. Yet our capacity to understand these changes has not necessarily advanced in proportion to their magnitude.</p>
<p><em>The Epistemic Century</em> was conceived in response to this condition.</p>
<p>It is founded on the belief that the defining advantage of the century ahead will not simply belong to those who possess the greatest resources, the most powerful technologies, or the deepest institutions, but to those who most accurately understand the world as it is becoming.</p>
<p>This publication is an attempt to cultivate that understanding. It is an independent intellectual undertaking concerned with the intersection of technology, economics, science, institutions, and the future of human civilization. Its purpose is neither to defend a predetermined worldview nor to offer certainty where none exists. Rather, it is to examine consequential questions with intellectual independence, methodological rigor, and a willingness to revise even the most deeply held convictions.</p>
<p>I do not expect every argument advanced in these pages to withstand the passage of time. Indeed, I hope that future volumes will reveal where earlier ones fell short. The value of this undertaking will not be measured by the preservation of its conclusions, but by the quality of its inquiry and its capacity for intellectual evolution.</p>
<p>These volumes are intended to constitute a continuing record of that process. Each will capture a particular moment in my understanding of the world, informed by the evidence available, the questions that seemed most pressing, and the possibilities that appeared most consequential at the time of writing.</p>
<p>The decision to preserve these works in physical form is deliberate. In an age characterized by the abundance and impermanence of information, there remains something meaningful about committing one&rsquo;s ideas to an object that cannot be silently revised. A printed volume is a permanent record of what its author believed, questioned, and considered worthy of attention at a particular point in history. It imposes a certain accountability upon the act of writing.</p>
<p>This inaugural edition is limited to three copies. They are reserved for the people whose friendship, encouragement, and belief have helped make this undertaking possible. Long before its ambitions could be articulated with any precision, these individuals afforded me the confidence and freedom to pursue them.</p>
<p>It is impossible to know, at the beginning of such an endeavor, what it will ultimately become. These pages may one day represent the modest origins of something considerably larger, or they may remain simply the earliest record of a lifelong intellectual pursuit. Either outcome would give them meaning.</p>
<p>What matters is that the pursuit has begun.</p>
<p>May the volumes that follow be more rigorous than those that precede them, may their conclusions be held with proportionate conviction, and may the search for understanding remain greater than the desire to be proven right.</p>
"""
DEDICATION = """\
<p>To the people who believed in me<br>long before I had anything to show for it.</p>
<p>Whatever comes of this endeavor,<br>you are part of its beginning.</p>
"""

# Lulu hardcover casewrap: 0.75 in wrap, 0.125 in overhang on the three open edges, spine from Lulu's page-count table.
TRIM_W, TRIM_H = 6.0, 9.0
WRAP, OVERHANG = 0.75, 0.125
SPINE_TABLE = [(84, 0.25), (140, 0.5), (168, 0.625), (194, 0.6875), (222, 0.75), (250, 0.8125)]
DPI = 400
NAVY = (27, 33, 46)
SAGE = (176, 196, 186)


def svg_data_uri(path, swaps):
    svg = path.read_text()
    for old, new in swaps.items():
        svg = svg.replace(old, new)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def essay_parts():
    src = (BOOK.parent / "src" / "essay.html").read_text()
    contents = re.search(r'<section class="contents">.*?<ol>(.*?)</ol>', src, re.S).group(1)
    body = re.search(r"</header>(.*?)</article>", src, re.S).group(1)
    romans = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX".split()
    contents = re.sub(r'<span class="toc-num">(\d+)</span>', lambda m: f'<span class="toc-num">{romans[int(m.group(1)) - 1]}</span>', contents)
    return contents, body


def interior_html(extra_blank):
    contents, body = essay_parts()
    logo = svg_data_uri(ROOT / "assets" / "tec-logo-ink.svg", {"#1C1C1C": "#000000"})
    emblem = svg_data_uri(ROOT / "assets" / "tec-mark.svg", {'fill="#1C1C1C"': 'fill="#FFFFFF"', "#F4F3EE": "#000000"})
    mark = svg_data_uri(ROOT / "assets" / "tec-mark.svg", {'fill="#1C1C1C"': 'fill="#FFFFFF"', "#F4F3EE": "#000000"})
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>{TITLE}</title>
<meta name="author" content="{AUTHOR}"><link rel="stylesheet" href="book.css"></head><body>

<section class="front half-title">
  <p class="caps">{TITLE}</p>
  <p class="vol caps">Volume I</p>
</section>

<section class="frontispiece"><img src="{emblem}" alt="TEC"></section>

<section class="front title-page">
  <p class="kicker caps">Volume I</p>
  <h1><span class="the">The</span>Epistemic<br>Century</h1>
  <p class="dek">{DEK}</p>
  <p class="author caps">{AUTHOR}</p>
  <div class="imprint">
    <img src="{logo}" alt="The Epistemic Century">
    <p class="date">{EDITION} &middot; {PRINTED}</p>
  </div>
</section>

<section class="front copyright"><div class="block">
  <p><em>{TITLE}</em>, Volume I<br>{EDITION}</p>
  <p>Copyright &copy; 2026 {AUTHOR}. All rights reserved. No part of this book may be reproduced in any form without written permission from the author.</p>
  <p>First published October 11, 2026, at {URL}.</p>
  <p>{EDITION}, {PRINTED}. Printed in an edition of three numbered copies for private circulation. Not for sale.</p>
  <p>Published by The Epistemic Century LLC.</p>
</div></section>

<section class="front preface">
  <p class="label caps">Founder&rsquo;s Preface</p>
  <div class="preface-body">{PREFACE}</div>
  <p class="preface-sign"><span class="caps">{AUTHOR}</span><br>Founder, {TITLE}<br><em>{PREFACE_PLACE}</em></p>
</section>

<section class="front dedication"><div class="dedication-body">{DEDICATION}</div></section>

<section class="front contents">
  <p class="label caps">Contents</p>
  <ol>{contents}</ol>
</section>

<article class="essay">
  <header class="essay-head">
    <p class="label caps">Volume I</p>
    <h1 class="essay-title">{TITLE}</h1>
    <p class="essay-byline">{AUTHOR}</p>
    <div class="rule"></div>
  </header>
{body}
</article>

<section class="colophon">
  <img src="{mark}" alt="TEC">
  <p class="motto">The Future Belongs to Those Who Understand It</p>
  <p class="small">This {EDITION} of <em>{TITLE}</em>, Volume I, was printed and bound in {PRINTED} in an edition of three numbered copies. The text is set in Crimson Pro.</p>
  <p class="small">The Epistemic Century is a private investment and research firm founded by {AUTHOR} in November 2026.</p>
  <p class="copy-no">Copy<span class="line"></span>of {COPIES}</p>
  <p class="sign"><span class="rule"></span><span class="caps">{AUTHOR}</span></p>
</section>
{'<section class="trailing-blank"></section>' if extra_blank else ''}
</body></html>"""


def build_interior():
    out = OUT / "interior.pdf"
    doc = HTML(string=interior_html(False), base_url=str(BOOK) + "/").render()
    if len(doc.pages) % 2:
        doc = HTML(string=interior_html(True), base_url=str(BOOK) + "/").render()
    doc.write_pdf(out)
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
    rgb = np.clip(np.array(NAVY, np.float32)[None, None, :] * lum[..., None], 0, 255).astype(np.uint8)
    return np.asarray(Image.fromarray(rgb).filter(ImageFilter.GaussianBlur(0.7)))


def cover_html(width, height, spine):
    panel = TRIM_W + OVERHANG
    front_x = WRAP + panel + spine
    hinge_center = front_x + 0.25 + (panel - 0.25) / 2
    back_center = WRAP + (panel - 0.25) / 2
    mark = svg_data_uri(ROOT / "assets" / "tec-mark.svg", {'fill="#1C1C1C"': 'fill="none"', "#F4F3EE": "#000000"})
    return f"""<!DOCTYPE html><html><head><meta charset="UTF-8"><style>
@font-face {{ font-family: "Crimson Pro"; src: url("../src/build/fonts/CrimsonPro-400.ttf"); font-weight: 400; }}
@font-face {{ font-family: "Crimson Pro"; src: url("../src/build/fonts/CrimsonPro-Italic-400.ttf"); font-weight: 400; font-style: italic; }}
@page {{ size: {width}in {height}in; margin: 0; }}
body {{ margin: 0; font-family: "Crimson Pro"; color: #000; }}
.c {{ position: absolute; width: 5in; text-align: center; }}
.title {{ top: {WRAP + 2.35}in; left: {hinge_center - 2.5}in; font-size: 25pt; line-height: 1.22; letter-spacing: 0.13em; text-transform: uppercase; }}
.title .the {{ display: block; text-transform: none; letter-spacing: 0; font-style: italic; font-size: 15.5pt; margin-bottom: 0.03in; }}
.author {{ top: {WRAP + OVERHANG + TRIM_H - 1.25}in; left: {hinge_center - 2.5}in; font-style: italic; font-size: 12pt; }}
.mark {{ top: {WRAP + OVERHANG + TRIM_H - 1.55}in; left: {back_center - 0.3}in; width: 0.6in; }}
.mark img {{ width: 0.6in; display: block; }}
.motto {{ top: {WRAP + 2.35}in; left: {back_center - 2.5}in; font-style: italic; font-size: 12pt; }}
</style></head><body>
<div class="c title"><span class="the">The</span>Epistemic<br>Century</div>
<div class="c author">{AUTHOR}</div>
<div class="c motto">The Future Belongs to Those Who Understand It</div>
<div class="c mark"><img src="{mark}" alt=""></div>
</body></html>"""


def build_cover(spine):
    """Lulu casewrap cover spread, flattened to a single 400 PPI image."""
    width = 2 * (WRAP + TRIM_W + OVERHANG) + spine
    height = 2 * WRAP + TRIM_H + 2 * OVERHANG
    w, h = round(width * DPI), round(height * DPI)
    ink_pdf = OUT / "cover-ink.pdf"
    HTML(string=cover_html(width, height, spine), base_url=str(BOOK) + "/").write_pdf(ink_pdf)
    subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-singlefile", "-png", ink_pdf, OUT / "cover-ink"], check=True)
    ink = Image.open(OUT / "cover-ink.png").convert("L").resize((w, h))
    alpha = (255 - np.asarray(ink, np.float32)) / 255
    cloth = linen(w, h).astype(np.float32)
    # printed ink picks up a little of the cloth's tone, like a screen-printed title on bookcloth
    grain = (cloth.mean(axis=2, keepdims=True) / np.mean(NAVY)) ** 0.5
    sage = np.array(SAGE, np.float32)[None, None, :] * (0.92 + 0.08 * grain)
    rgb = cloth * (1 - alpha[..., None]) + sage * alpha[..., None]
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    jpg = OUT / "cover.jpg"
    img.save(jpg, quality=95, dpi=(DPI, DPI), subsampling=0)
    out = OUT / "cover.pdf"
    layout = img2pdf.get_fixed_dpi_layout_fun((DPI, DPI))
    out.write_bytes(img2pdf.convert(str(jpg), layout_fun=layout))
    ink_pdf.unlink()
    (OUT / "cover-ink.png").unlink()
    return out, (width, height)


def spine_width(pages):
    if pages < 24:
        raise SystemExit(f"Lulu hardcovers need at least 24 pages; interior has {pages}.")
    return next(w for limit, w in SPINE_TABLE if pages <= limit)


def main():
    instance_fonts()
    OUT.mkdir(exist_ok=True)
    interior, pages = build_interior()
    print(interior, pages, "pages")
    if "--interior-only" not in sys.argv:
        cover, size = build_cover(spine_width(pages))
        print(cover, f'{size[0]:.4f} x {size[1]:.4f} in, spine {spine_width(pages)} in')


if __name__ == "__main__":
    main()
