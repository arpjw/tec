"""Write assets/century.svg: one column per year of the century, lit along a rising curve.

Run from the repo root: python3 tools/century_grid.py
"""
import math
from pathlib import Path

COLS, ROWS, CELL, SIZE = 100, 18, 12, 8
LEVELS = 12
OUT = Path(__file__).resolve().parents[1] / "assets" / "century.svg"


def brightness(c, r):
    t = c / (COLS - 1)
    rise = 1 / (1 + math.exp(-(t - 0.32) * 9))
    centre = (ROWS - 3.5) - rise * (ROWS - 7)
    width = 1.6 + 3.2 * rise
    band = math.exp(-((r - centre) / width) ** 2)
    return 0.07 + 0.93 * band * (0.35 + 0.65 * rise)


def main():
    paths = {}
    for c in range(COLS):
        for r in range(ROWS):
            level = min(LEVELS, max(1, round(brightness(c, r) * LEVELS)))
            x, y = c * CELL, r * CELL
            paths.setdefault(level, []).append(f"M{x} {y}h{SIZE}v{SIZE}h-{SIZE}z")
    w, h = COLS * CELL - (CELL - SIZE), ROWS * CELL - (CELL - SIZE)
    body = "\n".join(
        f'  <path fill-opacity="{level / LEVELS:.3f}" d="{"".join(d)}"/>' for level, d in sorted(paths.items())
    )
    OUT.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="#F4F3EE" aria-hidden="true">\n{body}\n</svg>\n'
    )
    print(OUT.relative_to(OUT.parents[1]), OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
