"""Build ../the-epistemic-century.pdf from essay.html + print.css.

Run from the repo root:
  uv run --with weasyprint --with fonttools --with brotli python essay/src/build.py
"""
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from weasyprint import HTML

SRC = Path(__file__).resolve().parent
FONTS = SRC.parents[1] / "fonts"
OUT_FONTS = SRC / "build" / "fonts"

STATIC = [
    ("crimson-pro-latin.woff2", "CrimsonPro", [400, 600]),
    ("crimson-pro-latin-italic.woff2", "CrimsonPro-Italic", [400, 600]),
    ("inter-variable.woff2", "Inter", [400, 600, 800]),
]


def instance_fonts():
    # WeasyPrint renders variable fonts at their default axis values, so pin static weights.
    OUT_FONTS.mkdir(parents=True, exist_ok=True)
    for src, name, weights in STATIC:
        for weight in weights:
            out = OUT_FONTS / f"{name}-{weight}.ttf"
            if out.exists():
                continue
            font = TTFont(FONTS / src)
            axes = {a.axisTag for a in font["fvar"].axes}
            loc = {"wght": weight, **({"opsz": 14} if "opsz" in axes else {})}
            static = instantiateVariableFont(font, loc)
            static.flavor = None
            static.save(out)


def main():
    instance_fonts()
    out = SRC.parent / "the-epistemic-century.pdf"
    HTML(SRC / "essay.html").write_pdf(out, pdf_variant="pdf/ua-1")
    print(out)


if __name__ == "__main__":
    main()
