"""Generate an animated pixel-art night developer room as SVG.

Usage: python make_room.py [NAME]   (default NAME = RIZAL, letters A-Z/space only)
Output: assets/room.svg
"""
import os
import sys

NAME = (sys.argv[1] if len(sys.argv) > 1 else "RIZAL").upper()
W, H, S = 160, 90, 6  # grid units, pixels per unit

FONT = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011",
    "D": "110101101101110", "E": "111100110100111", "F": "111100110100100",
    "G": "011100101101011", "H": "101101111101101", "I": "111010010010111",
    "J": "001001001101010", "K": "101101110101101", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010",
    "P": "110101110100100", "Q": "010101101111011", "R": "110101110101101",
    "S": "011100010001110", "T": "111010010010010", "U": "101101101101111",
    "V": "101101101101010", "W": "101101111111101", "X": "101101010101101",
    "Y": "101101010010010", "Z": "111001010100111", " ": "000000000000000",
}

out = []


def r(x, y, w, h, c, extra=""):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>')


def raw(s):
    out.append(s)


def sprite(rows, x0, y0, pal):
    """Draw a sprite from text rows; '.' is transparent. Runs are merged."""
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
            r(x0 + dx, y0 + dy, run, 1, pal[ch])
            dx += run


def anim(attr, values, dur, begin="0s"):
    return (f'<animate attributeName="{attr}" values="{values}" dur="{dur}" '
            f'begin="{begin}" repeatCount="indefinite"/>')


# ================= WALL (dark teal brick) =================
r(0, 0, W, 70, "#163a3e")
for row, y in enumerate(range(0, 54, 4)):  # brick pattern
    r(0, y, W, 1, "#12302f")
    off = (row % 2) * 5
    for x in range(off, W, 10):
        r(x, y + 1, 1, 3, "#12302f")
for i, (bx, by) in enumerate([(6, 5), (71, 17), (124, 45), (66, 41), (31, 1), (101, 9), (150, 49)]):
    r(bx, by, 4, 3, "#1b4448")  # a few lighter bricks
r(0, 54, W, 16, "#1d4a4c")  # wainscot
r(0, 54, W, 1, "#2f6b69")
r(0, 55, W, 1, "#102a2b")
for x in range(8, W, 16):
    r(x, 58, 12, 9, "#18403f")
    r(x, 58, 12, 1, "#133536")
r(0, 68, W, 2, "#0d2224")  # baseboard

# ================= FLOOR =================
r(0, 70, W, 20, "#4a2f22")
for i, y in enumerate(range(70, 90, 5)):
    r(0, y, W, 1, "#3a2419")
    off = (i % 2) * 13
    for x in range(off, W, 26):
        r(x, y, 1, 5, "#3a2419")
    r(0, y + 1, W, 1, "#563826")
# moonlight on floor
raw('<polygon points="8,70 46,70 62,90 18,90" fill="#a9b8ff" opacity="0.07"/>')

# ================= STRING LIGHTS =================
pts = [(x, 2 + int(3 * abs(((x % 40) - 20) / 20) * -1 + 3)) for x in range(0, W + 1, 4)]
for x, y in pts:
    r(x, y, 4, 1, "#1a1330")
colors = ["#ff5d9e", "#ffd978", "#6fe3ff", "#9aff8a"]
for n, x in enumerate(range(6, W, 10)):
    y = 2 + int(3 * abs(((x % 40) - 20) / 20) * -1 + 3)
    c = colors[n % 4]
    raw(f'<rect x="{x}" y="{y + 1}" width="2" height="2" fill="{c}">'
        + anim("opacity", "1;0.35;1", f"{2 + n % 3}s", f"{n * 0.35:.2f}s") + "</rect>")

# ================= WINDOW (left) =================
wx, wy, ww, wh = 8, 12, 38, 32
r(wx - 2, wy - 2, ww + 4, wh + 4, "#cfc6e0")
r(wx, wy, ww, wh, "#121a3d")
r(wx, wy + 10, ww, 10, "#18224d")
r(wx, wy + 20, ww, 12, "#1f2b5e")
# moon
sprite(["..mmm.", ".mmmmm", "mmmm..", "mmm...", "mmmm..", ".mmmmm", "..mmm."],
       wx + 27, wy + 3, {"m": "#fff1c2"})
# stars
for i, (sx, sy) in enumerate([(3, 3), (10, 6), (18, 2), (22, 9), (6, 12), (14, 14), (33, 15)]):
    raw(f'<rect x="{wx + sx}" y="{wy + sy}" width="1" height="1" fill="#ffffff">'
        + anim("opacity", "1;0.2;1", f"{1.6 + i * 0.4:.1f}s", f"{i * 0.3:.1f}s") + "</rect>")
# shooting star
raw(f'<rect x="{wx + 4}" y="{wy + 4}" width="4" height="1" fill="#ffffff" opacity="0">'
    + anim("opacity", "0;0;1;0;0", "9s")
    + f'<animate attributeName="x" values="{wx + 4};{wx + 4};{wx + 14};{wx + 20};{wx + 20}" dur="9s" repeatCount="indefinite"/>'
    + f'<animate attributeName="y" values="{wy + 4};{wy + 4};{wy + 8};{wy + 11};{wy + 11}" dur="9s" repeatCount="indefinite"/></rect>')
# city skyline
bld = [(0, 20, 6, "#0e1433"), (6, 16, 5, "#141b44"), (11, 22, 7, "#0e1433"), (18, 14, 6, "#141b44"),
       (24, 19, 5, "#0e1433"), (29, 12, 4, "#141b44"), (33, 18, 5, "#0e1433")]
for bx, by, bw, bc in bld:
    r(wx + bx, wy + by, bw, wh - by, bc)
lit = [(1, 22), (3, 25), (7, 18), (9, 21), (7, 26), (13, 24), (15, 27), (19, 16), (21, 19),
       (19, 23), (25, 21), (27, 25), (30, 14), (31, 18), (34, 20), (36, 24), (21, 28), (1, 29)]
for i, (lx, ly) in enumerate(lit):
    c = "#ffd978" if i % 3 else "#ffb36b"
    if i % 4 == 0:
        raw(f'<rect x="{wx + lx}" y="{wy + ly}" width="1" height="1" fill="{c}">'
            + anim("opacity", "1;1;0.2;1", f"{4 + i % 5}s", f"{i * 0.5:.1f}s") + "</rect>")
    else:
        r(wx + lx, wy + ly, 1, 1, c)
# mullions
r(wx + 18, wy, 2, wh, "#cfc6e0")
r(wx, wy + 15, ww, 2, "#cfc6e0")
r(wx + 1, wy + 1, 1, wh - 2, "#ffffff", 'opacity="0.08"')
# sill
r(wx - 4, wy + wh + 2, ww + 8, 3, "#b9a9d6")
r(wx - 4, wy + wh + 5, ww + 8, 1, "#7f6fa3")
# curtain rod + curtains
r(1, 7, 52, 2, "#c9a24a")
r(0, 6, 3, 4, "#e0bc5c")
r(51, 6, 3, 4, "#e0bc5c")
for cx, flip in ((2, False), (45, True)):
    for i in range(7):
        col = "#b8426b" if i % 2 == 0 else "#9a3459"
        h = 44 + (i % 3)
        r(cx + i, 9, 1, h, col)
    tie = cx + (5 if not flip else 0)
    r(cx, 30, 7, 2, "#e0bc5c")

# sleeping cat on sill
cat_pal = {"o": "#e8913a", "O": "#f6b066", "e": "#c9742a", "k": "#3a2416", "n": "#ff8fa8", "w": "#fff0dc"}
cat = [
    "..........o...o.",
    ".........oooooo.",
    "....ooooooOkoOko",
    "..ooOOOOOooooonw",
    ".oooeooeooeooooo",
    "ooooooooooooooo.",
    ".eeeeeeeeeeeee..",
]
raw('<g>')
sprite(cat, wx + 2, wy + wh - 5, cat_pal)
raw('</g>')
# tail
raw(f'<g><animateTransform attributeName="transform" type="rotate" values="0 {wx + 3} {wy + wh};-12 {wx + 3} {wy + wh};0 {wx + 3} {wy + wh}" dur="3s" repeatCount="indefinite"/>'
    f'<rect x="{wx - 2}" y="{wy + wh}" width="5" height="1" fill="#e8913a"/><rect x="{wx - 3}" y="{wy + wh - 2}" width="2" height="2" fill="#e8913a"/></g>')
# zzz
for i, (dx, dy) in enumerate([(14, -3), (17, -6), (20, -9)]):
    raw(f'<g opacity="0">{anim("opacity", "0;1;0", "3s", f"{i}s")}'
        f'<rect x="{wx + dx}" y="{wy + wh + dy - 2}" width="3" height="1" fill="#e9e2ff"/>'
        f'<rect x="{wx + dx + 1}" y="{wy + wh + dy - 1}" width="1" height="1" fill="#e9e2ff"/>'
        f'<rect x="{wx + dx}" y="{wy + wh + dy}" width="3" height="1" fill="#e9e2ff"/></g>')

# ================= CABINET + RECORD PLAYER (under window) =================
r(6, 56, 40, 14, "#6b4a33")
r(6, 56, 40, 2, "#87603f")
r(7, 59, 18, 9, "#5c3f2b")
r(27, 59, 18, 9, "#5c3f2b")
r(23, 63, 1, 2, "#e0bc5c")
r(28, 63, 1, 2, "#e0bc5c")
r(8, 68, 2, 2, "#3a2419")
r(42, 68, 2, 2, "#3a2419")
# record player
r(9, 52, 18, 4, "#d8cbb0")
r(9, 52, 18, 1, "#efe3c8")
r(11, 51, 11, 2, "#1b1b22")
raw('<rect x="13" y="51" width="3" height="1" fill="#ff5d9e">' + anim("x", "13;18;13", "1.2s") + '</rect>')
r(23, 49, 1, 3, "#9a9aa8")
r(22, 49, 1, 1, "#9a9aa8")
# music notes floating
for i, (nx, d) in enumerate([(14, 4), (20, 5)]):
    raw(f'<g opacity="0">{anim("opacity", "0;1;0", f"{d}s", f"{i * 1.5}s")}'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;3 -8" dur="{d}s" begin="{i * 1.5}s" repeatCount="indefinite"/>'
        f'<rect x="{nx}" y="46" width="2" height="2" fill="#6fe3ff"/><rect x="{nx + 1}" y="42" width="1" height="4" fill="#6fe3ff"/>'
        f'<rect x="{nx + 2}" y="42" width="2" height="1" fill="#6fe3ff"/></g>')
# vinyl sleeves
r(32, 47, 9, 9, "#ff5d9e")
r(34, 49, 5, 5, "#ffd978")
r(36, 51, 1, 1, "#2a1f45")
r(39, 48, 5, 8, "#6fe3ff")

# ================= HANGING PLANT =================
r(57, 0, 1, 15, "#8a7a62")
r(53, 15, 9, 5, "#d9694f")
r(53, 15, 9, 1, "#ef8a6e")
raw('<g><animateTransform attributeName="transform" type="rotate" values="-3 57 0;3 57 0;-3 57 0" dur="6s" repeatCount="indefinite"/>')
for vx, vl in ((52, 14), (55, 20), (59, 17), (62, 11)):
    r(vx, 20, 1, vl, "#2f7a45")
    for k in range(2, vl, 3):
        r(vx - 1 + (k % 2) * 2, 20 + k, 2, 2, "#59c36a" if k % 2 else "#3fa05a")
r(52, 13, 11, 3, "#59c36a")
r(54, 11, 7, 2, "#78d98a")
raw('</g>')

# ================= NEON NAME SIGN =================
tw = len(NAME) * 8 - 2
nx0 = 96 - tw // 2
ny0 = 9
r(nx0 - 4, ny0 - 3, tw + 8, 16, "#ffffff", 'opacity="0.04"')
r(nx0 - 4, ny0 - 3, tw + 8, 1, "#ffffff", 'opacity="0.10"')
letters = []
for i, ch in enumerate(NAME):
    for k, b in enumerate(FONT.get(ch, FONT[" "])):
        if b == "1":
            letters.append(f'<rect x="{nx0 + i * 8 + (k % 3) * 2}" y="{ny0 + (k // 3) * 2}" width="2" height="2"/>')
glyphs = "".join(letters)
raw('<defs><filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="1.6"/></filter></defs>')
raw(f'<g fill="#ffa53d" filter="url(#glow)" opacity="0.9">{anim("opacity", "0.9;0.9;0.4;0.9;0.9;0.9", "5s")}{glyphs}</g>')
raw(f'<g fill="#ffe7b8">{anim("opacity", "1;1;0.6;1;1;1", "5s")}{glyphs}</g>')
# small neon </> on wall
neon_code = [
    "..1....1..1..",
    ".1.....1...1.",
    "1.....1.....1",
    ".1...1.....1.",
    "..1..1....1..",
]
cg = "".join(f'<rect x="{139 + c}" y="{8 + rr}" width="1" height="1"/>'
             for rr, row in enumerate(neon_code) for c, v in enumerate(row) if v == "1")
raw(f'<g fill="#ff5d9e" filter="url(#glow)">{cg}</g><g fill="#ffd1e6">{cg}</g>')

# ================= SHELVES (right) =================
for sy in (26, 42):
    r(134, sy, 24, 2, "#87603f")
    r(134, sy + 2, 24, 1, "#4a2f22")
    r(136, sy + 3, 1, 2, "#4a2f22")
    r(155, sy + 3, 1, 2, "#4a2f22")
books = [("#e24b4b", 9), ("#f2c230", 11), ("#3fa7d6", 8), ("#59c36a", 10), ("#a56bd6", 9), ("#ff8fa8", 7)]
for i, (c, h) in enumerate(books):
    r(136 + i * 2, 26 - h, 2, h, c)
    r(136 + i * 2, 26 - h + 2, 2, 1, "#ffffff", 'opacity="0.25"')
r(149, 20, 6, 2, "#f2c230")  # trophy
r(150, 22, 4, 2, "#f2c230")
r(151, 24, 2, 1, "#d9a520")
r(150, 25, 4, 1, "#d9a520")
r(148, 20, 1, 2, "#f2c230")
r(155, 20, 1, 2, "#f2c230")
r(150, 20, 1, 2, "#fff1a8")
# lower shelf: game console, plant, photo
r(136, 37, 9, 5, "#e8e8f0")
r(137, 38, 7, 3, "#2a1f45")
r(138, 39, 2, 1, "#ff5d9e")
r(141, 39, 2, 1, "#6fe3ff")
r(147, 38, 5, 4, "#d9694f")
r(147, 38, 5, 1, "#ef8a6e")
r(148, 34, 3, 4, "#3fa05a")
r(147, 33, 2, 2, "#59c36a")
r(150, 32, 2, 3, "#59c36a")
r(153, 36, 4, 6, "#f0e0b8")
r(154, 37, 2, 3, "#6fe3ff")

# ================= GUITAR (right, leaning on wall) =================
gp = {"b": "#c8553d", "B": "#e07a5f", "d": "#8e3826", "h": "#1b1b22", "n": "#6b4421", "s": "#d8cbb0", "k": "#e0bc5c"}
guitar = [
    ".....kk.....",
    ".....hh.....",
    ".....nn.....",
    ".....nn.....",
    ".....nn.....",
    ".....nn.....",
    ".....nn.....",
    ".....nn.....",
    ".....nn.....",
    ".....nn.....",
    "....bnnb....",
    "...bBnnBb...",
    "...bBnnbb...",
    "....bnnb....",
    "...bbnnbb...",
    "..bBBhhbbb..",
    ".bBBbhhbbbb.",
    ".bBbbbbbbbb.",
    ".bbbbssbbbb.",
    ".dbbbbbbbbd.",
    "..dbbbbbbd..",
    "...dddddd...",
]
sprite(guitar, 143, 50, gp)

# ================= DESK =================
r(58, 52, 76, 3, "#9a6532")
r(58, 52, 76, 1, "#b8793c")
r(58, 55, 76, 2, "#6b4421")
r(60, 57, 3, 17, "#5a3a1d")
r(129, 57, 3, 17, "#5a3a1d")
r(60, 73, 3, 1, "#2d1d10")
r(129, 73, 3, 1, "#2d1d10")
r(63, 57, 18, 10, "#7a4e27")  # drawer block
r(63, 61, 18, 1, "#5a3a1d")
r(71, 59, 2, 1, "#e0bc5c")
r(71, 63, 2, 1, "#e0bc5c")

# laptop (left)
r(62, 39, 14, 11, "#3a3f52")
r(63, 40, 12, 9, "#0b1522")
for i, h in enumerate([3, 5, 4, 7, 6, 8]):  # bar chart
    raw(f'<rect x="{64 + i * 2}" y="{48 - h}" width="1" height="{h}" fill="#9aff8a">'
        + anim("height", f"{h};{max(1, h - 3)};{h}", f"{1.5 + i * 0.3:.1f}s")
        + anim("y", f"{48 - h};{48 - max(1, h - 3)};{48 - h}", f"{1.5 + i * 0.3:.1f}s") + "</rect>")
r(60, 50, 18, 2, "#c8cdd8")
r(60, 50, 18, 1, "#e8ebf2")

# main monitor
r(78, 24, 38, 24, "#1b1b26")
r(78, 24, 38, 1, "#2d2d3d")
r(80, 26, 34, 20, "#0b1522")
r(94, 48, 6, 3, "#2a2a38")
r(90, 51, 14, 1, "#2a2a38")
code_lines = [(0, 10, "#ff79c6"), (2, 16, "#8be9fd"), (2, 9, "#f1fa8c"), (4, 20, "#9aff8a"),
              (4, 12, "#ff79c6"), (2, 18, "#8be9fd"), (0, 6, "#ff79c6"), (0, 14, "#bd93f9")]
for i, (ind, w, c) in enumerate(code_lines):
    r(82 + ind, 28 + i * 2, w, 1, c, 'opacity="0.9"')
# new line being typed + blinking cursor
raw('<rect x="82" y="44" width="1" height="1" fill="#9aff8a">' + anim("width", "1;8;14;20;20", "4s") + '</rect>')
raw('<rect x="103" y="44" width="2" height="1" fill="#ffffff">' + anim("opacity", "1;0;1", "1s") + '</rect>')
r(80, 26, 34, 20, "#6fe3ff", 'opacity="0.03"')
# screen glow on wall
raw('<rect x="72" y="20" width="50" height="34" fill="#6fe3ff" opacity="0.05">'
    + anim("opacity", "0.04;0.07;0.04", "3s") + "</rect>")

# desk lamp (right)
r(120, 50, 8, 2, "#2a2a38")
r(123, 42, 1, 8, "#ffd978")
r(123, 42, 6, 1, "#ffd978")
r(126, 36, 7, 4, "#ffd978")
r(127, 40, 5, 1, "#fff1c2")
raw('<polygon points="126,41 133,41 140,52 116,52" fill="#ffd978" opacity="0.10">'
    + anim("opacity", "0.08;0.13;0.08", "4s") + "</polygon>")

# mug + steam
r(112, 47, 5, 5, "#f0f0f0")
r(117, 48, 2, 3, "#f0f0f0")
r(113, 48, 3, 1, "#6b4421")
r(112, 47, 5, 1, "#ffffff")
for i, sx in enumerate((113, 115)):
    raw(f'<rect x="{sx}" y="45" width="1" height="2" fill="#ffffff" opacity="0">'
        + anim("opacity", "0;0.7;0", "2.4s", f"{i * 1.2}s")
        + anim("y", "46;40", "2.4s", f"{i * 1.2}s") + "</rect>")

# keyboard + mouse
r(86, 51, 18, 1, "#c8cdd8")
raw('<rect x="86" y="51" width="18" height="1" fill="#ff5d9e" opacity="0.6">'
    + anim("fill", "#ff5d9e;#6fe3ff;#9aff8a;#ffd978;#ff5d9e", "4s") + "</rect>")
r(106, 51, 2, 1, "#c8cdd8")

# ================= PERSON (seen from behind) =================
pal = {"h": "#2b1d14", "l": "#4a3222", "p": "#ff5d9e", "d": "#c23a73", "s": "#e0a47c", "k": "#c98a63",
       "u": "#6b4fd8", "v": "#5238b5", "w": "#8a72f0", "o": "#5a42c4"}
head = [
    "...pppppp...",
    "..phhhhhhp..",
    ".phhllhhhhp.",
    ".phlhhhhhhp.",
    "ddhhhhhhhhdd",
    "ddhhhhhhhhdd",
    "ddhhhhhhhhdd",
    "ddhhhhhhhhdd",
    ".dhhhhhhhhd.",
    "..hhhhhhhh..",
    "...hhhhhh...",
    "....ssss....",
    "....kkkk....",
]
torso = [
    "......oooooooooo......",
    "....wwovvvvvvvvowww...",
    "..wwuuuovvvvvvouuuuu..",
    ".wuuuuuuooooooouuuuuu.",
    "wuuuuuuuuuuuuuuuuuuuuu",
    "uuuuuuuuuuuuuuuuuuuuuv",
    "uuuuuuuuuuuuuuuuuuuuuv",
    "uuuuuuuuuuuuuuuuuuuuuv",
]
raw('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 0.4;0 0" dur="3s" repeatCount="indefinite"/>')
sprite(torso, 84, 45, pal)
sprite(head, 89, 33, pal)
raw('</g>')
# hands on keyboard (typing)
for i, hx in enumerate((85, 103)):
    raw(f'<rect x="{hx}" y="50" width="3" height="2" fill="#e0a47c">'
        + anim("y", "50;49;50;50", "0.45s", f"{i * 0.22:.2f}s") + "</rect>")

# gaming chair (in front of the person)
cp = {"c": "#1e1a2e", "C": "#2c2642", "p": "#ff5d9e", "g": "#3a3450"}
chair = [
    "..cCCCCCCCCCCCCc..",
    ".cCCpCCCCCCCCpCCc.",
    ".cCCpCCCCCCCCpCCc.",
    ".cCCpCCCCCCCCpCCc.",
    ".cCCpCCCCCCCCpCCc.",
    ".cCCpCCCCCCCCpCCc.",
    ".cCCpCCCCCCCCpCCc.",
    ".cCCpCCCCCCCCpCCc.",
    ".cCCpCCCCCCCCpCCc.",
    ".cCCpCCCCCCCCpCCc.",
    ".cCCCCCCCCCCCCCCc.",
    "..cccccccccccccc..",
    "gggggggggggggggggg",
    "cccccccccccccccccc",
]
sprite(chair, 86, 52, cp)
r(94, 66, 2, 7, "#3a3450")
r(86, 73, 18, 1, "#3a3450")
r(85, 74, 3, 2, "#111018")
r(93, 74, 4, 2, "#111018")
r(102, 74, 3, 2, "#111018")

# ================= RUG (oval, terracotta + cream rings) =================
rcx, rcy, rax, ray = 96, 82, 30, 5.5
ring_cols = ["#b5543a", "#f3e2c3", "#e0913f", "#c8553d", "#f3e2c3"]
for yy in range(76, 89):
    for xx in range(64, 129):
        d = ((xx + 0.5 - rcx) / rax) ** 2 + ((yy + 0.5 - rcy) / ray) ** 2
        if d <= 1:
            idx = min(int((1 - d) * 5.5), 4)
            r(xx, yy, 1, 1, ring_cols[idx])
# center diamonds
for dx in (-12, 0, 12):
    r(rcx + dx - 1, rcy - 1, 2, 2, "#c8553d")
    r(rcx + dx - 2, rcy - 0, 1, 1, "#c8553d")
    r(rcx + dx + 1, rcy - 0, 1, 1, "#c8553d")
# fringe on the ends
for fy in range(80, 85, 2):
    r(64, fy, 2, 1, "#f3e2c3")
    r(127, fy, 2, 1, "#f3e2c3")

# ================= SLIPPERS + BACKPACK =================
r(129, 84, 5, 2, "#6fe3ff")
r(135, 85, 5, 2, "#6fe3ff")
r(50, 64, 8, 9, "#2f6b4f")
r(51, 63, 6, 2, "#2f6b4f")
r(51, 67, 6, 3, "#3d8a66")
r(53, 68, 2, 1, "#e0bc5c")

# ================= FLOATING DUST =================
for i, (x, y, d) in enumerate([(30, 50, 7), (64, 30, 9), (120, 20, 8), (140, 60, 6), (20, 30, 10)]):
    raw(f'<rect x="{x}" y="{y}" width="1" height="1" fill="#ffd978" opacity="0">'
        + anim("opacity", "0;0.7;0", f"{d}s", f"{i}s")
        + anim("y", f"{y};{y - 8}", f"{d}s", f"{i}s") + "</rect>")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * S}" height="{H * S}" '
       f'shape-rendering="crispEdges">\n' + "\n".join(out) + "\n</svg>\n")

os.makedirs("assets", exist_ok=True)
with open("assets/room.svg", "w", encoding="utf-8") as f:
    f.write(svg)
print("wrote assets/room.svg", len(svg), "bytes")
