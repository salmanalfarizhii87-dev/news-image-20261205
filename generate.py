"""Draw the 5 December 2026 world-news poster (1024x1024 PNG, deterministic).

Every coordinate below is in design units (1024x1024); SX() scales to the
supersampled canvas, so nothing is scaled twice.
"""
import math
from PIL import Image, ImageDraw, ImageFont

S = 2
W = H = 1024 * S

BG = (12, 18, 30)
PANEL = (22, 32, 50)
PANEL_ALT = (18, 27, 43)
INK = (246, 243, 236)
DIM = (148, 160, 180)
AMBER = (242, 178, 60)
RED = (228, 90, 78)
CYAN = (86, 186, 216)
BLUE = (98, 158, 214)
GREEN = (124, 202, 138)
VIOLET = (158, 142, 240)

FONTS = "/usr/share/fonts/truetype/dejavu/"


def font(size, bold=True):
    return ImageFont.truetype(FONTS + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), int(size * S))


def SX(*v):
    return [x * S for x in v]


img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)


def tw(t, f):
    b = d.textbbox((0, 0), t, font=f)
    return (b[2] - b[0]) / S


def fit(t, f, maxw):
    if tw(t, f) <= maxw:
        return t
    while t and tw(t + "\u2026", f) > maxw:
        t = t[:-1]
    return t + "\u2026"


def wrap(t, f, maxw, maxlines=3):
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
        lines[-1] = fit(lines[-1] + "\u2026", f, maxw)
    return lines


def text_at(x, y, t, f, fill, anchor="la"):
    d.text((x * S, y * S), t, font=f, fill=fill, anchor=anchor)


def panel(x, y, w, h, fill=PANEL, r=12):
    d.rounded_rectangle(SX(x, y, x + w, y + h), radius=r * S, fill=fill)


def rect(x, y, w, h, fill):
    d.rectangle(SX(x, y, x + w, y + h), fill=fill)


def ell(x, y, w, h, fill, outline=None, width=0):
    d.ellipse(SX(x, y, x + w, y + h), fill=fill, outline=outline, width=int(width * S))


def poly(pts, fill):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill)


def ell2(x1, y1, x2, y2, fill):
    d.ellipse(SX(x1, y1, x2, y2), fill=fill)


def line(x1, y1, x2, y2, fill, width=1):
    d.line(SX(x1, y1, x2, y2), fill=fill, width=int(width * S))


def rrect(x, y, w, h, fill, r=6, outline=None, width=0):
    d.rounded_rectangle(SX(x, y, x + w, y + h), radius=r * S, fill=fill,
                        outline=outline, width=int(width * S))


M = 40
INNER = 1024 - 2 * M

# ------------------------------------------------------------------ masthead
text_at(M, 28, "THE WORLD IN ONE DAY", font(15), AMBER)
text_at(M, 48, "5 DECEMBER 2026", font(56), INK)
text_at(M, 112, "SATURDAY  \u00b7  WORLD NEWS  \u00b7  ONE IMAGE", font(15, False), DIM)
rect(M, 138, INNER, 3, AMBER)

# ------------------------------------------------------------------ hero
HY, HH = 152, 246
panel(M, HY, INNER, HH, (17, 27, 44), r=14)
# sky and sea bands, clipped inside the panel
rect(M + 2, HY + 2, INNER - 4, 138, (20, 31, 50))
rect(M + 2, HY + 140, INNER - 4, HH - 142, (15, 44, 66))
rect(M + 2, HY + 138, INNER - 4, 3, (44, 86, 112))

# ship silhouettes on the horizon
for bx, bw, bh in ((700, 34, 18), (740, 30, 24), (776, 36, 14)):
    rect(bx, HY + 122 - bh, bw, bh, (34, 74, 98))
poly([(688, HY + 128), (824, HY + 128), (806, HY + 142), (706, HY + 142)], (26, 62, 86))

# sea drone rescue craft
poly([(392, HY + 128), (466, HY + 128), (456, HY + 140), (402, HY + 140)], (48, 96, 122))
rect(418, HY + 118, 16, 10, (48, 96, 122))
rect(424, HY + 110, 4, 8, (86, 140, 168))

# missile trail and burst
for i in range(11):
    t = i / 10
    px, py = 404 + t * 118, HY + 26 + t * 48
    ell(px, py, 4 + t * 3, 4 + t * 3, (214, 156, 84))
ex, ey = 552, HY + 92
for k in range(10):
    a = math.radians(k * 36 + 16)
    r = 30 if k % 2 == 0 else 12
    poly([(ex, ey),
          (ex + r * math.cos(a - 0.2), ey + r * math.sin(a - 0.2)),
          (ex + r * math.cos(a + 0.2), ey + r * math.sin(a + 0.2))], (250, 192, 84))

# F-16, banked, nose left
cx, cy, ang = 268, HY + 74, -13


def rot(px, py):
    a = math.radians(ang)
    return (cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a))


body = [(48, 0), (12, -5), (-14, -6), (-38, -3), (-44, 0), (-38, 3), (-14, 6), (12, 5)]
upper = [(-4, 0), (16, -32), (24, -32), (10, 0)]
lower = [(-4, 0), (16, 32), (24, 32), (10, 0)]
tail_u = [(-34, -3), (-46, -15), (-38, -15), (-28, -3)]
tail_l = [(-34, 3), (-46, 15), (-38, 15), (-28, 3)]
for shape, col in ((upper, (208, 216, 230)), (lower, (176, 186, 202)),
                   (tail_u, (198, 206, 222)), (tail_l, (166, 176, 194)),
                   (body, (234, 238, 246))):
    poly([rot(*p) for p in shape], col)
ell(cx - 12, cy - 4, 14, 8, (54, 76, 106))

# hero caption
rect(M + 2, HY + HH - 92, INNER - 4, 90, (13, 21, 34))
text_at(M + 22, HY + HH - 82, "STRAIT OF HORMUZ  \u00b7  IRAN", font(13), AMBER)
head = wrap("US F-16 downed; pilot rescued at sea", font(30), INNER - 44, 1)[0]
text_at(M + 22, HY + HH - 62, head, font(30), INK)
text_at(M + 22, HY + HH - 24, "Strait of Hormuz \u00b7 US\u2013Iran war widens  \u00b7  Houthi drone downed over Riyadh",
        font(14, False), DIM)

# ------------------------------------------------------------------ cards
GAP = 18
CW = (INNER - 2 * GAP) / 3
CH = 214
CY0 = HY + HH + 18

cards = [
    ("CHINA", RED, "Tunnel fire kills 26", "Jikeng tunnel \u00b7 Fujian", "tunnel"),
    ("PAKISTAN", AMBER, "Gold mine siege", "Reko Diq \u00b7 hostages held", "mine"),
    ("UKRAINE", BLUE, "Missiles kill 12", "Kyiv, Dnipro dam struck", "ukraine"),
    ("UNITED STATES", INK, "Fort Hood execution", "First since 1961 \u00b7 firing squad", "fort"),
    ("WEST AFRICA", GREEN, "Ebola passes 12,500", "6,166 dead \u00b7 Africa CDC", "ebola"),
    ("UNITED KINGDOM", VIOLET, "MI6 warns on AI", "\u2018Catastrophic\u2019 risk warning", "ai"),
]


def icon(kind, x, y, w, h, accent):
    """Flat pictogram drawn inside the box (x, y, w, h)."""
    if kind == "tunnel":
        rrect(x + 4, y + 20, w - 8, h - 20, (28, 40, 60), r=54, outline=(52, 68, 92), width=4)
        rect(x + 24, y + 74, w - 48, h - 74, (15, 23, 36))
        rect(x + w * 0.42, y + 52, 44, 22, (198, 204, 216))
        rect(x + w * 0.42 + 44, y + 58, 20, 16, (178, 186, 200))
        for i, fx in enumerate((x + w * 0.28, x + w * 0.38, x + w * 0.50, x + w * 0.60)):
            fh = 30 + (i % 2) * 12
            poly([(fx, y + 74), (fx + 12, y + 74 - fh), (fx + 24, y + 74)], (240, 152, 62))
            poly([(fx + 7, y + 74), (fx + 12, y + 74 - fh * 0.55), (fx + 17, y + 74)], (252, 214, 122))
        for sx, sy in ((x + w * 0.34, y + 18), (x + w * 0.48, y + 10), (x + w * 0.60, y + 24)):
            ell(sx - 14, sy - 12, 32, 28, (52, 62, 82))

    elif kind == "mine":
        bx, by = x + w / 2, y + 76
        line(bx - 42, by, bx, y + 12, (128, 138, 158), 5)
        line(bx + 42, by, bx, y + 12, (128, 138, 158), 5)
        line(bx - 26, by, bx, y + 36, (128, 138, 158), 3)
        line(bx + 26, by, bx, y + 36, (128, 138, 158), 3)
        line(bx - 36, y + 46, bx + 36, y + 46, (128, 138, 158), 3)
        ell(bx - 10, y + 2, 20, 20, (152, 162, 180))
        ell(bx - 4, y + 8, 8, 8, (34, 46, 66))
        rect(x + 16, by, w - 32, 5, (92, 102, 122))
        for gx, gy in ((bx - 44, by + 8), (bx - 12, by + 8), (bx + 20, by + 8),
                       (bx - 28, by - 10), (bx + 4, by - 10)):
            poly([(gx, gy + 18), (gx + 24, gy + 18), (gx + 28, gy + 6), (gx + 4, gy + 6)], (234, 192, 92))

    elif kind == "ukraine":
        for i, (fx, fw, fh) in enumerate(((0.08, 26, 52), (0.21, 22, 72), (0.34, 30, 44),
                                          (0.52, 24, 62), (0.66, 28, 50), (0.80, 20, 66))):
            fx = x + w * fx
            rect(fx, y + 88 - fh, fw, fh, (44, 58, 82))
            for r in range(3):
                for c in range(2):
                    if (r + c + i) % 2 == 0:
                        rect(fx + 5 + c * 11, y + 88 - fh + 8 + r * 16, 4, 4, (240, 200, 120))
        rect(x + 4, y + 88, w - 8, 6, (32, 44, 64))
        mx, my = x + w * 0.62, y + 18
        poly([(mx, my - 14), (mx + 6, my + 4), (mx + 6, my + 12), (mx, my + 8),
              (mx - 6, my + 12), (mx - 6, my + 4)], (226, 232, 242))
        poly([(mx - 6, my + 9), (mx - 11, my + 17), (mx - 6, my + 15)], (226, 232, 242))
        poly([(mx + 6, my + 9), (mx + 11, my + 17), (mx + 6, my + 15)], (226, 232, 242))
        for i in range(4):
            ell2(mx - 2 + i * 2, my + 16 + i * 5, mx + 4 + i * 2, my + 22 + i * 5, (240, 150, 70))
        dx, dy = x + w * 0.22, y + 26
        line(dx - 16, dy - 9, dx + 16, dy + 9, (182, 192, 208), 3)
        line(dx - 16, dy + 9, dx + 16, dy - 9, (182, 192, 208), 3)
        ell(dx - 6, dy - 5, 12, 10, (210, 218, 230))

    elif kind == "fort":
        rect(x + 6, y + 74, w - 12, 20, (50, 60, 78))
        for i in range(6):
            rect(x + 10 + i * 32, y + 66, 20, 8, (50, 60, 78))
        rx = x + w * 0.46
        line(rx, y + 20, rx + 8, y + 74, (198, 206, 222), 4)
        line(rx, y + 20, rx - 6, y + 34, (198, 206, 222), 3)
        poly([(rx - 15, y + 14), (rx + 11, y + 14), (rx + 15, y + 24), (rx - 19, y + 24)], (154, 164, 182))
        poly([(rx - 6, y + 12), (rx + 4, y + 12), (rx + 4, y + 16), (rx - 6, y + 16)], (58, 70, 92))
        sx, sy, r = x + w - 30, y + 20, 11
        pts = []
        for k in range(10):
            a = math.radians(-90 + k * 36)
            rr = r if k % 2 == 0 else r * 0.44
            pts.append((sx + rr * math.cos(a), sy + rr * math.sin(a)))
        poly(pts, RED)

    elif kind == "ebola":
        cx2, cy2 = x + w / 2 - 10, y + 46
        for k in range(12):
            a = math.radians(k * 30)
            line(cx2 + 26 * math.cos(a), cy2 + 26 * math.sin(a),
                 cx2 + 40 * math.cos(a), cy2 + 40 * math.sin(a), GREEN, 4)
            ell2(cx2 + 38 * math.cos(a) - 4, cy2 + 38 * math.sin(a) - 4,
                 cx2 + 38 * math.cos(a) + 4, cy2 + 38 * math.sin(a) + 4, GREEN)
        ell(cx2 - 26, cy2 - 26, 52, 52, (56, 128, 82))
        ell(cx2 - 15, cy2 - 15, 30, 30, GREEN)
        ell(cx2 - 9, cy2 - 9, 12, 12, (24, 58, 40))
        rect(x + w - 44, y + 74, 14, 30, RED)
        rect(x + w - 52, y + 82, 30, 14, RED)

    elif kind == "ai":
        bx, by = x + w / 2, y + 44
        rrect(bx - 40, by - 30, 80, 60, (50, 46, 90), r=14, outline=VIOLET, width=4)
        ell(bx - 21, by - 10, 14, 14, VIOLET)
        ell(bx + 7, by - 10, 14, 14, VIOLET)
        rect(bx - 15, by + 13, 30, 6, (148, 138, 218))
        line(bx, by - 30, bx, by - 46, VIOLET, 4)
        ell(bx - 5, by - 51, 10, 10, AMBER)
        for off in (-64, -28, 28, 64):
            line(bx + off, by + 30, bx + off, by + 44, (92, 86, 152), 3)
        tx, ty = x + w - 26, y + 82
        poly([(tx, ty - 15), (tx + 14, ty + 9), (tx - 14, ty + 9)], AMBER)
        rect(tx - 2, ty - 5, 4, 8, (30, 26, 20))
        rect(tx - 2, ty + 5, 4, 3, (30, 26, 20))


for i, (place, accent, head, sub, kind) in enumerate(cards):
    col, row = i % 3, i // 3
    x = M + col * (CW + GAP)
    y = CY0 + row * (CH + GAP)
    panel(x, y, CW, CH, PANEL if row == 0 else PANEL_ALT)
    rect(x, y + 10, 5, CH - 20, accent)
    icon(kind, x + 10, y + 6, CW - 20, 92, accent)
    text_at(x + 20, y + 108, place, font(12), accent)
    hl = wrap(head, font(20), CW - 38, 2)
    for j, ln in enumerate(hl):
        text_at(x + 20, y + 128 + j * 24, ln, font(20), INK)
    text_at(x + 20, y + CH - 26, fit(sub, font(12, False), CW - 38), font(12, False), DIM)

# ------------------------------------------------------------------ ticker
TY = CY0 + 2 * CH + GAP + 30
rect(M, TY - 14, INNER, 2, (44, 58, 82))
text_at(M, TY, "ALSO ON 5 DECEMBER", font(12), AMBER)
tick = ("Trump names Mike Waltz press secretary  \u00b7  Lula warns Mercosur partners  \u00b7  "
        "Nvidia admits control failures  \u00b7  Hezbollah vows protests in Beirut")
text_at(M, TY + 20, fit(tick, font(13, False), INNER), font(13, False), DIM)
rect(M, 1000 - 26, INNER, 1, (44, 58, 82))
text_at(M, 1000 - 18, "make.fun \u00b7 news-image-20261205", font(11, False), (96, 108, 128))

img.resize((1024, 1024), Image.LANCZOS).save(
    "/home/kilat/Documents/make.fun/news-image/entry/entry.png", optimize=True)
print("wrote entry.png")
