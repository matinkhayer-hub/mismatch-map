"""Draw the contour lines behind the page titles. Decoration only: the lines do not show any data.

Run: python scripts/build_background.py
"""
import math
from pathlib import Path

WIDTH, HEIGHT, STEP = 1600, 640, 16
# Invented hills: centre x, centre y, width, height of the hill (negative for a valley).
HILLS = [
    (1290, 210, 230, 1.0), (1010, 420, 190, .62), (1500, 520, 210, .7), (700, 120, 230, .5),
    (330, 430, 260, .55), (60, 90, 220, .5), (1090, 60, 130, -.35), (560, 560, 170, -.3),
]
LEVELS = [-.2 + .085 * n for n in range(16)]
# For each square: which edges a line crosses, by which corners are above the level.
EDGES = {1: "LB", 2: "BR", 3: "LR", 4: "TR", 5: "LTBR", 6: "TB", 7: "LT", 8: "LT", 9: "TB", 10: "LBTR", 11: "TR",
         12: "LR", 13: "BR", 14: "LB"}


def ground(x, y):
    hills = sum(h * math.exp(-((x - cx) ** 2 + 1.5 * (y - cy) ** 2) / (2 * w * w)) for cx, cy, w, h in HILLS)
    return hills + .035 * math.sin(x / 74 + y / 120) + .03 * math.cos(y / 58 - x / 160)


def segments(level):
    for y in range(0, HEIGHT, STEP):
        for x in range(0, WIDTH, STEP):
            a, b, c, d = (ground(*p) - level for p in
                          [(x, y), (x + STEP, y), (x + STEP, y + STEP), (x, y + STEP)])
            case = 8 * (a > 0) + 4 * (b > 0) + 2 * (c > 0) + (d > 0)
            if case not in EDGES:
                continue
            point = {
                "T": lambda: (x + STEP * a / (a - b), y), "R": lambda: (x + STEP, y + STEP * b / (b - c)),
                "B": lambda: (x + STEP * d / (d - c), y + STEP), "L": lambda: (x, y + STEP * a / (a - d)),
            }
            ends = [tuple(round(v, 1) for v in point[e]()) for e in EDGES[case]]
            yield from zip(ends[::2], ends[1::2])


def lines(level):
    """Join the short pieces end to end."""
    left = {}
    for a, b in segments(level):
        if a != b:
            left.setdefault(a, set()).add(b)
            left.setdefault(b, set()).add(a)
    # Start at open ends first, so that open lines come out whole.
    for start in sorted(left, key=lambda p: (len(left[p]), p)):
        while left[start]:
            line = [start]
            while left[line[-1]]:
                here = line[-1]
                there = min(left[here])
                left[here].remove(there)
                left[there].remove(here)
                line.append(there)
            yield line


def path(line):
    """A smooth curve through the middle of each piece."""
    middle = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(line, line[1:])]
    curve = "".join(f"Q{c[0]:.0f} {c[1]:.0f} {m[0]:.0f} {m[1]:.0f}" for c, m in zip(line[1:], middle[1:]))
    return f"M{line[0][0]:.0f} {line[0][1]:.0f}L{middle[0][0]:.0f} {middle[0][1]:.0f}{curve}L{line[-1][0]:.0f} {line[-1][1]:.0f}"


def main():
    parts = []
    for number, level in enumerate(LEVELS):
        d = "".join(path(line) for line in lines(level) if len(line) > 6)
        if d:
            # Every fourth line is thicker, as on a printed map.
            parts.append(f'<path d="{d}" stroke-width="{2 if number % 4 == 0 else 1}"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" fill="none" stroke="#000">'
           f'{"".join(parts)}</svg>\n')
    target = Path(__file__).resolve().parent.parent / "mismatch_map" / "contours.svg"
    target.write_text(svg, encoding="utf-8")
    print(f"Wrote {target.name}: {len(svg) // 1024} KB")


if __name__ == "__main__":
    main()
