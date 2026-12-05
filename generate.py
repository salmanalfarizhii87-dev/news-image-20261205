"""Draw the 5 December 2026 world-news front page (1024x1024 PNG, deterministic).

Layout is a newspaper front page: masthead, dated strap, stat strip, three
illustrated leads, three second reads, eight briefs, a world map of where the
day happened, and a dated "also" column. All coordinates are design units
(1024x1024); SX() scales them once onto the supersampled canvas.
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2
W = H = 1024 * S

PAPER = (250, 248, 243)
INK = (26, 28, 32)
MUTED = (108, 108, 104)
RULE = (196, 192, 184)
RED = (176, 44, 44)
NAVY = (26, 46, 74)
BLUE = (48, 98, 148)
GOLD = (176, 134, 40)
GREEN = (52, 108, 72)
TEAL = (32, 104, 112)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

_cache = {}


def F(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, int(size * S))
    return _cache[key]


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def SX(*v):
    return [x * S for x in v]


def tw(t, f):
    b = d.textbbox((0, 0), t, font=f)
    return (b[2] - b[0]) / S


def fit(t, f, maxw):
    if tw(t, f) <= maxw:
        return t
    t = t.rstrip()
    while t and tw(t + "\u2026", f) > maxw:
        t = t[:-1]
    return t.rstrip() + "\u2026"


def wrap(t, f, maxw, maxlines=99):
    words, lines, cur = t.split(), [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if tw(cand, f) <= maxw:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > maxlines:
        lines = lines[:maxlines]
        lines[-1] = fit(lines[-1] + " " + " ".join(lines[maxlines:]), f, maxw)
    return lines


def text(x, y, t, f, fill=INK, anchor="la"):
    d.text((x * S, y * S), t, font=f, fill=fill, anchor=anchor)


def para(x, y, t, f, maxw, leading, fill=INK, maxlines=99, anchor="la"):
    lines = wrap(t, f, maxw, maxlines)
    for i, ln in enumerate(lines):
        text(x, y + i * leading, ln, f, fill, anchor)
    return y + len(lines) * leading


def rule(x1, y, x2, fill=RULE, width=1):
    d.rectangle(SX(x1, y, x2, y + width), fill=fill)


def box(x, y, w, h, fill, outline=None, r=0, width=1):
    if r:
        d.rounded_rectangle(SX(x, y, x + w, y + h), radius=r * S, fill=fill,
                            outline=outline, width=int(width * S))
    else:
        d.rectangle(SX(x, y, x + w, y + h), fill=fill, outline=outline, width=int(width * S))


def ell(x1, y1, x2, y2, fill, outline=None, width=0):
    """Ellipse given by its absolute bounding box, in design units."""
    d.ellipse(SX(x1, y1, x2, y2), fill=fill, outline=outline, width=int(width * S))


def poly(pts, fill, outline=None, width=0):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=outline, width=int(width * S))


def line(x1, y1, x2, y2, fill, width=1):
    d.line(SX(x1, y1, x2, y2), fill=fill, width=int(width * S))


M = 26
INNER = 1024 - 2 * M

# =========================================================== art helpers
def art_gambia(x, y, w, h):
    box(x, y, w, h, (242, 236, 224))
    # Gambian flag band along the bottom
    box(x, y + h * 0.80, w, h * 0.06, (152, 42, 50))
    box(x, y + h * 0.86, w, h * 0.032, (252, 252, 250))
    box(x, y + h * 0.892, w, h * 0.06, (30, 88, 64))
    box(x, y + h * 0.952, w, h * 0.048, (26, 62, 124))
    # translucent drum with a slot, marbles heaped inside
    box(x + w * 0.34, y + h * 0.34, w * 0.30, h * 0.46, (248, 250, 252), (58, 58, 56), width=1.6)
    ell(x + w * 0.34, y + h * 0.26, x + w * 0.64, y + h * 0.42, (236, 230, 218), (58, 58, 56), 1.6)
    for i, (mx, my, col) in enumerate(((0.40, 0.62, (152, 42, 50)), (0.46, 0.68, (26, 62, 124)),
                                      (0.53, 0.62, (30, 88, 64)), (0.42, 0.73, (26, 62, 124)),
                                      (0.50, 0.74, (152, 42, 50)), (0.56, 0.68, (152, 42, 50)))):
        ell(x + w * mx, y + h * my, x + w * (mx + 0.045), y + h * (my + 0.068), col)
    box(x + w * 0.40, y + h * 0.325, w * 0.18, h * 0.018, (44, 44, 42))
    # one marble about to drop in
    ell(x + w * 0.455, y + h * 0.10, x + w * 0.510, y + h * 0.185, (152, 42, 50))
    # tally tray on the left: marbles in divots, the count
    for r in range(3):
        for c in range(3):
            mx = x + w * (0.05 + c * 0.07)
            my = y + h * (0.44 + r * 0.11)
            ell(mx, my, mx + w * 0.048, my + h * 0.072, (152, 42, 50) if (r + c) % 3 == 0 else
                ((26, 62, 124) if (r + c) % 3 == 1 else (30, 88, 64)))
    # queue of voters on the right
    for i in range(2):
        cx = x + w * (0.78 + i * 0.09)
        ell(cx, y + h * 0.38, cx + w * 0.046, y + h * 0.465, (78, 68, 58))
        box(cx - w * 0.005, y + h * 0.48, w * 0.056, h * 0.30, (78, 68, 58))


def art_hormuz(x, y, w, h):
    """Night sea: a jet going down, the rescue boat, the strait's shipping."""
    box(x, y, w, h, (22, 38, 60))
    # stars
    for sx, sy in ((0.08, 0.10), (0.16, 0.24), (0.28, 0.08), (0.92, 0.14), (0.84, 0.30), (0.72, 0.06)):
        ell(x + w * sx, y + h * sy, x + w * sx + 1.6, y + h * sy + 1.6, (206, 214, 230))
    # sea
    box(x, y + h * 0.62, w, h * 0.38, (14, 52, 78))
    for i in range(3):
        line(x + w * 0.05, y + h * (0.72 + i * 0.09), x + w * 0.95, y + h * (0.72 + i * 0.09),
             (26, 70, 96), 1)
    # distant shipping
    for bx, bw in ((0.08, 0.14), (0.24, 0.10), (0.62, 0.12)):
        box(x + w * bx, y + h * 0.545, w * bw, h * 0.055, (40, 74, 96))
    # the jet, banked, nose down toward the water
    cx, cy = x + w * 0.44, y + h * 0.28
    poly([(cx - w * 0.15, cy + h * 0.04), (cx - w * 0.06, cy - h * 0.01), (cx, cy - h * 0.02),
          (cx + w * 0.04, cy + h * 0.01), (cx - w * 0.04, cy + h * 0.04)], (226, 232, 242))
    poly([(cx - w * 0.03, cy), (cx + w * 0.02, cy - h * 0.13), (cx + w * 0.05, cy - h * 0.13),
          (cx + w * 0.01, cy + h * 0.01)], (198, 206, 222))
    poly([(cx - w * 0.03, cy + h * 0.01), (cx + w * 0.02, cy + h * 0.13), (cx + w * 0.05, cy + h * 0.13),
          (cx + w * 0.01, cy + h * 0.02)], (184, 192, 210))
    poly([(cx - w * 0.12, cy), (cx - w * 0.15, cy - h * 0.05), (cx - w * 0.11, cy - h * 0.05),
          (cx - w * 0.09, cy)], (196, 204, 220))
    # smoke trail from the tail, curling down toward the water
    for i in range(6):
        t = i / 5
        px_, py_ = x + w * (0.265 + t * 0.10), y + h * (0.32 + t * 0.20)
        rr = (5.2 - t * 1.6) / 2
        ell(px_ - rr, py_ - rr, px_ + rr, py_ + rr, (120 + i * 4, 122 + i * 4, 128 + i * 4))
    # splash rings where it hit
    for i in range(3):
        d.ellipse(SX(x + w * 0.44 - i * 9, y + h * 0.60 - i * 3.4,
                     x + w * 0.44 + i * 9, y + h * 0.60 + i * 3.4),
                  outline=(160, 196, 214), width=int(1.2 * S))
    # rescue boat running toward it
    bx, by = x + w * 0.66, y + h * 0.60
    poly([(bx, by), (bx + w * 0.18, by), (bx + w * 0.16, by + h * 0.07),
          (bx + w * 0.02, by + h * 0.07)], (214, 220, 232))
    box(bx + w * 0.06, by - h * 0.05, w * 0.07, h * 0.05, (196, 204, 218))
    ell(bx + w * 0.085, by - h * 0.085, bx + w * 0.085 + 3.2, by - h * 0.085 + 3.2, (238, 196, 108))
    line(bx + w * 0.09, by - h * 0.085, bx + w * 0.09, by - h * 0.05, (150, 158, 172), 1)
    for i in range(2):
        line(bx - w * 0.03 - i * 4, by + h * 0.02 + i * 3, bx - w * 0.01 - i * 4,
             by + h * 0.02 + i * 3, (60, 110, 138), 1.4)


def art_fort(x, y, w, h):
    """Firing squad at the post: three shooters, the wall, the flag stripe."""
    box(x, y, w, h, (40, 42, 48))
    for i, col in enumerate(((176, 44, 44), (250, 248, 243), (26, 46, 74))):
        box(x, y + i * h * 0.048, w, h * 0.048, col)
    # wall with buttresses
    box(x, y + h * 0.56, w, h * 0.44, (56, 58, 64))
    for i in range(6):
        box(x + w * (0.02 + i * 0.165), y + h * 0.50, w * 0.10, h * 0.08, (56, 58, 64))
    # the post against the wall
    px = x + w * 0.60
    box(px - w * 0.020, y + h * 0.28, w * 0.040, h * 0.40, (104, 84, 58))
    box(px - w * 0.055, y + h * 0.26, w * 0.110, h * 0.036, (104, 84, 58))
    # three shooters from behind, rifles levelled at the post
    for sx in (0.12, 0.26, 0.40):
        bx = x + w * sx
        ell(bx - w * 0.024, y + h * 0.46, bx + w * 0.024, y + h * 0.58, (134, 138, 148))
        poly([(bx - w * 0.050, y + h * 0.94), (bx - w * 0.032, y + h * 0.57),
              (bx + w * 0.032, y + h * 0.57), (bx + w * 0.050, y + h * 0.94)], (92, 96, 106))
        line(bx + w * 0.004, y + h * 0.64, px - w * 0.045, y + h * 0.46, (210, 214, 222), 2.4)
    # helmet on the ground
    ell(x + w * 0.84, y + h * 0.82, x + w * 0.96, y + h * 0.95, (152, 158, 170))


def art_tunnel(x, y, w, h):
    """Tunnel mouth with fire and smoke, sized from h so any box works."""
    box(x, y, w, h, (48, 48, 50))
    # hillside
    poly([(x, y + h * 0.32), (x + w * 0.26, y + h * 0.10), (x + w * 0.50, y + h * 0.18),
          (x + w * 0.74, y + h * 0.06), (x + w, y + h * 0.30), (x + w, y + h * 0.40),
          (x, y + h * 0.40)], (66, 66, 64))
    # arch: half-round of radius r over a straight shaft
    cx, r = x + w * 0.5, h * 0.30
    top = y + h * 0.26
    d.pieslice(SX(cx - r, top, cx + r, top + r * 2), 180, 360, fill=(116, 116, 112))
    box(cx - r, top + r, r * 2, y + h * 0.96 - (top + r), (116, 116, 112))
    ri = r * 0.86
    d.pieslice(SX(cx - ri, top + r * 0.14, cx + ri, top + r * 0.14 + ri * 2), 180, 360, fill=(58, 32, 18))
    box(cx - ri, top + r * 0.14 + ri, ri * 2, y + h * 0.96 - (top + r * 0.14 + ri), (58, 32, 18))
    # road out of the mouth
    poly([(cx - ri, y + h * 0.96), (cx + ri, y + h * 0.96),
          (cx + ri * 0.8, y + h * 0.72), (cx - ri * 0.8, y + h * 0.72)], (44, 44, 46))
    # glow spilling out of the mouth
    for i, rr in enumerate((0.9, 0.66, 0.42)):
        d.pieslice(SX(cx - r * rr, top + r * 0.30 - r * rr * 0.4, cx + r * rr,
                      top + r * 0.30 + r * rr * 1.6), 180, 360,
                   fill=(96 + i * 44, 44 + i * 26, 12))
    # flames inside the arch
    base = y + h * 0.88
    for i, fx in enumerate((-0.62, -0.26, 0.10, 0.44)):
        fh = h * (0.30 + (i % 2) * 0.12)
        fw = r * 0.34
        bx = cx + fx * r
        poly([(bx, base), (bx + fw * 0.5, base - fh), (bx + fw, base)], (228, 128, 42))
        poly([(bx + fw * 0.24, base), (bx + fw * 0.5, base - fh * 0.52),
              (bx + fw * 0.76, base)], (250, 206, 112))
    # smoke over the hill
    for sx, sy, sw, sh in ((0.16, 0.02, 0.22, 0.20), (0.36, -0.04, 0.28, 0.24),
                           (0.60, 0.00, 0.24, 0.20), (0.78, 0.04, 0.18, 0.16)):
        ell(x + w * sx, y + h * sy, x + w * (sx + sw), y + h * (sy + sh), (88, 88, 88))
    # fire engine light bar at the mouth
    box(cx - r * 0.5, y + h * 0.94, r * 0.34, h * 0.045, (186, 46, 46))


def art_ukraine(x, y, w, h):
    """Kyiv at night under missile attack: skyline, a flash, a drone."""
    box(x, y, w, h, (26, 30, 40))
    # glow of the strike
    for i, rr in enumerate((0.55, 0.34, 0.18)):
        ell(x + w * 0.46 - w * rr, y + h * 0.30 - h * rr * 0.8,
            x + w * 0.46 + w * rr, y + h * 0.30 + h * rr * 1.2,
            (86 + i * 40, 52 + i * 30, 30 + i * 12))
    # skyline with lit windows
    for i, (bx, bh) in enumerate(((0.04, 0.34), (0.15, 0.52), (0.27, 0.30),
                                  (0.60, 0.46), (0.72, 0.32), (0.84, 0.50))):
        bw = w * 0.095
        box(x + w * bx, y + h * 0.92 - h * bh, bw, h * bh, (44, 50, 62))
        for r in range(3):
            for c in range(2):
                if (r + c + i) % 2 == 0:
                    box(x + w * bx + 3 + c * (bw * 0.36), y + h * 0.92 - h * bh + 5 + r * 7,
                        3.2, 3.4, (244, 202, 112))
    box(x, y + h * 0.92, w, h * 0.08, (20, 24, 32))
    # the missile, tail of flame
    mx, my = x + w * 0.50, y + h * 0.16
    poly([(mx, my - h * 0.14), (mx + w * 0.022, my), (mx + w * 0.022, my + h * 0.05),
          (mx, my + h * 0.02), (mx - w * 0.022, my + h * 0.05), (mx - w * 0.022, my)],
         (232, 236, 244))
    for i in range(4):
        ell(mx - w * 0.008, my + h * 0.05 + i * h * 0.045,
            mx + w * 0.008, my + h * 0.075 + i * h * 0.045, (242, 158, 70))
    # a drone crossing the top right
    dx, dy = x + w * 0.84, y + h * 0.14
    line(dx - w * 0.05, dy - h * 0.035, dx + w * 0.05, dy + h * 0.035, (176, 182, 196), 1.8)
    line(dx - w * 0.05, dy + h * 0.035, dx + w * 0.05, dy - h * 0.035, (176, 182, 196), 1.8)
    ell(dx - w * 0.014, dy - h * 0.016, dx + w * 0.014, dy + h * 0.016, (208, 214, 226))


def art_mine(x, y, w, h):
    """Reko Diq: the gold-mine headframe, gold bars, smoke from the attack."""
    box(x, y, w, h, (214, 176, 104))
    # desert ridge
    poly([(x, y + h * 0.56), (x + w * 0.22, y + h * 0.42), (x + w * 0.46, y + h * 0.50),
          (x + w * 0.72, y + h * 0.36), (x + w, y + h * 0.50), (x + w, y + h * 0.78),
          (x, y + h * 0.78)], (188, 148, 84))
    box(x, y + h * 0.74, w, h * 0.26, (166, 126, 66))
    # headframe over the shaft
    bx, by = x + w * 0.50, y + h * 0.74
    line(bx - w * 0.17, by, bx, y + h * 0.14, (66, 54, 38), 3)
    line(bx + w * 0.17, by, bx, y + h * 0.14, (66, 54, 38), 3)
    line(bx - w * 0.10, by, bx, y + h * 0.34, (66, 54, 38), 2)
    line(bx + w * 0.10, by, bx, y + h * 0.34, (66, 54, 38), 2)
    line(bx - w * 0.14, y + h * 0.40, bx + w * 0.14, y + h * 0.40, (66, 54, 38), 2)
    ell(bx - w * 0.048, y + h * 0.08, bx + w * 0.048, y + h * 0.22, (84, 70, 50))
    # gold bars, stacked
    for gx, gy in ((0.14, 0.86), (0.26, 0.86), (0.20, 0.76), (0.66, 0.86), (0.78, 0.86)):
        poly([(x + w * gx, y + h * gy), (x + w * (gx + 0.095), y + h * gy),
              (x + w * (gx + 0.115), y + h * (gy - 0.10)),
              (x + w * (gx + 0.020), y + h * (gy - 0.10))], (252, 218, 104))
    # smoke from the camp
    for sx, sy, sw in ((0.62, 0.02, 0.16), (0.74, -0.03, 0.18)):
        ell(x + w * sx, y + h * sy, x + w * (sx + sw), y + h * (sy + 0.24), (92, 84, 74))
    # two attackers as dark figures on the ridge
    for fx in (0.12, 0.20):
        cx_ = x + w * fx
        ell(cx_ - w * 0.014, y + h * 0.30, cx_ + w * 0.014, y + h * 0.38, (56, 46, 34))
        box(cx_ - w * 0.016, y + h * 0.38, w * 0.032, h * 0.12, (56, 46, 34))
        line(cx_ + w * 0.010, y + h * 0.40, cx_ + w * 0.050, y + h * 0.33, (56, 46, 34), 1.6)


def draw_art(kind, x, y, w, h):
    """Draw an illustration clipped to its own box, so nothing bleeds out."""
    global d
    layer = Image.new("RGB", (W, H), PAPER)
    main = d
    d = ImageDraw.Draw(layer)
    ART[kind](x, y, w, h)
    d = main
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rectangle(SX(x, y, x + w, y + h), fill=255)
    img.paste(layer, (0, 0), mask)




def art_ai(x, y, w, h):
    """MI6 warning on AI: a chip with a warning lamp, Union-flag ground."""
    box(x, y, w, h, (36, 40, 66))
    for i in range(3):
        box(x, y + h * (0.80 + i * 0.07), w, h * 0.07,
            (26, 46, 96) if i % 2 == 0 else (250, 248, 243))
    cx, cy = x + w * 0.5, y + h * 0.38
    box(cx - w * 0.17, cy - h * 0.17, w * 0.34, h * 0.34, (74, 66, 132), (168, 152, 246), r=4, width=2)
    for i in range(4):
        line(cx - w * 0.22, cy - h * 0.10 + i * h * 0.07, cx - w * 0.17,
             cy - h * 0.10 + i * h * 0.07, (168, 152, 246), 2)
        line(cx + w * 0.17, cy - h * 0.10 + i * h * 0.07, cx + w * 0.22,
             cy - h * 0.10 + i * h * 0.07, (168, 152, 246), 2)
    text(cx, cy - h * 0.06, "AI", F(SANS_B, 15), (232, 228, 250), anchor="ma")
    poly([(cx + w * 0.26, cy + h * 0.04), (cx + w * 0.36, cy + h * 0.26),
          (cx + w * 0.16, cy + h * 0.26)], (240, 186, 62))
    text(cx + w * 0.26, cy + h * 0.10, "!", F(SANS_B, 11), (40, 32, 20), anchor="ma")


def art_houthi(x, y, w, h):
    """A ballistic missile tracked and broken up over a night city."""
    box(x, y, w, h, (18, 26, 44))
    for sx, sy in ((0.10, 0.14), (0.24, 0.30), (0.86, 0.18), (0.72, 0.34)):
        ell(x + w * sx, y + h * sy, x + w * sx + 1.8, y + h * sy + 1.8, (206, 214, 232))
    for bx, bh in ((0.06, 0.22), (0.16, 0.30), (0.78, 0.26), (0.88, 0.18)):
        box(x + w * bx, y + h * 0.92 - h * bh, w * 0.08, h * bh, (44, 54, 76))
        box(x + w * bx + 2, y + h * 0.92 - h * bh + 4, 2, 2.6, (240, 200, 120))
    box(x, y + h * 0.92, w, h * 0.08, (26, 34, 52))
    # interceptor trail arcing up, and the burst
    pts = [(x + w * 0.20 + i * w * 0.045, y + h * 0.86 - math.sin(i / 8 * math.pi * 0.75) * h * 0.52)
           for i in range(9)]
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], (236, 242, 250), 2)
    bx_, by_ = pts[-1]
    for k in range(8):
        a = math.radians(k * 45 + 20)
        r = h * 0.20
        poly([(bx_, by_), (bx_ + r * math.cos(a - 0.16), by_ + r * math.sin(a - 0.16)),
              (bx_ + r * math.cos(a + 0.16), by_ + r * math.sin(a + 0.16))], (250, 198, 92))


def art_waltz(x, y, w, h):
    """A podium and microphones: the press-secretary announcement."""
    box(x, y, w, h, (226, 222, 212))
    # flag wall
    box(x, y, w, h * 0.34, (26, 46, 96))
    for i in range(4):
        box(x + i * w * 0.25, y + h * 0.08, w * 0.10, h * 0.04, (250, 248, 243))
    box(x, y + h * 0.34, w, h * 0.66, (238, 234, 224))
    # podium
    poly([(x + w * 0.24, y + h * 0.96), (x + w * 0.76, y + h * 0.96),
          (x + w * 0.68, y + h * 0.52), (x + w * 0.32, y + h * 0.52)], (30, 42, 68))
    box(x + w * 0.32, y + h * 0.48, w * 0.36, h * 0.06, (46, 60, 90))
    # seal
    ell(x + w * 0.44, y + h * 0.62, x + w * 0.56, y + h * 0.80, (196, 164, 74))
    # microphones
    for mx in (0.42, 0.50, 0.58):
        line(x + w * mx, y + h * 0.46, x + w * mx, y + h * 0.28, (60, 62, 66), 2)
        ell(x + w * (mx - 0.028), y + h * 0.20, x + w * (mx + 0.028), y + h * 0.30, (52, 54, 58))


def art_bitcoin(x, y, w, h):
    """Bitcoin's fall: a big coin and a red line heading down."""
    box(x, y, w, h, (20, 24, 34))
    # grid
    for i in range(1, 4):
        line(x, y + h * i / 4, x + w, y + h * i / 4, (34, 40, 54), 1)
    cx, cy = x + w * 0.34, y + h * 0.42
    ell(cx - w * 0.20, cy - h * 0.32, cx + w * 0.20, cy + h * 0.32, (238, 160, 44))
    ell(cx - w * 0.16, cy - h * 0.26, cx + w * 0.16, cy + h * 0.26, (250, 196, 96))
    text(cx, cy - h * 0.06, "B", F(SERIF_B, 26), (72, 44, 10), anchor="ma")
    # falling line
    pts = [(x + w * 0.52 + i * w * 0.075, y + h * (0.24 + i * 0.085 + (i % 2) * 0.03))
           for i in range(6)]
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], (222, 78, 68), 3)
    poly([(pts[-1][0], pts[-1][1] - h * 0.09), (pts[-1][0] + w * 0.08, pts[-1][1] + h * 0.02),
          (pts[-1][0] - w * 0.01, pts[-1][1] + h * 0.04)], (222, 78, 68))


def art_hezbollah(x, y, w, h):
    """Protest: a crowd of placards and a blocked road."""
    box(x, y, w, h, (226, 214, 190))
    box(x, y + h * 0.70, w, h * 0.30, (86, 82, 76))
    for i in range(5):
        line(x + w * 0.18, y + h * 0.80, x + w * (0.80 - i * 0.04), y + h * 0.80, (222, 218, 208), 2)
    for i, (fx, fh) in enumerate(((0.14, 0.34), (0.30, 0.42), (0.46, 0.30), (0.62, 0.38), (0.78, 0.32))):
        cx_ = x + w * fx
        line(cx_ + w * 0.02, y + h * 0.70, cx_ + w * 0.03, y + h * (0.70 - fh), (70, 66, 60), 1.6)
        box(cx_ - w * 0.03, y + h * (0.70 - fh - 0.16), w * 0.12, h * 0.14,
            (176, 44, 44) if i % 2 == 0 else (240, 236, 226), (70, 66, 60), width=1)
        ell(cx_ - w * 0.014, y + h * 0.60, cx_ + w * 0.014, y + h * 0.68, (86, 72, 58))


def art_spicejet(x, y, w, h):
    """A grounded airliner, nose down, engines cold."""
    box(x, y, w, h, (176, 200, 216))
    for i in range(3):
        ell(x + w * (0.10 + i * 0.28), y + h * 0.12, x + w * (0.24 + i * 0.28), y + h * 0.24,
            (208, 224, 236))
    box(x, y + h * 0.74, w, h * 0.26, (118, 126, 118))
    # fuselage
    cx, cy = x + w * 0.50, y + h * 0.52
    box(cx - w * 0.30, cy - h * 0.09, w * 0.60, h * 0.18, (250, 250, 248), (70, 78, 86), r=8, width=1.6)
    poly([(cx + w * 0.30, cy - h * 0.09), (cx + w * 0.38, cy - h * 0.03),
          (cx + w * 0.38, cy + h * 0.03), (cx + w * 0.30, cy + h * 0.09)], (250, 250, 248),
         (70, 78, 86), 1.6)
    poly([(cx - w * 0.04, cy + h * 0.08), (cx + w * 0.10, cy + h * 0.08),
          (cx + w * 0.06, cy + h * 0.24), (cx - w * 0.02, cy + h * 0.24)], (222, 66, 60))
    poly([(cx - w * 0.26, cy - h * 0.08), (cx - w * 0.10, cy - h * 0.08),
          (cx - w * 0.14, cy - h * 0.24), (cx - w * 0.24, cy - h * 0.24)], (222, 66, 60))
    for wx in (cx - w * 0.16, cx + w * 0.14):
        ell(wx - w * 0.04, cy + h * 0.06, wx + w * 0.04, cy + h * 0.16, (44, 48, 54))
    for i in range(4):
        box(cx - w * 0.22 + i * w * 0.08, cy - h * 0.05, w * 0.045, h * 0.035, (90, 110, 130))


def art_haiti(x, y, w, h):
    """Port-au-Prince: a container port, troops, the sea."""
    box(x, y, w, h, (150, 196, 210))
    box(x, y + h * 0.58, w, h * 0.42, (26, 78, 96))
    for i in range(3):
        line(x, y + h * (0.66 + i * 0.10), x + w, y + h * (0.66 + i * 0.10), (44, 104, 122), 1.4)
    # cranes
    for cx_ in (0.16, 0.52):
        bx = x + w * cx_
        line(bx, y + h * 0.62, bx, y + h * 0.20, (232, 196, 76), 3)
        line(bx, y + h * 0.22, bx + w * 0.20, y + h * 0.16, (232, 196, 76), 3)
        line(bx + w * 0.18, y + h * 0.17, bx + w * 0.18, y + h * 0.30, (200, 168, 62), 1.6)
    # containers
    for i, col in enumerate(((196, 74, 62), (48, 104, 148), (222, 176, 68), (86, 142, 96))):
        box(x + w * (0.06 + i * 0.13), y + h * 0.66, w * 0.11, h * 0.10, col)
    # two soldiers
    for fx in (0.70, 0.82):
        cx_ = x + w * fx
        ell(cx_ - w * 0.018, y + h * 0.44, cx_ + w * 0.018, y + h * 0.52, (60, 74, 62))
        box(cx_ - w * 0.024, y + h * 0.52, w * 0.048, h * 0.14, (52, 64, 54))


def art_england(x, y, w, h):
    """England's World Cup place: a ball and the St George cross."""
    box(x, y, w, h, (34, 92, 62))
    box(x, y + h * 0.76, w, h * 0.24, (28, 74, 52))
    for i in range(3):
        box(x + w * (0.10 + i * 0.30), y + h * 0.60, w * 0.20, h * 0.16, (44, 104, 72))
    box(x + w * 0.10, y + h * 0.14, w * 0.44, h * 0.30, (250, 248, 243))
    box(x + w * 0.28, y + h * 0.14, w * 0.08, h * 0.30, (196, 54, 54))
    box(x + w * 0.10, y + h * 0.26, w * 0.44, h * 0.06, (196, 54, 54))
    cx, cy = x + w * 0.70, y + h * 0.58
    ell(cx - w * 0.16, cy - h * 0.20, cx + w * 0.16, cy + h * 0.20, (250, 250, 248), (44, 44, 44), 1.6)
    poly([(cx - w * 0.05, cy - h * 0.14), (cx + w * 0.05, cy - h * 0.14),
          (cx + w * 0.06, cy), (cx - w * 0.06, cy)], (40, 40, 40))
    for a in (30, 150, 270):
        rr = math.radians(a)
        line(cx, cy, cx + w * 0.16 * math.cos(rr), cy + h * 0.20 * math.sin(rr), (44, 44, 44), 1.2)



def art_venezuela(x, y, w, h):
    """A church facade and a crowd: the Coromoto Mass turning political."""
    box(x, y, w, h, (232, 222, 204))
    # basilica front with two towers
    box(x + w * 0.16, y + h * 0.06, w * 0.68, h * 0.62, (246, 240, 228), (150, 138, 118), width=1.2)
    for tx in (0.16, 0.72):
        box(x + w * tx, y + h * 0.02, w * 0.12, h * 0.24, (240, 232, 216), (150, 138, 118), width=1)
        poly([(x + w * tx, y + h * 0.02), (x + w * (tx + 0.06), y - h * 0.06),
              (x + w * (tx + 0.12), y + h * 0.02)], (186, 92, 72))
    # door and rose window
    d.pieslice(SX(x + w * 0.42, y + h * 0.36, x + w * 0.58, y + h * 0.68), 180, 360, fill=(126, 84, 58))
    box(x + w * 0.42, y + h * 0.52, w * 0.16, h * 0.16, (126, 84, 58))
    ell(x + w * 0.46, y + h * 0.14, x + w * 0.54, y + h * 0.26, (176, 132, 84))
    # crowd with placards
    box(x, y + h * 0.68, w, h * 0.32, (176, 166, 150))
    for i, fx in enumerate((0.10, 0.24, 0.38, 0.52, 0.66, 0.80)):
        cx_ = x + w * fx
        ell(cx_ - w * 0.020, y + h * 0.66, cx_ + w * 0.020, y + h * 0.74, (92, 74, 58))
        box(cx_ - w * 0.026, y + h * 0.74, w * 0.052, h * 0.26,
            (176, 44, 44) if i % 3 == 0 else (52, 74, 118))
    for fx in (0.18, 0.46, 0.74):
        line(x + w * fx, y + h * 0.66, x + w * fx, y + h * 0.46, (86, 72, 58), 1.4)
        box(x + w * (fx - 0.05), y + h * 0.38, w * 0.10, h * 0.09, (250, 248, 243),
            (86, 72, 58), width=1)



ART = {"gambia": art_gambia, "hormuz": art_hormuz, "fort": art_fort,
       "tunnel": art_tunnel, "ukraine": art_ukraine, "mine": art_mine,
       "ai": art_ai, "houthi": art_houthi, "waltz": art_waltz, "bitcoin": art_bitcoin,
       "hezbollah": art_hezbollah, "spicejet": art_spicejet, "haiti": art_haiti,
       "england": art_england, "venezuela": art_venezuela}

# =========================================================== masthead
d.rectangle(SX(0, 0, 1024, 130), fill=NAVY)
text(M, 15, "THE WORLD IN ONE DAY", F(SANS_B, 10.5), GOLD)
text(1024 - M, 15, "27 STORIES  \u00b7  6 CONTINENTS  \u00b7  ALL 5 DEC 2026  \u00b7  UTC",
     F(SANS_B, 9), (198, 208, 224), anchor="ra")
text(M - 1, 26, "Saturday 5 December 2026", F(SERIF_B, 45), (252, 250, 244))
text(M, 98, fit("Gambia votes  \u00b7  F-16 downed in Hormuz  \u00b7  Fort Hood firing squad  \u00b7  "
                "Ukraine's power cuts  \u00b7  Bitcoin at $42,000  \u00b7  Reko Diq siege",
                F(SERIF, 12.5), INNER), F(SERIF, 12.5), (212, 220, 234))

rule(0, 130, 1024, RED, 2.5)

# =========================================================== the day in UTC
TL_Y = 136
text(M, TL_Y + 5, "THE DAY IN UTC", F(SANS_B, 8.5), RED)
timeline = [
    ("00:50", "Fujian tunnel fire kills 26"),
    ("05:00", "Gambia polls open"),
    ("08:00", "Houthi missile downed at Riyadh"),
    ("13:08", "Hasan strapped in at Fort Hood"),
    ("17:00", "Gambia polls close, count begins"),
    ("19:00", "Fort Hood: death declared"),
]
tx = M + 100
step = ((1024 - M) - tx) / len(timeline)
line(tx - step * 0.5, TL_Y + 13, 1024 - M, TL_Y + 13, RULE, 1)
for i, (t, label) in enumerate(timeline):
    cx = tx + i * step
    ell(cx - 2.4, TL_Y + 10.6, cx + 2.4, TL_Y + 15.4, RED if i in (0, 3) else NAVY)
    text(cx, TL_Y + 1.5, t, F(SANS_B, 8), INK, anchor="ma")
    text(cx, TL_Y + 17, fit(label, F(SANS, 7.2), step - 3), F(SANS, 7.2), MUTED, anchor="ma")
rule(M, TL_Y + 30, 1024 - M, RULE, 1)

# =========================================================== stat strip
text(M, 170, "SATURDAY IN NUMBERS", F(SANS_B, 7.5), RED)
stats = [
    ("1.1m", "Gambians registered to vote"),
    ("26", "killed in Fujian tunnel fire"),
    ("12", "killed by Russian strikes"),
    ("65 yrs", "since last US execution"),
    ("$42k", "Bitcoin, lowest since 2024"),
    ("6 days", "SpiceJet flights suspended"),
]
SW = INNER / 6
for i, (big, small) in enumerate(stats):
    x = M + i * SW
    text(x, 181, big, F(SERIF_B, 23), RED if i % 3 == 0 else NAVY)
    text(x, 209, fit(small, F(SANS, 8.5), SW - 10), F(SANS, 8.5), MUTED)
    if i:
        d.rectangle(SX(x - 8, 181, x - 7.2, 220), fill=RULE)
rule(M, 230, 1024 - M, INK, 2)

# =========================================================== leads
LEAD_Y = 242
LEAD_H = 280
GAP = 16
CW = (INNER - 2 * GAP) / 3

leads = [
    ("1", "THE GAMBIA  \u00b7  ELECTION", "gambia",
     "Gambia counts marbles as Barrow seeks a third term",
     "1.1m voters dropped marbles into drums at 1,773 stations; results were "
     "due on Sunday.",
     "Only the second vote since Jammeh's 2017 exit; a third term would test "
     "the country's term limits.", "IEC \u00b7 AFP"),
    ("2", "STRAIT OF HORMUZ  \u00b7  IRAN WAR", "hormuz",
     "US F-16 goes down in Hormuz; pilot pulled from the sea",
     "The pilot ejected off Oman and was rescued; Iran said US command fired on "
     "its own jet.",
     "A US jet lost over the strait, and the war's two sides tell it differently.",
     "CENTCOM \u00b7 IRNA"),
    ("3", "FORT HOOD  \u00b7  UNITED STATES", "fort",
     "Firing squad executes Fort Hood shooter Nidal Hasan",
     "Thirteen soldiers fired at the Texas base: the first US military execution "
     "since 1961.",
     "The first federal execution in 65 years, 17 years after the 2009 massacre.",
     "US Army \u00b7 AP"),
]

for i, (num, kicker, art, head, body, why, src) in enumerate(leads):
    x = M + i * (CW + GAP)
    accent = RED if i == 0 else NAVY
    box(x, LEAD_Y, 19, 19, accent)
    text(x + 9.5, LEAD_Y + 3.5, num, F(SANS_B, 11), (255, 255, 255), anchor="ma")
    text(x + 24, LEAD_Y + 3, fit(kicker, F(SANS_B, 9.5), CW - 26), F(SANS_B, 9.5), accent)
    draw_art(art, x, LEAD_Y + 22, CW, 92)
    chip = "5 DEC"
    cw_ = tw(chip, F(SANS_B, 7.5)) + 7
    box(x + CW - cw_, LEAD_Y + 22 + 92 - 12, cw_, 11, (250, 248, 243))
    text(x + CW - cw_ + 3.5, LEAD_Y + 22 + 92 - 9.5, chip, F(SANS_B, 7.5), RED)

    hy = LEAD_Y + 120
    hy = para(x, hy, head, F(SERIF_B, 17), CW, 19, INK, 3)
    hy = para(x, hy + 1, body, F(SANS, 9.2), CW, 11, MUTED, 2)
    text(x, hy + 3, "WHY IT MATTERS", F(SANS_B, 7), RED)
    wy = para(x, hy + 12, why, F(SANS, 8.2), CW, 9.4, INK, 2)
    text(x, wy + 4, fit(src, F(SANS_B, 7.2), CW * 0.62), F(SANS_B, 7.2), RED)

# =========================================================== the rest, illustrated
GRID_Y = 486
rule(M, GRID_Y - 8, 1024 - M, INK, 2)
cards = [
    ("4", "CHINA", "Tunnel fire kills 26 in Fujian",
     "A lorry caught fire in the Jikeng tunnel; most of the dead were on a bus.",
     "tunnel", "Xinhua · AP"),
    ("5", "PAKISTAN", "Reko Diq siege leaves eight dead",
     "Gunmen raided Barrick's copper-gold camp; the army said all were killed.",
     "mine", "ISPR · Reuters"),
    ("6", "UKRAINE", "Missiles strike Kyiv and the Kaniv dam",
     "Twelve killed as Russia hit power sites and the Dnipro dam.",
     "ukraine", "Ukrenergo · AFP"),
    ("7", "UK", "MI6 warns AI risk is 'catastrophic'",
     "The spy chief urged crisis hotlines with China on AI and cyber.",
     "ai", "MI6 · BBC"),
    ("8", "SAUDI ARABIA", "Houthi missile at Riyadh intercepted",
     "Air defences downed a ballistic missile aimed at the capital.",
     "houthi", "SPA · Reuters"),
    ("9", "UNITED STATES", "Trump names Mike Waltz press secretary",
     "The UN ambassador moves to the podium in a White House reshuffle.",
     "waltz", "White House · AP"),
    ("10", "MARKETS", "Bitcoin slides to $42,000 in AI scare",
     "Its lowest since 2024, on fears that AI could break the maths behind crypto.",
     "bitcoin", "CoinDesk · Bloomberg"),
    ("11", "INDIA", "SpiceJet grounds all flights for six days",
     "The cash-strapped carrier halts services until 11 December.",
     "spicejet", "DGCA · PTI"),
]
BW = (INNER - 3 * 10) / 4
CARD_H = 152
ACCENT = [RED, NAVY, TEAL, (120, 84, 150), GOLD, (60, 110, 90)]
for i, (num, kicker, head, body, art, src) in enumerate(cards):
    col, row = i % 4, i // 4
    x = M + col * (BW + 10)
    y = GRID_Y + row * (CARD_H + 6)
    accent = ACCENT[i % len(ACCENT)]
    d.rectangle(SX(x, y, x + BW, y + 1.6), fill=accent)
    box(x, y + 5, 15, 15, accent)
    text(x + 7.5, y + 7, num, F(SANS_B, 8.5), (255, 255, 255), anchor="ma")
    text(x + 20, y + 6, fit(kicker, F(SANS_B, 8), BW - 22), F(SANS_B, 8), accent)
    draw_art(art, x, y + 23, BW, 66)
    hy = para(x, y + 92, head, F(SERIF_B, 11), BW, 12, INK, 2)
    by = para(x, hy + 1, body, F(SANS, 7.8), BW, 9, MUTED, 2)
    text(x, y + CARD_H - 11, fit(src, F(SANS_B, 6.8), BW * 0.8), F(SANS_B, 6.8), RED)
    if col:
        d.rectangle(SX(x - 5, y, x - 4.4, y + CARD_H - 4), fill=RULE)

# =========================================================== map + also
MAP_Y = 806
rule(M, MAP_Y - 8, 1024 - M, INK, 2)
MAP_W = 376
MAP_H = 138
box(M, MAP_Y, MAP_W, MAP_H, (238, 234, 224))

try:
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "data", "ne_110m_land.geojson"), "r", encoding="utf-8") as fh:
        land = json.load(fh)
except OSError:
    land = {"features": []}

PAD = 7
LON0, LON1 = -170, 190
LAT0, LAT1 = 76, -48


def project(lon, lat):
    px = M + PAD + (lon - LON0) / (LON1 - LON0) * (MAP_W - 2 * PAD)
    py = MAP_Y + PAD + (LAT0 - lat) / (LAT0 - LAT1) * (MAP_H - 2 * PAD)
    return px, py


def rings(geom):
    t, coords = geom["type"], geom["coordinates"]
    if t == "Polygon":
        return coords
    if t == "MultiPolygon":
        return [r for poly_ in coords for r in poly_]
    return []


def clip_poly(pts):
    """Sutherland-Hodgman clip of a ring to the map's box."""
    x0, y0, x1, y1 = M, MAP_Y, M + MAP_W, MAP_Y + MAP_H

    def cut(pts, inside, cross):
        out = []
        for i, cur in enumerate(pts):
            prev = pts[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(cross(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(cross(prev, cur))
        return out

    def at_x(a, b, x):
        t = (x - a[0]) / (b[0] - a[0]) if b[0] != a[0] else 0
        return (x, a[1] + t * (b[1] - a[1]))

    def at_y(a, b, y):
        t = (y - a[1]) / (b[1] - a[1]) if b[1] != a[1] else 0
        return (a[0] + t * (b[0] - a[0]), y)

    pts = cut(pts, lambda p: p[0] >= x0, lambda a, b: at_x(a, b, x0))
    if not pts:
        return []
    pts = cut(pts, lambda p: p[0] <= x1, lambda a, b: at_x(a, b, x1))
    if not pts:
        return []
    pts = cut(pts, lambda p: p[1] >= y0, lambda a, b: at_y(a, b, y0))
    if not pts:
        return []
    return cut(pts, lambda p: p[1] <= y1, lambda a, b: at_y(a, b, y1))


for feat in land.get("features", []):
    for ring in rings(feat["geometry"]):
        pts = clip_poly([project(lon, lat) for lon, lat in ring])
        if len(pts) > 2:
            poly(pts, (203, 197, 185))

pins = [
    (13.45, -15.4, "Gambia", 1, 4, 2),
    (26.6, 56.3, "Hormuz", 1, 4, 7),
    (26.6, 119.6, "Fujian", 1, 5, -2),
    (29.0, 62.0, "Reko Diq", 1, -10, -18),
    (50.4, 30.5, "Kyiv", 1, 4, -7),
    (31.1, -97.7, "Fort Hood", 1, 4, -7),
    (51.5, -0.1, "London", 0, 0, 0),
    (24.7, 46.7, "Riyadh", 0, 0, 0),
    (25.3, 51.5, "Doha", 0, 0, 0),
    (33.9, 35.5, "Beirut", 0, 0, 0),
    (18.5, -72.3, "Port-au-Prince", 0, 0, 0),
    (44.8, 20.5, "Belgrade", 0, 0, 0),
    (28.6, 77.2, "Delhi", 0, 0, 0),
    (35.7, 139.7, "Tokyo", 0, 0, 0),
]
for lat, lon, name, big, dx, dy in pins:
    px, py = project(lon, lat)
    if not (M <= px <= M + MAP_W and MAP_Y <= py <= MAP_Y + MAP_H):
        continue
    r = 3.4 if big else 2.1
    ell(px - r, py - r, px + r, py + r, RED if big else NAVY, (250, 248, 243), 0.8)
    if big:
        lw = tw(name, F(SANS_B, 7))
        lx, ly = px + dx, py + dy - 3.2
        if lx + lw > M + MAP_W - 3:
            lx = px - 4 - lw
        if lx < M + 2:
            lx = M + 2
        box(lx - 1.5, ly - 1.5, lw + 3, 8.5, (250, 248, 243))
        text(lx, ly, name, F(SANS_B, 7), RED)

text(M, MAP_Y + MAP_H + 3, "WHERE IT HAPPENED", F(SANS_B, 8.5), NAVY)
text(M, MAP_Y + MAP_H + 13, "14 places across six continents; red marks the day's leads.",
     F(SANS, 7.6), MUTED)

# also column: two columns of eight
AX = M + MAP_W + 16
AW = 1024 - M - AX
text(AX, MAP_Y - 1, "ALSO ON SATURDAY 5 DECEMBER  \u00b7  16 MORE", F(SANS_B, 8.5), RED)
also = [
    ("12", "LEBANON", "Hezbollah blocks roads over disarmament"),
    ("13", "HAITI", "Salvadoran troops guard Port-au-Prince sites"),
    ("14", "EUROPE", "England seal a 2027 Women's World Cup place"),
    ("15", "VENEZUELA", "Patron-saint Mass turns political in Guanare"),
    ("16", "US", "Mangione asks judge to cap sentence at 25 years"),
    ("17", "US", "Nvidia admits failed financial controls"),
    ("18", "UK", "Manchester United fans block the team bus"),
    ("19", "SPORT", "Hadjar takes maiden F1 pole in Abu Dhabi"),
    ("20", "SPORT", "Chelsea beat Liverpool 3-0 at Stamford Bridge"),
    ("21", "SERBIA", "Belgrade to halt arms exports to Israel"),
    ("22", "UKRAINE", "Ceasefire lets Zaporizhzhia plant repair"),
    ("23", "FRANCE", "Two die crossing the Channel; toll now three"),
    ("24", "US", "Indiana reports its first measles death"),
    ("25", "GREECE", "Tax site knocked offline by cyberattack"),
    ("26", "US", "Chicago Med actor Marlyne Barrett dies at 48"),
    ("27", "US", "Trump pardons Billie Holiday, 67 years on"),
]
COLW = (AW - 14) / 2
for i, (num, region, t) in enumerate(also):
    col, row = i // 8, i % 8
    ax = AX + col * (COLW + 14)
    ay = MAP_Y + 12 + row * 13.6
    text(ax, ay, num, F(SANS_B, 7.2), MUTED)
    text(ax + 13, ay, region, F(SANS_B, 6.6), NAVY)
    tx0 = ax + 13 + tw(region, F(SANS_B, 6.6)) + 4
    text(tx0, ay - 0.4, fit(t, F(SANS, 7.6), COLW - (tx0 - ax)), F(SANS, 7.6), INK)
    if col:
        d.rectangle(SX(ax - 7, MAP_Y + 10, ax - 6.5, MAP_Y + 10 + 8 * 13.6 - 6), fill=RULE)

# =========================================================== footer
rule(M, 968, 1024 - M, INK, 2)
text(M, 972, fit("DATE CHECK \u2014 NOT 5 DEC, SO LEFT OUT: Cura\u00e7ao jet crash (4 Dec) \u00b7 "
                 "Bilibid holiday pardon (4 Dec) \u00b7 Cherkasy bridge strike (2 Dec) \u00b7 "
                 "Indiana RBTI 6.00% (4 Dec)", F(SANS, 7.4), INNER - 170),
     F(SANS, 7.4), MUTED)
text(1024 - M, 972, "make.fun \u00b7 news-image-20261205", F(SANS_B, 7.4), MUTED, anchor="ra")
text(M, 985, "Compiled from agency reports. Every story shown happened, or was first reported, "
     "on Saturday 5 December 2026 (UTC).", F(SANS, 7.4), MUTED)

img.resize((1024, 1024), Image.LANCZOS).save(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"), optimize=True)
