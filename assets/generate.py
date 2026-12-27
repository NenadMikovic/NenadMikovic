"""Draws the README images. Text becomes outlines, so it looks the same everywhere.

Usage: pip install fonttools brotli && python generate.py path/to/geist-latin.woff2
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).parent
THEMES = {
    "light": {"ink": "#111111", "muted": "#5f5f5f", "line": "#dcdcdc"},
    "dark": {"ink": "#f2f2f2", "muted": "#a0a0a0", "line": "#343434"},
}
FONTS = {w: instantiateVariableFont(TTFont(sys.argv[1]), {"wght": w}) for w in (400, 600)}


def text(s, x, y, size, color, weight=400, tracking=0.0):
    """Returns an SVG path for one line of text and the x where it ends."""
    font = FONTS[weight]
    glyphs, cmap, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for ch in s:
        glyph = glyphs[cmap[ord(ch)]]
        glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
        x += glyph.width * scale + tracking * size
    return f'<path fill="{color}" d="{pen.getCommands()}"/>', x


def save(name, width, height, title, lines, rules, theme):
    c, body = THEMES[theme], []
    for x1, y1, x2, y2 in rules:
        body.append(f'<path stroke="{c["line"]}" d="M{x1} {y1}L{x2} {y2}"/>')
    for s, x, y, size, color, weight, tracking in lines:
        path, end = text(s, x, y, size, c[color], weight, tracking)
        assert end <= width, f"{name}: '{s}' ends at {end:.0f}, past {width}"
        body.append(path)
    (OUT / f"{name}-{theme}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img"><title>{title}</title>{"".join(body)}</svg>\n'
    )


STATS = [
    ("38 of 38", ["AI-written test strategies passed", "the validator on the first answer"]),
    ("31 tools", ["in an internal admin agent. The 15 that", "write wait for approval by default"]),
    ("1,200 req/s", ["load-tested with 1,000 simulated", "terminals, p95 of about 25 ms"]),
    ("62 ms", ["p95 under load for a strategy edit", "that used to time out at about 50 s"]),
]
ROLE = "Senior Software Engineer, Web and AI"

for theme in THEMES:
    save("header", 880, 248, f"Nenad Mikovic, {ROLE}", [
        ("Nenad Mikovic", 0, 30, 22, "ink", 600, -0.01),
        (ROLE, 164, 30, 22, "muted", 400, -0.01),
        ("I build AI features that hold up in", 0, 124, 50, "ink", 600, -0.04),
        ("production: integrated, evaluated,", 0, 178, 50, "ink", 600, -0.04),
        ("and cost-controlled.", 0, 232, 50, "ink", 600, -0.04),
    ], [], theme)
    save("header-small", 400, 236, f"Nenad Mikovic, {ROLE}", [
        ("Nenad Mikovic", 0, 20, 18, "ink", 600, -0.01),
        (ROLE, 0, 44, 18, "muted", 400, -0.01),
        ("I build AI features that", 0, 104, 35, "ink", 600, -0.04),
        ("hold up in production:", 0, 143, 35, "ink", 600, -0.04),
        ("integrated, evaluated,", 0, 182, 35, "ink", 600, -0.04),
        ("and cost-controlled.", 0, 221, 35, "ink", 600, -0.04),
    ], [], theme)

    lines, rules = [], []
    for i, (value, label) in enumerate(STATS):
        x, y = (i % 2) * 460, (i // 2) * 150
        rules.append((x, y + 1, x + 420, y + 1))
        lines.append((value, x, y + 62, 46, "ink", 600, -0.04))
        lines += [(l, x, y + 94 + 24 * n, 18, "muted", 400, 0) for n, l in enumerate(label)]
    save("stats", 880, 276, "Measured results from Stellaris", lines, rules, theme)

    lines, rules = [], []
    for i, (value, label) in enumerate(STATS):
        y = i * 132
        rules.append((0, y + 1, 400, y + 1))
        lines.append((value, 0, y + 50, 38, "ink", 600, -0.04))
        lines += [(l, 0, y + 80 + 23 * n, 18, "muted", 400, 0) for n, l in enumerate(label)]
    save("stats-small", 400, 512, "Measured results from Stellaris", lines, rules, theme)
