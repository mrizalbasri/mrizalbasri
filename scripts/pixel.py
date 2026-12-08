"""Shared pixel-art helpers: palette, 5x7 bitmap font, and SVG building blocks."""
from html import escape

# Palette shared with the room scene.
BG = "#0f2a2c"        # card background
BG2 = "#12302f"       # inner panels
WALL = "#163a3e"
LINE = "#2f6b69"      # borders
LINE_DARK = "#0b1f21"
ORANGE = "#ffa53d"
ORANGE_LIGHT = "#ffe7b8"
CREAM = "#f3e2c3"
MUTED = "#8fb5b2"
PINK = "#ff5d9e"
CYAN = "#6fe3ff"
GREEN = "#9aff8a"
YELLOW = "#ffd978"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"

_F = {
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 10001 11001 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010", "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    ">": "01000 00100 00010 00001 00010 00100 01000", "<": "00010 00100 01000 10000 01000 00100 00010",
    ".": "00000 00000 00000 00000 00000 01100 01100", ",": "00000 00000 00000 00000 01100 00100 01000",
    ":": "00000 01100 01100 00000 01100 01100 00000", "/": "00001 00001 00010 00100 01000 10000 10000",
    "-": "00000 00000 00000 11111 00000 00000 00000", "+": "00000 00100 00100 11111 00100 00100 00000",
    "!": "00100 00100 00100 00100 00100 00000 00100", "?": "01110 10001 00001 00010 00100 00000 00100",
    "'": "00100 00100 01000 00000 00000 00000 00000", "#": "01010 01010 11111 01010 11111 01010 01010",
    "&": "01100 10010 10100 01000 10101 10010 01101", "_": "00000 00000 00000 00000 00000 00000 11111",
    "(": "00010 00100 01000 01000 01000 00100 00010", ")": "01000 00100 00010 00010 00010 00100 01000",
    "@": "01110 10001 10111 10101 10111 10000 01110", " ": "00000 00000 00000 00000 00000 00000 00000",
}
FONT = {k: [row for row in v.split()] for k, v in _F.items()}


def text_width(s, scale):
    return max(0, len(s) * 6 * scale - scale)


def ptext(s, x, y, scale, color, extra=""):
    """Pixel-font text as one <path>. (x, y) is the top-left corner."""
    d = []
    for i, ch in enumerate(s.upper()):
        rows = FONT.get(ch, FONT["?"])
        gx = x + i * 6 * scale
        for ry, row in enumerate(rows):
            cx = 0
            while cx < 5:
                if row[cx] == "1":
                    run = 1
                    while cx + run < 5 and row[cx + run] == "1":
                        run += 1
                    d.append(f"M{gx + cx * scale} {y + ry * scale}h{run * scale}v{scale}h-{run * scale}z")
                    cx += run
                else:
                    cx += 1
    return f'<path d="{"".join(d)}" fill="{color}" {extra}/>'


def mono(s, x, y, size, color, weight="400", anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')


def frame(x, y, w, h, fill, border, p=4, bw=4):
    """Rectangle with stepped (pixel) corners and a thick border."""
    def notched(x, y, w, h, p):
        return (f"M{x + p} {y}h{w - 2 * p}v{p}h{p}v{h - 2 * p}h-{p}v{p}h-{w - 2 * p}v-{p}h-{p}"
                f"v-{h - 2 * p}h{p}z")
    return (f'<path d="{notched(x, y, w, h, p)}" fill="{border}"/>'
            f'<path d="{notched(x + bw, y + bw, w - 2 * bw, h - 2 * bw, p)}" fill="{fill}"/>')


def sprite(rows, x0, y0, pal, s=1):
    out = []
    for dy, row in enumerate(rows):
        dx = 0
        while dx < len(row):
            ch = row[dx]
            if ch == ".":
                dx += 1
                continue
            run = 1
            while dx + run < len(row) and row[dx + run] == ch:
                run += 1
            out.append(f'<rect x="{x0 + dx * s}" y="{y0 + dy * s}" width="{run * s}" height="{s}" fill="{pal[ch]}"/>')
            dx += run
    return "".join(out)


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{escape(title)}">\n'
            f'<title>{escape(title)}</title>\n{body}\n</svg>\n')


def wrap(s, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    if cur:
        lines.append(cur)
    return lines
