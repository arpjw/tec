"""TEC hardcover series design, shared by every volume (Lulu 6 x 9 in hardcover casewrap).

Typography lives in book.css; this module holds geometry, colors, and cover layout,
and emits the page-geometry CSS that book.css builds on.
"""

TRIM_W, TRIM_H, BLEED = 6.0, 9.0, 0.125
# Interior margins in inches. Lulu: >= 0.5 in safety, >= 0.2 in gutter (books under 60 pp need no gutter addition).
MARGIN = dict(top=0.85, bottom=0.85, outer=0.75, inner=0.95)
FURNITURE = 0.65  # running heads and folios: center line, inches from the trim edge (Lulu safety is 0.5 in)
HEAD_PT, FOLIO_PT = 9, 9  # tallest running-head size and folio size, set in book.css
SINK = 1.35  # drop from the top margin to the first element of every opening page
PLATE = dict(width=1.2, optical_center=0.46)  # frontispiece emblem width (in) and center height (fraction of trim from top)

# Lulu hardcover casewrap: 0.75 in wrap, 0.125 in board overhang on the three open edges.
WRAP, OVERHANG, HINGE = 0.75, 0.125, 0.25
DPI = 400
NAVY = (27, 33, 46)
SAGE = (176, 196, 186)
# Cover positions, in inches below the front/back trim top (or above the trim bottom for author/mark).
COVER = dict(volume_top=1.82, title_top=2.225, author_bottom=1.25)
SPINE_TEXT_MIN_PAGES = 81  # Lulu: no spine text on books of 80 pages or fewer

# Lulu hardcover spine table (Book Creation Guide): (max pages, spine width in inches).
SPINE_TABLE = [(84, 0.25), (140, 0.5), (168, 0.625), (194, 0.688), (222, 0.75), (250, 0.813), (278, 0.875),
               (306, 0.938), (334, 1.0), (360, 1.063), (388, 1.125), (416, 1.188), (444, 1.25), (472, 1.313),
               (500, 1.375), (528, 1.438), (556, 1.5), (582, 1.563), (610, 1.625), (638, 1.688), (666, 1.75),
               (694, 1.813), (722, 1.875), (750, 1.938), (778, 2.0), (799, 2.063), (800, 2.125)]

ROMANS = "I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX".split()


def spine_width(pages):
    if pages < 24:
        raise SystemExit(f"Lulu hardcovers need at least 24 pages; interior has {pages}.")
    return next(w for limit, w in SPINE_TABLE if pages <= limit)


def geometry_css():
    m = MARGIN
    text_h = TRIM_H - m["top"] - m["bottom"]
    plate_side = (m["inner"] + m["outer"]) / 2
    plate_h = PLATE["width"] * 484 / 519  # tec-mark.svg viewBox
    plate_top = PLATE["optical_center"] * TRIM_H - plate_h / 2 - m["top"]
    head_pad = m["top"] - FURNITURE - HEAD_PT / 72 / 2
    folio_pad = m["bottom"] - FURNITURE - FOLIO_PT / 72 / 2
    return f"""
@page {{ size: {TRIM_W}in {TRIM_H}in; bleed: {BLEED}in; margin: {m['top']}in {m['outer']}in {m['bottom']}in {m['inner']}in; }}
@page :left {{ margin-left: {m['outer']}in; margin-right: {m['inner']}in; }}
@page :right {{ margin-left: {m['inner']}in; margin-right: {m['outer']}in; }}
@page :left {{ @top-left {{ padding-bottom: {head_pad:.4f}in; }} @bottom-left {{ padding-top: {folio_pad:.4f}in; }} }}
@page :right {{ @top-right {{ padding-bottom: {head_pad:.4f}in; }} @bottom-right {{ padding-top: {folio_pad:.4f}in; }} }}
@page plate:left {{ margin-left: {plate_side}in; margin-right: {plate_side}in; }}
:root {{ --sink: {SINK}in; --text-h: {text_h}in; --plate-w: {PLATE['width']}in; --plate-top: {plate_top:.3f}in; }}
"""
