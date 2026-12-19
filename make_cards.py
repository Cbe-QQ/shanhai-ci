# -*- coding: utf-8 -*-
"""山海祠：按《山海经》原文画的 55 张原型卡。不使用现成插画。"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
CARD_DIR = ROOT / "cards"
ASSETS = Path(r"C:\Users\pto_test\.grok\agent-host-daemon\projects\D-project\assets")
W, H = 744, 1039
ART = (52, 214, W - 40, 688)

INK = (36, 28, 24)
PAPER = (244, 236, 220)
PAPER_DARK = (232, 220, 198)
LIGHT = (255, 250, 242)

COLORS = {
    "金": (186, 138, 52),
    "玉": (86, 140, 112),
    "丹": (176, 64, 48),
    "青": (36, 102, 122),
    "石": (122, 110, 98),
}
XIRANG = (108, 72, 132)
PAIR = {
    "青": ("石", "金"),
    "丹": ("青", "玉"),
    "玉": ("丹", "青"),
    "金": ("石", "丹"),
    "石": ("金", "青"),
}

FONT_KAI = r"C:\Windows\Fonts\STKAITI.TTF"
FONT_HEI = r"C:\Windows\Fonts\msyh.ttc"


def font(size: int, kai: bool = False):
    return ImageFont.truetype(FONT_KAI if kai else FONT_HEI, size)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(c, t):
    if t < 0:
        return tuple(max(0, int(v * (1 + t))) for v in c)
    return tuple(min(255, int(v + (255 - v) * t)) for v in c)


def text_size(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1], box


def draw_center(draw, text, cx, cy, fnt, fill):
    tw, th, box = text_size(draw, text, fnt)
    draw.text((cx - tw / 2 - box[0], cy - th / 2 - box[1]), text, font=fnt, fill=fill)


def ink_on(color):
    lum = 0.25 * color[0] + 0.65 * color[1] + 0.10 * color[2]
    return INK if lum > 165 else LIGHT


class Pen:
    def __init__(self, draw, cx, cy, s, accent):
        self.d = draw
        self.cx = cx
        self.cy = cy
        self.s = s
        self.ink = INK
        self.width = max(3, int(s * 0.045))
        self.pal = {
            "body": accent,
            "dark": shade(accent, -0.38),
            "mid": shade(accent, -0.15),
            "light": mix(accent, LIGHT, 0.62),
            "skin": (236, 204, 170),
            "hair": (42, 32, 28),
            "white": (250, 246, 238),
            "red": (176, 56, 44),
            "gold": (186, 138, 52),
            "water": (48, 116, 138),
            "ink": INK,
            "night": (28, 36, 58),
        }

    def xy(self, x, y):
        return self.cx + x * self.s, self.cy + y * self.s

    def ellipse(self, x0, y0, x1, y1, fill):
        a = self.xy(x0, y0)
        b = self.xy(x1, y1)
        self.d.ellipse([a[0], a[1], b[0], b[1]], fill=self.pal[fill], outline=self.ink, width=self.width)

    def poly(self, pts, fill):
        p = [self.xy(x, y) for x, y in pts]
        self.d.polygon(p, fill=self.pal[fill])
        self.d.line(p + [p[0]], fill=self.ink, width=self.width)

    def line(self, pts, fill="ink", width=1.0):
        p = [self.xy(x, y) for x, y in pts]
        self.d.line(p, fill=self.pal[fill], width=max(2, int(self.width * width)))

    def circle(self, x, y, r, fill):
        self.ellipse(x - r, y - r, x + r, y + r, fill)

    def eye(self, x, y, r=0.055):
        self.circle(x, y, r, "white")
        self.circle(x + r * 0.15, y, r * 0.42, "ink")

    def ground(self):
        self.ellipse(-1.35, 0.55, 1.45, 1.05, "dark")
        self.ellipse(-1.15, 0.62, 1.25, 0.98, "mid")


def waves(p, y=0.85):
    for i, x in enumerate((-1.15, -0.35, 0.45)):
        p.poly([(x, y), (x + 0.42, y - 0.16), (x + 0.84, y), (x + 0.42, y + 0.08)], "water" if i % 2 == 0 else "light")


def flames(p):
    for x in (-0.95, -0.35, 0.35, 0.9):
        p.poly([(x, 0.72), (x + 0.16, 0.28), (x + 0.32, 0.72)], "red")
        p.poly([(x + 0.08, 0.72), (x + 0.16, 0.42), (x + 0.24, 0.72)], "gold")


def cracks(p):
    p.line([(-1.0, 0.78), (-0.55, 0.62), (-0.7, 0.95)], "dark", 0.7)
    p.line([(0.1, 0.7), (0.45, 0.5), (0.3, 0.98)], "dark", 0.7)
    p.line([(0.7, 0.8), (1.05, 0.58)], "dark", 0.7)


def rain(p):
    for x in (-1.0, -0.55, -0.1, 0.35, 0.8):
        p.line([(x, -1.15), (x - 0.12, -0.55)], "water", 0.55)


def stars(p):
    for x, y, r in ((-1.05, -1.05, 0.04), (-0.6, -1.2, 0.03), (0.9, -1.1, 0.045), (1.15, -0.7, 0.03), (0.4, -1.25, 0.025)):
        p.circle(x, y, r, "gold")


def halo(p):
    p.ellipse(-0.95, -1.25, 0.95, 0.35, "light")


def human_face(p, x, y, s=1.0, fangs=False):
    p.ellipse(x - 0.16 * s, y - 0.18 * s, x + 0.16 * s, y + 0.2 * s, "skin")
    p.eye(x - 0.06 * s, y - 0.02 * s, 0.04 * s)
    p.eye(x + 0.06 * s, y - 0.02 * s, 0.04 * s)
    if fangs:
        p.poly([(x - 0.04 * s, y + 0.08 * s), (x - 0.02 * s, y + 0.16 * s), (x, y + 0.08 * s)], "white")
        p.poly([(x, y + 0.08 * s), (x + 0.02 * s, y + 0.16 * s), (x + 0.04 * s, y + 0.08 * s)], "white")
    else:
        p.line([(x - 0.045 * s, y + 0.08 * s), (x + 0.045 * s, y + 0.09 * s)], "ink", 0.6)


def wing(p, side, fill="light"):
    k = 1 if side > 0 else -1
    p.poly([(0.05 * k, -0.15), (0.95 * k, -0.75), (1.15 * k, -0.25), (0.35 * k, 0.15)], fill)


def bird(p, legs=2, beak="gold", feet="dark", crest=False, stones=False, one_wing=False):
    p.ground()
    if not one_wing:
        wing(p, 1)
        wing(p, -1, "mid")
    else:
        wing(p, 1)
    p.ellipse(-0.55, -0.15, 0.5, 0.45, "body")
    p.poly([(0.15, 0.05), (0.95, -0.35), (0.85, 0.25)], "dark")
    p.circle(-0.62, -0.28, 0.28, "body")
    if crest:
        p.poly([(-0.72, -0.5), (-0.55, -0.95), (-0.4, -0.48)], "red")
    p.poly([(-0.92, -0.28), (-1.25, -0.18), (-0.9, -0.12)], beak)
    p.eye(-0.72, -0.32, 0.06)
    if legs == 2:
        for x in (-0.15, 0.18):
            p.line([(x, 0.4), (x, 0.78)], feet, 0.8)
            p.line([(x, 0.78), (x - 0.12, 0.86), (x + 0.12, 0.86)], feet, 0.7)
    else:
        p.line([(0.05, 0.4), (0.05, 0.86)], feet, 1.1)
        p.line([(0.05, 0.86), (-0.16, 0.94), (0.22, 0.94)], feet, 0.8)
    if stones:
        p.poly([(-1.22, -0.22), (-1.42, -0.55), (-1.05, -0.42)], "dark")
        p.circle(-1.35, -0.62, 0.08, "light")
        p.circle(-1.22, -0.7, 0.06, "mid")


def quadruped(p, heads=1, tails=1, horns=0, human=False, claws=False, ears="point", ox=False, white_head=False):
    p.ground()
    p.ellipse(-0.15, -0.22, 1.05, 0.42, "body")
    p.ellipse(-0.55, -0.55, 0.15, 0.15, "light" if white_head else "body")
    if human:
        human_face(p, -0.22, -0.22, 0.85)
    else:
        p.eye(-0.38, -0.28, 0.055)
        if ox:
            p.ellipse(-0.72, -0.18, -0.35, 0.08, "dark")
        else:
            p.poly([(-0.62, -0.22), (-0.95, -0.12), (-0.58, -0.02)], "dark")
    if ears == "point":
        p.poly([(-0.42, -0.5), (-0.55, -0.85), (-0.28, -0.48)], "body")
        p.poly([(-0.1, -0.48), (-0.02, -0.82), (0.08, -0.42)], "body")
    elif ears == "pig":
        p.ellipse(-0.55, -0.48, -0.32, -0.22, "mid")
        p.ellipse(-0.12, -0.5, 0.1, -0.24, "mid")
    for i in range(horns):
        side = -1 if i % 2 == 0 else 1
        rank = i // 2
        p.poly([
            (-0.2 + side * 0.08, -0.5),
            (-0.35 + side * (0.25 + rank * 0.12), -1.05 - rank * 0.05),
            (-0.08 + side * 0.12, -0.48),
        ], "gold")
    for i, x in enumerate((-0.05, 0.28, 0.62, 0.92)):
        p.line([(x, 0.32), (x, 0.78)], "dark", 0.75)
        if claws:
            p.line([(x, 0.78), (x - 0.1, 0.9)], "ink", 0.6)
            p.line([(x, 0.78), (x + 0.08, 0.92)], "ink", 0.6)
        else:
            p.ellipse(x - 0.08, 0.72, x + 0.1, 0.88, "dark")
    for i in range(tails):
        spread = (i - (tails - 1) / 2) * (0.16 if tails > 3 else 0.28)
        p.poly([(0.85, 0.0), (1.45, -0.55 + spread), (1.55, -0.28 + spread), (0.95, 0.16)], "mid" if i % 2 else "body")
    if heads > 1:
        for i in range(heads - 1):
            x = -0.2 + i * 0.22
            p.circle(x, -0.85, 0.12, "light")
            p.eye(x - 0.04, -0.87, 0.03)


def snake(p, legs=0, wings=0, heads=1, red=False):
    p.ground()
    fill = "red" if red else "body"
    if heads > 1:
        p.ellipse(-0.15, 0.05, 1.25, 0.5, fill)
        p.ellipse(-0.85, -0.15, 0.25, 0.4, fill)
        for i in range(heads):
            x = -0.95 + (i % 5) * 0.42
            y = -0.85 if i < 5 else -1.25
            p.line([(x, y + 0.22), (x * 0.3, 0.0)], fill, 0.65)
            p.circle(x, y, 0.13, "skin")
            p.eye(x - 0.04, y - 0.02, 0.035)
        return
    p.poly([(-1.15, -0.05), (-0.2, -0.28), (1.05, -0.08), (1.2, 0.22), (0.2, 0.38), (-0.9, 0.22)], fill)
    p.circle(-1.15, -0.22, 0.26, "skin")
    p.eye(-1.25, -0.26, 0.055)
    p.line([(-1.38, -0.16), (-1.62, -0.1)], "red", 0.55)
    if wings:
        p.poly([(0.05, -0.2), (0.85, -0.85), (0.55, -0.15)], "light")
        p.poly([(-0.35, -0.15), (-1.0, -0.7), (-0.45, 0.0)], "mid")
        if wings == 4:
            p.poly([(0.25, 0.05), (0.95, 0.35), (0.35, 0.32)], "gold")
            p.poly([(-0.15, 0.08), (-0.75, 0.42), (-0.05, 0.32)], "gold")
    for i in range(legs):
        x = -0.7 + i * 0.32
        p.line([(x, 0.28), (x, 0.78)], "dark", 0.85)
        p.line([(x, 0.78), (x - 0.08, 0.88), (x + 0.08, 0.88)], "dark", 0.6)


def girl(p, stage):
    if stage == 3:
        waves(p)
    p.ellipse(-0.1, -1.22, 0.1, -1.0, "hair")
    p.poly([(-0.16, -0.95), (-0.34, -0.45), (-0.12, -0.7)], "hair")
    p.poly([(0.16, -0.95), (0.34, -0.45), (0.12, -0.7)], "hair")
    human_face(p, 0, -0.78, 1.0)
    p.poly([(-0.42, 0.55), (-0.2, -0.55), (0.2, -0.55), (0.42, 0.55)], "body")
    p.poly([(-0.16, -0.55), (0, -0.32), (0.16, -0.55)], "light")
    p.line([(-0.28, -0.1), (-0.5, 0.18)], "dark", 0.7)
    p.line([(0.28, -0.1), (0.5, 0.18)], "dark", 0.7)
    if stage >= 2:
        waves(p, 0.95)


def xingtian(p, stage):
    p.ground()
    p.poly([(-0.38, 0.55), (-0.28, -0.45), (0.28, -0.45), (0.38, 0.55)], "body")
    p.line([(-0.28, -0.15), (-0.72, 0.05)], "dark", 1.1)
    p.line([(0.28, -0.15), (0.75, 0.0)], "dark", 1.1)
    if stage == 1:
        p.circle(0, -0.72, 0.24, "skin")
        p.eye(-0.08, -0.76, 0.045)
        p.eye(0.08, -0.76, 0.045)
        p.poly([(-0.22, -0.92), (0, -1.15), (0.22, -0.92)], "hair")
    else:
        p.line([(-0.12, -0.48), (0.12, -0.48)], "dark", 1.2)
    if stage == 3:
        human_face(p, 0, -0.05, 0.7)
        p.ellipse(-1.05, -0.35, -0.45, 0.25, "gold")
        p.poly([(0.7, -0.55), (1.15, -0.15), (0.78, 0.15), (0.62, -0.2)], "mid")
        p.line([(0.78, -0.7), (0.78, 0.25)], "ink", 0.8)


def sack(p):
    p.ground()
    p.ellipse(-0.7, -0.55, 0.7, 0.55, "gold")
    for i in range(6):
        x = -0.5 + (i % 3) * 0.5
        y = 0.35 if i < 3 else 0.15
        p.line([(x, y), (x, y + 0.4)], "dark", 0.8)
    wing(p, 1, "red")
    wing(p, -1, "red")
    p.poly([(0.15, -0.2), (0.85, 0.15), (0.2, 0.25)], "gold")
    p.poly([(-0.15, -0.15), (-0.8, 0.2), (-0.1, 0.28)], "gold")


def queen(p):
    p.ground()
    p.poly([(-0.55, -1.15), (-0.2, -1.4), (0.05, -1.2), (0.28, -1.42), (0.5, -1.05), (0.18, -0.95), (-0.18, -1.0)], "hair")
    p.poly([(-0.22, -0.95), (-0.48, -0.4), (-0.2, -0.7)], "hair")
    p.poly([(0.22, -0.95), (0.5, -0.35), (0.18, -0.65)], "hair")
    human_face(p, 0, -0.62, 1.05, fangs=True)
    p.poly([(0.0, -1.22), (0.22, -1.22), (0.22, -1.02), (0.0, -1.02)], "gold")
    p.poly([(-0.4, 0.65), (-0.22, -0.38), (0.22, -0.38), (0.4, 0.65)], "body")
    p.poly([(0.18, 0.2), (0.7, 0.55), (1.15, 0.35), (0.85, 0.7), (0.2, 0.45)], "gold")


def many_faces(p):
    p.ground()
    p.ellipse(-0.9, 0.0, 0.75, 0.62, "body")
    for x in (-0.55, -0.2, 0.15, 0.5):
        p.line([(x, 0.5), (x, 0.95)], "dark", 1.0)
    p.poly([(0.55, 0.15), (1.3, -0.2), (0.8, 0.38)], "mid")
    faces = [
        (0.0, -0.15, 0.85),
        (-0.55, -0.35, 0.6),
        (0.55, -0.35, 0.6),
        (-0.3, -0.7, 0.55),
        (0.3, -0.7, 0.55),
        (-0.8, -0.05, 0.5),
        (0.8, -0.05, 0.5),
        (0.0, -0.85, 0.5),
        (0.0, 0.28, 0.5),
    ]
    for x, y, scale in faces:
        human_face(p, x, y, scale)


def dragon(p, wings=True, human=False):
    p.ground()
    if wings:
        wing(p, 1, "light")
        wing(p, -1, "mid")
    p.ellipse(-0.2, -0.1, 1.2, 0.45, "body")
    p.ellipse(-0.95, -0.45, 0.05, 0.25, "body")
    if human:
        human_face(p, -0.55, -0.55, 0.9)
    else:
        p.circle(-1.05, -0.35, 0.28, "body")
        p.eye(-1.18, -0.4, 0.06)
        p.poly([(-1.15, -0.58), (-1.35, -0.95), (-0.95, -0.55)], "gold")
        p.poly([(-0.85, -0.5), (-0.7, -0.9), (-0.6, -0.42)], "gold")
    p.poly([(0.9, 0.1), (1.45, -0.35), (1.2, 0.35)], "mid")


def draw_motif(draw, key, stage, cx, cy, s, accent):
    p = Pen(draw, cx, cy, s, accent)
    if key == "jingwei":
        if stage == 1:
            waves(p)
            girl(p, 1)
        elif stage == 2:
            bird(p, beak="white", feet="red", crest=True)
            p.line([(-0.85, -0.48), (-0.62, -0.42), (-0.5, -0.5)], "gold", 0.5)
        else:
            waves(p)
            bird(p, beak="white", feet="red", crest=True, stones=True)
    elif key == "manman":
        if stage == 3:
            waves(p)
        bird(p, beak="gold", one_wing=stage == 1)
        if stage == 1:
            p.circle(-0.5, -0.2, 0.05, "ink")
        if stage >= 2:
            q = Pen(draw, cx + s * 0.85, cy + s * 0.05, s * 0.72, accent)
            bird(q, beak="gold", one_wing=True)
    elif key == "fuzhu":
        if stage == 3:
            waves(p)
        quadruped(p, horns=4 if stage >= 2 else 0, ears="point")
        if stage == 1:
            p.ellipse(-0.2, -0.35, 0.7, 0.15, "light")
    elif key == "bifang":
        if stage == 3:
            flames(p)
        bird(p, legs=1 if stage >= 2 else 2, beak="white", feet="dark")
        if stage >= 2:
            p.poly([(-0.85, -0.55), (-0.55, -0.4), (-0.7, -0.2)], "red")
    elif key == "feiyi":
        if stage == 3:
            cracks(p)
        snake(p, legs=6 if stage >= 2 else 0, wings=4 if stage == 3 else 0)
    elif key == "gu":
        if stage == 1:
            dragon(p, wings=False, human=True)
            p.ellipse(-0.15, -0.15, 1.15, 0.4, "body")
        else:
            if stage == 3:
                cracks(p)
            bird(p, beak="gold", feet="red")
            p.circle(-0.62, -0.28, 0.28, "light")
            p.eye(-0.72, -0.32, 0.05)
    elif key == "feng":
        bird(p, beak="gold", feet="dark", crest=True)
        if stage >= 2:
            for i, col in enumerate(("red", "gold", "light", "body", "dark")):
                p.poly([(0.2, -0.05 + i * 0.06), (1.15, -0.45 + i * 0.12), (0.95, 0.05 + i * 0.06)], col)
        if stage == 3:
            p.circle(0.15, -0.85, 0.1, "gold")
    elif key == "luan":
        bird(p, beak="gold", feet="dark")
        p.poly([(0.2, 0.05), (1.25, 0.35), (0.85, 0.4)], "gold")
        if stage >= 2:
            p.poly([(0.25, -0.05), (1.2, -0.25), (0.8, 0.12)], "red")
        if stage == 3:
            p.ellipse(-1.2, -1.15, -0.7, -0.85, "light")
            p.ellipse(0.8, -1.2, 1.35, -0.9, "light")
    elif key == "wenyao":
        if stage == 3:
            stars(p)
        p.ground()
        p.ellipse(-0.85, -0.12, 0.95, 0.38, "body")
        p.circle(-0.95, -0.05, 0.22, "light" if stage == 3 else "body")
        p.eye(-1.05, -0.08, 0.045)
        p.poly([(-1.15, -0.02), (-1.4, 0.02), (-1.12, 0.08)], "red" if stage == 3 else "dark")
        p.poly([(0.7, 0.0), (1.2, -0.18), (1.05, 0.22)], "mid")
        if stage >= 2:
            wing(p, 1)
            wing(p, -1, "light")
    elif key == "bo":
        quadruped(p, horns=1 if stage >= 2 else 0, tails=1, claws=stage >= 2)
        p.ellipse(0.55, -0.05, 1.25, 0.28, "ink")
        if stage == 3:
            p.poly([(0.9, 0.15), (1.35, -0.15), (1.15, 0.35)], "gold")
    elif key == "xingtian":
        xingtian(p, stage)
    elif key == "liangqu":
        if stage == 3:
            p.line([(-1.2, -0.2), (-1.2, 0.7)], "ink", 0.6)
            p.line([(1.25, -0.35), (1.25, 0.65)], "ink", 0.6)
        quadruped(p, tails=1, claws=stage >= 2, white_head=stage >= 2, ears="point")
    elif key == "jiuwei":
        quadruped(p, tails=9 if stage >= 2 else 1, ears="point")
        if stage == 3:
            p.poly([(-0.95, -0.05), (-1.15, 0.05), (-0.85, 0.08)], "red")
    elif key == "paoxiao":
        quadruped(p, human=True, claws=stage == 3, horns=0, ears="point", tails=1)
        if stage >= 2:
            p.eye(-0.45, 0.22, 0.04)
            p.eye(0.05, 0.28, 0.04)
        if stage == 3:
            p.poly([(-0.32, -0.05), (-0.26, 0.08), (-0.2, -0.04)], "white")
    elif key == "zhuhuai":
        quadruped(p, horns=4, human=stage == 3, ears="pig" if stage >= 2 else "point", ox=stage < 3, tails=1)
        if stage == 3:
            p.eye(-0.32, -0.22, 0.05)
    elif key == "luwu":
        quadruped(p, human=True, claws=True, tails=9)
    elif key == "yingzhao":
        quadruped(p, human=True, tails=1)
        wing(p, 1)
        wing(p, -1, "light")
        for x in (0.1, 0.4, 0.7):
            p.line([(x, -0.1), (x + 0.15, 0.2)], "dark", 0.45)
    elif key == "kaiming":
        many_faces(p)
    elif key == "kui":
        rain(p)
        halo(p)
        quadruped(p, horns=0, tails=1, ox=True)
        p.line([(-0.05, 0.32), (-0.05, 0.9)], "dark", 1.6)
        p.ellipse(-0.22, 0.82, 0.18, 1.02, "dark")
    elif key == "yayu":
        quadruped(p, human=True, tails=1, ox=False)
        p.ellipse(-0.35, -0.15, 0.85, 0.35, "red")
    elif key == "zhulong":
        p.ground()
        p.circle(1.0, -0.72, 0.16, "gold")
        p.poly([(-0.35, 0.0), (1.25, -0.08), (1.3, 0.32), (-0.2, 0.36)], "red")
        p.line([(-0.85, 0.02), (-0.3, 0.12)], "red", 2.6)
        human_face(p, -1.0, -0.1, 1.0)
    elif key == "xiangliu":
        waves(p)
        snake(p, heads=9)
    elif key == "dijiang":
        sack(p)
    elif key == "xiwangmu":
        queen(p)
    elif key == "yinglong":
        rain(p)
        dragon(p, wings=True, human=False)
    else:
        p.ground()
        p.circle(0, 0, 0.4, "body")


def stone(draw, cx, cy, r, name):
    color = XIRANG if name == "息" else COLORS[name]
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=shade(color, -0.28), outline=INK, width=2)
    draw.ellipse([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3], fill=color)
    draw.arc([cx - r + 5, cy - r + 4, cx + r - 5, cy + r - 6], 205, 250, fill=mix(color, (255, 255, 255), 0.75), width=2)
    draw_center(draw, name, cx, cy + 1, font(max(18, int(r * 0.92)), True), ink_on(color))


def group_width(draw, count, r):
    width = r * 2
    if count > 1:
        tw, _, _ = text_size(draw, f"×{count}", font(22, True))
        width += 8 + tw
    return width


def draw_groups(draw, items, x, y, r, gap=18):
    cursor = x
    count_font = font(22, True)
    for name, count in items:
        stone(draw, cursor + r, y, r, name)
        cursor += r * 2
        if count > 1:
            label = f"×{count}"
            tw, th, box = text_size(draw, label, count_font)
            draw.text((cursor + 8, y - th / 2 - box[1]), label, font=count_font, fill=INK)
            cursor += 8 + tw
        cursor += gap
    return cursor


def groups_width(draw, items, r, gap=18):
    if not items:
        return 0
    total = sum(group_width(draw, count, r) for _, count in items)
    return total + gap * (len(items) - 1)


def grouped(cost):
    order = ["金", "玉", "丹", "青", "石"]
    return [(k, cost[k]) for k in order if cost.get(k)]


def art_file(card):
    stage = card["stage"]
    for suffix in (".jpg", ".png"):
        path = ASSETS / f"{card['key']}_{stage}{suffix}"
        if path.exists():
            return path
    return None


def paste_art(base, card):
    path = art_file(card)
    if path is None:
        return False
    box = (ART[0] + 4, ART[1] + 4, ART[2] - 4, ART[3] - 4)
    width, height = box[2] - box[0], box[3] - box[1]
    art = Image.open(path).convert("RGB")
    fitted = ImageOps.fit(art, (width, height), method=Image.Resampling.LANCZOS)
    mask = Image.new("L", fitted.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, width - 1, height - 1), radius=14, fill=255)
    base.paste(fitted, (box[0], box[1]), mask)
    return True


def make_card(card):
    im = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(im)
    accent = COLORS[card["color"]]
    # paper flecks
    pix = im.load()
    seed = sum(ord(ch) for ch in card["name"])
    for n in range(1800):
        x = (seed * 17 + n * 53) % (W - 40) + 20
        y = (seed * 29 + n * 97) % (H - 40) + 20
        base = pix[x, y]
        pix[x, y] = tuple(max(0, c - 12) for c in base)

    draw.rounded_rectangle([12, 12, W - 12, H - 12], radius=18, outline=INK, width=4)
    draw.rounded_rectangle([22, 22, W - 22, H - 22], radius=14, outline=accent, width=3)
    draw.rectangle([22, 36, 40, ART[3]], fill=accent)

    # points
    draw.ellipse([58, 42, 132, 116], fill=LIGHT, outline=INK, width=3)
    draw_center(draw, str(card["points"]), 95, 79, font(40, True), INK)

    # level seal
    draw.rounded_rectangle([W - 148, 46, W - 46, 112], radius=8, fill=(166, 52, 42))
    draw_center(draw, card["level_name"], W - 97, 79, font(28, True), LIGHT)

    f_small = font(22)
    if card["next_name"]:
        label = f"现形 → {card['next_name']}"
        draw_center(draw, label, W / 2 + 10, 148, f_small, INK)
        need = "需"
        draw.text((58, 172), need, font=f_small, fill=INK)
        draw_groups(draw, grouped(card["evolve"]), 108, 186, 15, gap=12)
    else:
        draw_center(draw, "不再现形", W / 2, 150, f_small, shade(INK, 0.2))

    panel = list(ART)
    if not paste_art(im, card):
        wash = mix(PAPER, accent, 0.16)
        draw.rounded_rectangle(panel, radius=16, fill=wash, outline=INK, width=2)
        draw_motif(draw, card["key"], card["stage"], (ART[0] + ART[2]) / 2, (ART[1] + ART[3]) / 2 + 24, 128, accent)
    else:
        draw.rounded_rectangle(panel, radius=16, outline=INK, width=2)

    draw_footer(draw, card, accent)
    return im


def draw_footer(draw, card, accent):
    name = card["name"]
    name_font = font(46, True)
    name_w, _, _ = text_size(draw, name, name_font)
    name_y = 742
    draw_center(draw, name, W / 2, name_y, name_font, INK)
    gap = 18
    left = W / 2 - name_w / 2 - gap
    right = W / 2 + name_w / 2 + gap
    draw.line([(58, name_y), (left - 8, name_y)], fill=accent, width=2)
    draw.line([(right + 8, name_y), (W - 58, name_y)], fill=accent, width=2)
    for dx in (left, right):
        draw.polygon([(dx, name_y - 4), (dx + 4, name_y), (dx, name_y + 4), (dx - 4, name_y)], fill=accent)

    draw_center(draw, card["feature"], W / 2, 792, font(22), shade(INK, 0.05))
    draw_center(draw, card["source"], W / 2, 826, font(18), shade(INK, 0.4))

    well = [46, 858, W - 46, 1014]
    draw.rounded_rectangle(well, radius=14, fill=mix(PAPER, accent, 0.1), outline=shade(INK, 0.55), width=2)
    split = 498
    draw.line([(split, 876), (split, 996)], fill=shade(accent, -0.15), width=2)

    label = font(18)
    draw.text((66, 872), "祠费", font=label, fill=shade(INK, 0.2))
    costs = grouped(card["cost"])
    if card["xirang"]:
        costs.append(("息", 1))
    cost_w = groups_width(draw, costs, 22, gap=14)
    cost_x = 66 + max(0, (split - 66 - cost_w) / 2)
    draw_groups(draw, costs, cost_x, 952, 22, gap=14)

    draw.text((split + 22, 872), "祭材", font=label, fill=shade(INK, 0.2))
    bonus = [(name, 1) for name in card["bonus"]]
    bonus_w = groups_width(draw, bonus, 26, gap=12)
    bonus_x = split + 18 + max(0, (well[2] - 16 - (split + 18) - bonus_w) / 2)
    draw_groups(draw, bonus, bonus_x, 952, 26, gap=12)


def costs_for(color, stage):
    b, c = PAIR[color]
    if stage == 1:
        return {b: 2, c: 1}, {color: 3}, 0
    if stage == 2:
        return {color: 4, b: 2, c: 1}, {color: 4, b: 1}, 2
    return {color: 6, b: 3, c: 2}, {}, 4


LINES = [
    ("jingwei", "青", "《北次三经》发鸠之山", [("女娃", "炎帝之少女", 3), ("精卫", "文首、白喙、赤足", 2), ("堙海", "衔木石以堙东海", 1)]),
    ("manman", "青", "《西山经》崇吾之山", [("偏凫", "一翼一目，状如凫", 2), ("相得", "相得乃飞", 2), ("蛮蛮", "见则天下大水", 1)]),
    ("fuzhu", "青", "《中次三经》敖岸之山", [("白鹿", "状如白鹿", 2), ("四角", "四角已具", 2), ("夫诸", "见则其邑大水", 1)]),
    ("bifang", "丹", "《西山经》章莪之山", [("鹤形", "状如鹤", 3), ("一足", "一足，赤文青质", 2), ("毕方", "见则其邑有讹火", 1)]),
    ("feiyi", "丹", "《西山经》太华之山", [("华蛇", "太华之蛇", 2), ("六足", "六足已生", 2), ("肥遗", "四翼，见则天下大旱", 1)]),
    ("gu", "丹", "《西山经》钟山", [("钟山鼓", "人面而龙身", 2), ("鵕鸟", "状如鸱，赤足直喙", 2), ("旱鵕", "见则其邑大旱", 1)]),
    ("feng", "玉", "《南山经》丹穴之山", [("丹穴鸡", "状如鸡", 3), ("五采", "五采而文", 2), ("凤皇", "自歌自舞，天下安宁", 1)]),
    ("luan", "玉", "《西山经》女床之山", [("翟鸟", "状如翟", 2), ("五采翟", "五采文", 2), ("鸾鸟", "见则天下安宁", 1)]),
    ("wenyao", "玉", "《西山经》泰器之山", [("鲤鱼", "状如鲤", 2), ("鸟翼", "鱼身而鸟翼", 2), ("文鳐", "白首赤喙，以夜飞", 1)]),
    ("bo", "金", "《西山经》中曲之山", [("白身马", "白身黑尾", 3), ("虎牙", "一角，虎牙爪", 2), ("驳", "可以御兵", 1)]),
    ("xingtian", "金", "《海外西经》", [("刑天", "与帝至此争神", 2), ("断首", "葬之常羊之山", 2), ("干戚", "以乳为目，操干戚以舞", 1)]),
    ("liangqu", "金", "《中次十一经》历石之山", [("狸兽", "状如狸", 2), ("白首", "白首虎爪", 2), ("梁渠", "见则其国有大兵", 1)]),
    ("jiuwei", "石", "《南山经》青丘之山", [("青丘狐", "状如狐，音如婴儿", 3), ("九尾", "九尾已具", 2), ("九尾狐", "能食人，食者不蛊", 1)]),
    ("paoxiao", "石", "《北山经》钩吾之山", [("人面羊", "羊身人面", 2), ("腋目", "其目在腋下", 2), ("狍鸮", "虎齿人爪，是食人", 1)]),
    ("zhuhuai", "石", "《北山经》北岳之山", [("四角牛", "状如牛而四角", 2), ("彘耳", "人目、彘耳", 2), ("诸怀", "其音如鸣雁，是食人", 1)]),
]

SPECIALS = [
    ("luwu", "陆吾", "稀有", "玉", ["玉", "石"], {"玉": 3, "石": 3}, 3, "虎身九尾，人面虎爪", "《西山经》昆仑之丘"),
    ("yingzhao", "英招", "稀有", "金", ["金", "青"], {"金": 3, "青": 3}, 3, "马身人面，虎文鸟翼", "《西山经》槐江之山"),
    ("kaiming", "开明", "稀有", "石", ["石", "金"], {"石": 3, "金": 3}, 3, "类虎九首，皆人面", "《海内西经》"),
    ("kui", "夔", "稀有", "丹", ["丹", "青"], {"丹": 3, "青": 3}, 3, "苍身无角，一足", "《大荒东经》流波山"),
    ("yayu", "窫窳", "稀有", "石", ["石", "丹"], {"石": 3, "丹": 3}, 3, "赤身、人面、马足", "《北山经》少咸之山"),
    ("zhulong", "烛龙", "大神", "丹", ["丹", "玉"], {"丹": 4, "玉": 4}, 5, "视昼瞑夜，身长千里", "《大荒北经》章尾山"),
    ("xiangliu", "相柳", "大神", "青", ["青", "石"], {"青": 4, "石": 4}, 5, "九首，以食于九山", "《海外北经》"),
    ("dijiang", "帝江", "大神", "玉", ["玉", "丹"], {"玉": 4, "丹": 4}, 5, "六足四翼，浑敦无面目", "《西山经》天山"),
    ("xiwangmu", "西王母", "大神", "金", ["金", "石"], {"金": 4, "石": 4}, 4, "豹尾虎齿，蓬发戴胜", "《西山经》玉山"),
    ("yinglong", "应龙", "大神", "青", ["青", "金"], {"青": 4, "金": 4}, 4, "杀蚩尤与夸父", "《大荒东经》"),
]

LEVEL_DIR = {1: "一级", 2: "二级", 3: "三级", "稀有": "稀有", "大神": "大神"}


def build_cards():
    cards = []
    for key, color, source, stages in LINES:
        for index, (name, feature, copies) in enumerate(stages, start=1):
            cost, evolve, points = costs_for(color, index)
            nxt = stages[index][0] if index < 3 else ""
            cards.append({
                "key": key,
                "name": name,
                "level": index,
                "level_name": LEVEL_DIR[index],
                "stage": index,
                "color": color,
                "bonus": [color],
                "cost": cost,
                "evolve": evolve,
                "next_name": nxt,
                "points": points,
                "feature": feature,
                "source": source,
                "copies": copies,
                "xirang": False,
                "folder": LEVEL_DIR[index],
                "order": len(cards) + 1,
            })
    for key, name, level_name, color, bonus, cost, points, feature, source in SPECIALS:
        cards.append({
            "key": key,
            "name": name,
            "level": 0,
            "level_name": level_name,
            "stage": 3,
            "color": color,
            "bonus": bonus,
            "cost": cost,
            "evolve": {},
            "next_name": "",
            "points": points,
            "feature": feature,
            "source": source,
            "copies": 1,
            "xirang": True,
            "folder": level_name,
            "order": len(cards) + 1,
        })
    return cards


def write_index(cards):
    groups = []
    for folder in ("一级", "二级", "三级", "稀有", "大神"):
        items = [c for c in cards if c["folder"] == folder]
        figs = "\n".join(
            f'<figure><img src="cards/{folder}/{i:02d}_{c["name"]}.png" alt="{c["name"]}"><figcaption>{c["name"]}</figcaption></figure>'
            for i, c in enumerate(items, start=1)
        )
        groups.append(f"<section><h2>{folder}</h2><div class='grid'>{figs}</div></section>")
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<meta charset="utf-8">
<title>山海祠卡牌</title>
<style>
body {{ margin: 0; background: #1c1915; color: #f4eadc; font-family: "KaiTi", "STKaiti", serif; }}
h1 {{ padding: 28px 32px 0; font-weight: normal; }}
p {{ padding: 0 32px 8px; color: #cbbfa8; }}
h2 {{ padding: 12px 32px; font-weight: normal; border-top: 1px solid #3a3228; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 18px; padding: 0 32px 36px; }}
figure {{ margin: 0; }}
img {{ width: 100%; border-radius: 8px; background: #f4eadc; }}
figcaption {{ text-align: center; padding-top: 6px; }}
</style>
<h1>山海祠</h1>
<p>55 种，90 张牌。图像按《山海经》的句子新画，不是现成插画。</p>
{''.join(groups)}
</html>
"""
    (ROOT / "index.html").write_text(html, encoding="utf-8")


def main():
    cards = build_cards()
    counters = {}
    manifest = []
    for card in cards:
        folder = CARD_DIR / card["folder"]
        folder.mkdir(parents=True, exist_ok=True)
        counters[card["folder"]] = counters.get(card["folder"], 0) + 1
        n = counters[card["folder"]]
        filename = f"{n:02d}_{card['name']}.png"
        image = make_card(card)
        image.save(folder / filename, "PNG")
        row = dict(card)
        row["file"] = f"cards/{card['folder']}/{filename}"
        manifest.append(row)
        print(row["file"])
    (ROOT / "cards.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    write_index(manifest)
    kinds = len(manifest)
    sheets = sum(c["copies"] for c in manifest)
    print(f"kinds={kinds} sheets={sheets}")


if __name__ == "__main__":
    main()
