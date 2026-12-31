#!/usr/bin/env python3
"""Draws the board's emblems, the heroes and the dragon as gray pictures for the Newton.

    python3 tools/make_tiles.py [preview.png]      (needs Pillow)

Writes src/tiles.ns.  The form is the one Newton OS 2.1 uses for its own gray
icons: 4-bit 'cbits, 0 white to 15 black, after a 16-byte header."""
import math, os, struct, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = 16      # drawn 16 times as large, on 48 by 48; fat widens the lines of small ones
W, L, M, G, B = 0, 3, 6, 10, 15                                                # white to black
class Pen:
    def __init__(s, fat=1): s.fat = fat; s.im = Image.new('L', (48 * K, 48 * K), 255); s.d = ImageDraw.Draw(s.im)
    c = staticmethod(lambda v: None if v is None else 255 - v * 17)
    def o(s, x0, y0, x1, y1, f=W, w=1.6): s.d.ellipse([v * K for v in (x0, y0, x1, y1)], s.c(f), 0 if w else None, round(w * K * s.fat))
    def r(s, x0, y0, x1, y1, f=W, w=1.6, q=0): s.d.rounded_rectangle([v * K for v in (x0, y0, x1, y1)], q * K, s.c(f), 0 if w else None, round(w * K * s.fat))
    def p(s, pts, f=W, w=1.6):
        q = [(x * K, y * K) for x, y in pts]; s.d.polygon(q, s.c(f))
        if w: s.l(pts + pts[:1], w)
    def l(s, pts, w=1.6, f=B):
        s.d.line([(x * K, y * K) for x, y in pts], s.c(f), round(w * K * s.fat), 'curve')
        for x, y in pts: s.d.ellipse([(x - w * s.fat / 2) * K, (y - w * s.fat / 2) * K, (x + w * s.fat / 2) * K, (y + w * s.fat / 2) * K], s.c(f))
    def a(s, x0, y0, x1, y1, a, b, w=1.6, f=B): s.d.arc([v * K for v in (x0, y0, x1, y1)], a, b, s.c(f), round(w * K * s.fat))
    def pie(s, x0, y0, x1, y1, a, b, f=W, w=1.6): s.d.pieslice([v * K for v in (x0, y0, x1, y1)], a, b, s.c(f), 0 if w else None, round(w * K * s.fat))
def eyes(s, y=22, d=5, r=1.3):
    for x in (24 - d, 24 + d): s.o(x - r, y - r, x + r, y + r, B, 0)
def smile(s, y=25, w=5): s.a(24 - w, y - 3, 24 + w, y + 5, 25, 155, 1.5)


# --- the heroes
def knight(s):                                  # a great helm with a plume
    s.pie(6, 36, 42, 66, 180, 360, G); s.p([(24, 10), (26, 2), (36, 1), (42, 8), (40, 18), (34, 9)], M)
    s.r(11, 8, 37, 40, L, 1.8, 6); s.r(11, 18, 37, 23.5, B, 0); s.r(22, 9, 26, 39, W, 1.2)
    for y in (28, 32, 36):
        for x in (16, 31): s.o(x - 1.2, y - 1.2, x + 2, y + 2, B, 0)
def wizard(s):                                  # a tall starry hat and a long beard
    s.pie(7, 36, 41, 66, 180, 360, G); s.o(14, 15, 34, 37, W); s.p([(12, 27), (36, 27), (32, 41), (24, 47), (16, 41)], W)
    s.p([(12, 19), (22, 2), (31, 1), (28, 6), (36, 19)], G); s.r(6, 17, 42, 21.5, B, 0, 2); eyes(s, 25.5, 4.5, 1.5)
    s.p([(24, 29), (17, 32), (24, 31), (31, 32)], B, 0); star(s, 23, 12, 4.5, W)
def rogue(s):                                   # a deep hood, only the eyes to be seen
    s.p([(24, 2), (38, 14), (42, 47), (6, 47), (10, 14)], G); s.o(13, 11, 35, 36, B)
    for x in (19, 29): s.p([(x - 4, 21), (x + 4, 21 if x > 24 else 23), (x + 3, 25), (x - 3, 25)], W, 0)
    s.p([(15, 28), (33, 28), (31, 36), (24, 40), (17, 36)], M, 1.4); s.o(21, 40, 27, 46, W, 1.4)
def dwarf(s):                                   # a horned helmet and a braided beard
    s.pie(5, 34, 43, 66, 180, 360, M); s.p([(12, 16), (3, 13), (3, 3), (8, 8), (15, 9)], W); s.p([(36, 16), (45, 13), (45, 3), (40, 8), (33, 9)], W)
    s.o(13, 12, 35, 35, W); s.p([(11, 25), (37, 25), (36, 37), (29, 47), (19, 47), (12, 37)], G); s.o(18, 25, 30, 32, W, 0)
    s.pie(11, 4, 37, 32, 180, 360, L); s.r(10, 16, 38, 20, B, 0); eyes(s, 23); s.o(20.5, 23, 27.5, 30, W, 1.4); s.l([(20, 38), (28, 38)], 1.6, W); s.l([(21, 42), (27, 42)], 1.6, W)
def elf(s):                                     # long ears and a circlet with a leaf
    s.r(10, 8, 38, 40, L, 1.6, 10); s.pie(6, 36, 42, 66, 180, 360, M); s.p([(14, 20), (1, 11), (12, 28)], W); s.p([(34, 20), (47, 11), (36, 28)], W)
    s.o(13, 9, 35, 36, W); s.pie(12, 6, 36, 30, 185, 355, L); s.l([(13, 17), (35, 17)], 2.2); s.p([(24, 21), (20, 15), (24, 8), (28, 15)], B, 0); eyes(s, 23.5); smile(s, 27)
def necro(s):                                   # a skull under a crown of thorns
    s.p([(24, 14), (44, 47), (4, 47)], G); s.o(10, 9, 38, 34, W); s.r(16, 27, 32, 39, W, 1.6, 2); s.r(17, 25, 31, 31, W, 0)
    s.o(14.5, 18, 22.5, 27, B, 0); s.o(25.5, 18, 33.5, 27, B, 0); s.p([(24, 27), (21.5, 31), (26.5, 31)], B, 0)
    for x in (20, 24, 28): s.l([(x, 34), (x, 38)], 1.2)
    s.p([(10, 15), (8, 4), (15, 9), (19, 1), (24, 8), (29, 1), (33, 9), (40, 4), (38, 15)], G)

def star(s, x, y, r, f=B):
    s.p([(x + (r if i % 2 == 0 else r * .42) * math.sin(math.pi * i / 5), y - (r if i % 2 == 0 else r * .42) * math.cos(math.pi * i / 5)) for i in range(10)], f, 0)
# --- the realms, one emblem for each set
def mire(s):                                    # toadstool
    s.r(18, 22, 30, 45, W, 1.6, 4); s.pie(3, 4, 45, 48, 180, 360, G); s.l([(4, 26), (44, 26)], 2)
    for x, y, r in ((15, 18, 3.6), (27, 11, 3.6), (35, 20, 3)): s.o(x - r, y - r, x + r, y + r, W, 0)
def wood(s):                                    # fir tree
    s.r(20, 36, 28, 47, B, 0)
    for y, w in ((25, 20), (13, 16), (1, 11)): s.p([(24, y), (24 + w, y + 15), (24 - w, y + 15)], M)
def coast(s):                                   # anchor
    s.o(18, 1, 30, 13, None, 3.4); s.l([(24, 12), (24, 43)], 4.6); s.l([(14, 18), (34, 18)], 4); s.a(6, 10, 42, 45, 15, 165, 4.6)
    s.p([(2, 32), (6, 21), (14, 31)], B, 0); s.p([(46, 32), (42, 21), (34, 31)], B, 0)
def vale(s):                                    # an ear of wheat
    s.l([(24, 8), (24, 47)], 3)
    for i in range(4):
        y = 10 + i * 9
        for d in (-1, 1): s.p([(24, y + 9), (24 + d * 5, y), (24 + d * 13, y - 5), (24 + d * 12, y + 5)], L, 1.7)
    s.p([(24, 1), (28, 7), (24, 13), (20, 7)], L, 1.7)
def ash(s):                                     # flame
    s.p([(22, 1), (30, 10), (32, 17), (37, 13), (42, 28), (38, 40), (28, 46), (18, 46), (9, 39), (6, 28), (11, 17), (15, 22), (21, 13)], G)
    s.p([(25, 21), (32, 33), (29, 43), (24, 45), (18, 43), (16, 34)], W, 0)
def frost(s):                                   # snowflake
    for i in range(6):
        t = math.pi * i / 3; c, n = math.sin(t), math.cos(t); s.l([(24, 24), (24 + 21 * c, 24 - 21 * n)], 3.2)
        for z in (-1, 1): q = t + z * .85; s.l([(24 + 12 * c, 24 - 12 * n), (24 + 12 * c + 8 * math.sin(q), 24 - 12 * n - 8 * math.cos(q))], 2.6)
def dusk(s):                                    # bat
    s.p([(24, 34), (18, 27), (12, 33), (8, 26), (1, 30), (3, 13), (13, 10), (18, 17), (19, 8), (22, 13), (26, 13), (29, 8), (30, 17), (35, 10), (45, 13), (47, 30), (40, 26), (36, 33), (30, 27)], B, 0)
    s.o(20.4, 16, 23, 18.6, W, 0); s.o(25, 16, 27.6, 18.6, W, 0)
def heaven(s):                                  # sun
    for i in range(8): t = math.pi * i / 4; s.l([(24 + 15 * math.cos(t), 24 + 15 * math.sin(t)), (24 + 21.5 * math.cos(t), 24 + 21.5 * math.sin(t))], 3.4)
    s.o(12, 12, 36, 36, L, 2.4)
def portal(s):                                  # an arch with a whirl in it
    s.r(4, 2, 44, 60, G, 2, 20); s.r(12, 10, 36, 60, W, 1.6, 12)
    s.a(16, 17, 34, 35, 0, 300, 2.8); s.a(20, 21, 30, 31, 90, 360, 2.8); s.l([(2, 46), (46, 46)], 3)
def alchemist(s):                               # flask
    s.p([(19, 4), (19, 19), (6, 40), (9, 45), (39, 45), (42, 40), (29, 19), (29, 4)], W, 2); s.p([(14, 30), (34, 30), (40, 40), (37, 43), (11, 43), (8, 40)], G, 0); s.r(16, 1, 32, 6, B, 0, 1)
    s.o(19, 33, 24, 38, W, 0); s.o(26, 35, 30, 39, W, 0)
def runesmith(s):                               # a rune cut in stone
    s.p([(12, 46), (8, 16), (18, 3), (34, 5), (41, 20), (38, 46)], L, 2); s.l([(19, 40), (19, 13)], 3.6); s.l([(19, 13), (32, 21), (19, 29)], 3.6); s.l([(20, 28), (32, 39)], 3.6)
def quest(s):                                   # scroll
    s.r(9, 6, 39, 42, W, 2); s.r(4, 2, 44, 11, M, 2, 4); s.r(4, 37, 44, 46, M, 2, 4)
    for y in (17, 23, 29): s.l([(15, y), (33 if y < 29 else 25, y)], 2.4)
def omen(s):                                    # an eye with rays
    s.p([(2, 29), (12, 18), (24, 14), (36, 18), (46, 29), (36, 39), (24, 43), (12, 39)], W, 2.2); s.o(15, 18, 33, 38, G); s.o(20, 23, 28, 33, B, 0)
    for x0, x1 in ((24, 24), (12, 8), (36, 40)): s.l([(x0, 9 if x0 == 24 else 12), (x1, 2 if x0 == 24 else 6)], 3)
def tax(s):                                     # coins
    for x, y, k in ((15, 22, 4), (33, 30, 2)):
        for i in range(k + 1): s.o(x - 13, y + 14 - i * 6, x + 13, y + 25 - i * 6, L if i == k else W, 2)
# --- the corners
def gate(s):
    s.r(8, 14, 40, 60, L, 1.4); s.r(2, 8, 14, 60, M, 1.4); s.r(34, 8, 46, 60, M, 1.4); s.r(17, 24, 31, 70, B, 1, 7)
    for x in (2, 10, 34, 42): s.r(x, 3, x + 4, 10, M, 1.2)
    for x in (17, 22, 27): s.r(x, 10, x + 4, 15, L, 1.2)
    s.l([(24, 9), (24, 0)], 1.2); s.p([(24, 0), (32, 2.5), (24, 5)], B, 0); s.l([(24, 26), (24, 47)], 1, W); s.l([(18, 36), (30, 36)], 1, W); s.l([(1, 46.6), (47, 46.6)], 1.6)
def dungeon(s):
    s.r(3, 3, 45, 45, M, 1.8, 3); s.r(9, 9, 39, 39, B, 0, 2)
    for x in (15, 24, 33): s.r(x - 2, 7, x + 2, 41, W, 1)
    s.r(7, 21, 41, 25, W, 1); s.r(28, 27, 38, 36, L, 1.4, 1); s.o(31.6, 29.5, 34.4, 32.5, B, 0)
def moonwell(s):
    s.o(15, 0, 37, 22, G); s.o(20, -2, 41, 18, W, 0); star(s, 34, 9, 4.6)
    s.p([(5, 29), (43, 29), (39, 46), (9, 46)], M); s.o(3, 22, 45, 35, W); s.o(8, 25, 40, 33, G, 1.2); s.l([(16, 29), (24, 28)], 1.4, W)
    s.l([(8, 38), (40, 38)], 1); 
    for x in (16, 24, 32): s.l([(x, 35), (x, 38)], 1); s.l([(x - 4, 38), (x - 4, 45)], 1)
def lair(s):
    s.p([(1, 46), (7, 20), (16, 8), (25, 3), (36, 10), (43, 24), (47, 46)], M); s.p([(8, 46), (12, 28), (22, 19), (33, 22), (40, 46)], B, 0)
    for x in (18, 30): s.p([(x - 4, 30 if x < 24 else 33), (x + 4, 33 if x < 24 else 30), (x + 1, 36), (x - 2, 36)], W, 0)
    for x in (16, 21, 26, 31): s.p([(x - 2, 40), (x + 2, 40), (x, 45)], W, 0)
# --- the dragon, seen from the side with a wing up
def dragon(s):
    s.p([(21, 24), (10, 21), (2, 27), (4, 14), (13, 4), (27, 1), (24, 10), (31, 19)], L); s.l([(27, 2), (12, 21)], 1); s.l([(26, 2), (4, 25)], 1)
    s.p([(33, 21), (32, 13), (35, 7), (33, 1), (38, 5), (44, 7), (47, 13), (45, 15), (39, 14), (40, 23), (35, 35), (25, 40), (17, 39), (8, 44), (1, 40), (8, 40), (15, 31), (24, 24)], G)
    s.o(38.2, 8, 41, 10.8, W, 0); s.r(23, 38, 27, 46, G, 1.2, 1); s.r(31, 35, 35, 46, G, 1.2, 1)
    s.p([(33, 22), (36, 27), (30, 34), (25, 36), (28, 28)], L, 0)

HEROES = [knight, wizard, rogue, dwarf, elf, necro]
SMALL = [mire, wood, coast, vale, ash, frost, dusk, heaven, portal, alchemist, runesmith, quest, omen, tax]
CORNERS = [gate, dungeon, moonwell, lair]
SETS = [('Emblems', 20, SMALL, 1.35), ('Corners', 32, CORNERS, 1), ('Faces', 28, HEROES, 1), ('Bigs', 48, HEROES + [quest, omen, dragon], 1), ('Dragons', 24, [dragon], 1)]

def tile(f, S, fat):
    s = Pen(fat); f(s); im = s.im.resize((S, S), Image.LANCZOS); q = list(im.tobytes())
    return [[max(0, min(15, round((255 - v) / 17 * (1.12 if S < 40 else 1)))) for v in q[i * S:i * S + S]] for i in range(S)]
# --- pieces: a disc with a hero's letter, white for the Newton and black for people; and the letters alone
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def letter(c, S, h, disc=None):
    k = 16; im = Image.new('L', (S * k, S * k), 255); d = ImageDraw.Draw(im)
    if disc is not None: d.ellipse([k * .3, k * .3, S * k - k * .3, S * k - k * .3], disc, 0, int(k * 1.3))
    f = ImageFont.truetype(FONT, round(h * k / .729)); x0, y0, x1, y1 = d.textbbox((0, 0), c, font=f)
    d.text(((S * k - x0 - x1) / 2, (S * k - y0 - y1) / 2), c, font=f, fill=255 if disc == 0 else 0)
    q = im.resize((S, S), Image.BOX).tobytes(); return [[round((255 - v) / 17) for v in q[i * S:i * S + S]] for i in range(S)]
CLASS = 'KWRDEN'
def pack(l):
    S = len(l); rb = (S + 7) // 8 * 4
    return struct.pack('>IHHhhhh', 0, rb, 0, 0, 0, S, S) + b''.join(bytes((r + [0])[i] << 4 | (r + [0])[i + 1] for i in range(0, S, 2)).ljust(rb, b'\0') for r in l)
def hexs(b): h = b.hex().upper(); return '\n'.join('        "%s"' % h[i:i + 96] for i in range(0, len(h), 96))
T = [(n, S, [tile(f, S, fat) for f in fs]) for n, S, fs, fat in SETS]
T += [('Tokens', 15, [letter(c, 15, 7.6, v) for v in (255, 0) for c in CLASS]), ('Letters', 9, [letter(c, 9, 8) for c in CLASS])]
out = ['// Pictures, made by tools/make_tiles.py\n']
for S in sorted({S for _, S, _ in T}): out.append("DefConst('kRmBox%d, {left: 0, top: 0, right: %d, bottom: %d});" % (S, S, S))
out.append(''); at = 0
for n, S, ls in T:
    for i, l in enumerate(ls): out.append("DefConst('kRmPic%d, {\n    bounds: kRmBox%d,\n    colorData: {bitdepth: 4, cbits: MakeBinaryFromHex(\n%s, 'cbits)}});\n" % (at + i, S, hexs(pack(l))))
    out.append("DefConst('kRm%s, [%s]);\n" % (n, ', '.join(('\n    ' if i % 9 == 0 else '') + 'kRmPic%d' % (at + i) for i in range(len(ls))))); at += len(ls)
open(HERE + '/src/tiles.ns', 'w').write('\n'.join(out))
if len(sys.argv) > 1:
    im = Image.new('L', (14 * 34, 330), 200); y = 2
    for n, S, ls in T:
        x = 2
        for l in ls:
            if x + S > im.width: x = 2; y += S + 3
            t = Image.new('L', (S, S)); t.putdata([255 - v * 17 for r in l for v in r]); im.paste(t, (x, y)); x += S + 4
        y += S + 3
    im.resize((im.width * 3, im.height * 3), 0).save(sys.argv[1])
print(at, 'pictures')
