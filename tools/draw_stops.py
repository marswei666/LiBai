#!/usr/bin/env python3
"""Draws the ink-wash illustration of every stop into the asset catalog.

Usage: python3 tools/draw_stops.py [stop_id ...]     (needs Pillow)
Scenes use a 100 x 100 coordinate space and are shown cropped to a circle.
"""
import json, math, os, random, sys
from multiprocessing import Pool
from PIL import Image, ImageChops, ImageDraw, ImageFilter

S, OUT = 1024, 512
K = S / 100
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../LiBai/Resources/Assets.xcassets")
INK, GREY, BLUE = (32, 35, 42), (105, 110, 116), (70, 98, 112)
GREEN, OCHRE, RED = (84, 118, 96), (176, 130, 74), (190, 62, 44)
PINK, GOLD, PAPER = (222, 120, 130), (236, 178, 60), (246, 239, 222)


def spline(pts, n=24):
    if len(pts) < 3:
        (a, b), (c, d) = pts
        return [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n + 1)]
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p[i][k] + (p[i+1][k] - p[i-1][k]) * t
                       + (2*p[i-1][k] - 5*p[i][k] + 4*p[i+1][k] - p[i+2][k]) * t * t
                       + (3*p[i][k] - p[i-1][k] - 3*p[i+1][k] + p[i+2][k]) * t ** 3) for k in (0, 1)))
    return out + [tuple(pts[-1])]


class Ink:
    def __init__(self, seed):
        self.r = random.Random(seed)
        self.fine, self.mid, self.big = self.noise(3), self.noise(14), self.noise(90)
        self.im = Image.new("RGB", (S, S), PAPER)
        self.lay(self.big.point(lambda v: max(0, v - 128)), OCHRE, 0.25)

    def noise(self, cell):
        n = S // cell + 2
        im = Image.new("L", (n, n))
        im.putdata([self.r.randrange(256) for _ in range(n * n)])
        return im.resize((S, S), Image.BICUBIC)

    def blank(self):
        m = Image.new("L", (S, S), 0)
        return m, ImageDraw.Draw(m)

    def lay(self, mask, color, alpha):
        self.im.paste(Image.new("RGB", (S, S), color), (0, 0), mask.point(lambda v: int(v * alpha)))

    def rough(self, mask, amount=0.5, soft=4):
        """Wobbly paper-soaked edge."""
        m = Image.blend(mask.filter(ImageFilter.GaussianBlur(soft)), self.mid, 0.25 * amount)
        lo, hi = 95, 155
        return m.point(lambda v: max(0, min(255, (v - lo) * 255 // (hi - lo))))

    def pooled(self, mask, depth=0.45):
        """Uneven pigment inside a wash."""
        tone = Image.blend(self.big, self.mid, 0.3).point(lambda v: int(255 * (1 - depth) + v * depth))
        return ImageChops.multiply(mask, tone)

    def wash(self, pts, color, alpha=0.6, curve=True, rim=0.35, amount=0.5):
        m, d = self.blank()
        d.polygon([(x * K, y * K) for x, y in (spline(pts + pts[:1]) if curve else pts)], fill=255)
        m = self.rough(m, amount)
        self.lay(self.pooled(m), color, alpha)
        if rim:
            self.lay(ImageChops.subtract(m, m.filter(ImageFilter.GaussianBlur(9))), color, rim)

    def disc(self, x, y, r, color, alpha=1.0, blur=0, rough=True):
        m, d = self.blank()
        d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=255)
        if blur:
            m = m.filter(ImageFilter.GaussianBlur(blur * K))
        elif rough:
            m = self.rough(m, 0.25, 3)
        self.lay(m, color, alpha)

    def night(self, alpha=0.8, down=75):
        """Indigo sky fading out towards the horizon."""
        fade = Image.new("L", (1, S))
        fade.putdata([int(255 * max(0, 1 - y / K / down) ** 0.6) for y in range(S)])
        self.lay(self.pooled(fade.resize((S, S)), 0.35), (44, 62, 88), alpha)

    def moon(self, x, y, r, half=False):
        self.disc(x, y, r * 1.5, (255, 246, 214), 0.45, blur=r * 0.45)
        m, d = self.blank()
        box = [(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K]
        d.pieslice(box, -60, 120, fill=255) if half else d.ellipse(box, fill=255)
        self.lay(self.rough(m, 0.25, 3), (254, 246, 218), 1)
        for a, b, q in ((0.3, 0.15, 0.35), (0.05, 0.5, 0.2)) if half else ((0.3, 0.2, 0.35), (-0.35, -0.2, 0.28), (-0.1, 0.45, 0.2)):
            self.disc(x + r * a, y + r * b, r * q, (206, 196, 164), 0.4, blur=r * 0.12)

    def stroke(self, pts, w, color=INK, alpha=0.9, taper=(0.25, 0.1), dry=0.0):
        """One brush stroke; taper is the relative width at each end."""
        m, d = self.blank()
        path = spline(pts)
        n = len(path) - 1
        for i, (x, y) in enumerate(path):
            t = i / n
            q = min(1, t / 0.25) * (1 - taper[0]) + taper[0]
            q = min(q, min(1, (1 - t) / 0.45) * (1 - taper[1]) + taper[1])
            r = max(0.12, w / 2 * q) * K
            d.ellipse([x * K - r, y * K - r, x * K + r, y * K + r], fill=255)
            if i:
                d.line([(path[i-1][0] * K, path[i-1][1] * K), (x * K, y * K)], fill=255, width=max(1, int(2 * r)))
        if w > 1.2:
            m = self.rough(m, 0.4, 2)
        if dry:
            m = ImageChops.multiply(m, self.fine.point(lambda v: 255 if v > 255 * dry else 60))
        self.lay(m, color, alpha)

    def mountain(self, ridge, base, color, alpha=0.75, cun=0, line=0.0):
        """Dark at the ridge, dissolving into mist at the base."""
        m, d = self.blank()
        top = min(y for _, y in ridge)
        path = spline(ridge)
        path = [(x, y + self.r.uniform(-0.35, 0.35)) for x, y in path]
        d.polygon([(x * K, y * K) for x, y in path + [(ridge[-1][0], base), (ridge[0][0], base)]], fill=255)
        m = self.rough(m, 0.5, 3)
        fade = Image.new("L", (1, S))
        fade.putdata([int(255 * max(0, min(1, (base - y / K) / (base - top))) ** 0.85) for y in range(S)])
        fade = fade.resize((S, S))
        # Paper first, so ranges behind do not show through.
        self.lay(ImageChops.multiply(m, fade.point(lambda v: min(255, v * 3))), PAPER, 1)
        self.lay(ImageChops.multiply(self.pooled(m), fade), color, alpha)
        for _ in range(cun):
            x, y = path[self.r.randrange(len(path))]
            if y > base - 8:
                continue
            y += self.r.uniform(1, (base - y) * 0.45)
            lean, ln = self.r.uniform(-3, 3), self.r.uniform(4, 10)
            self.stroke([(x, y), (x + lean * 0.4, y + ln / 2), (x + lean, y + ln)], self.r.uniform(0.5, 1.5), INK, 0.35, dry=0.35)
        if line:
            self.stroke(ridge, 1.5, INK, line, dry=0.25)

    def mist(self, x, y, rx, ry, alpha=0.9, color=PAPER):
        m, d = self.blank()
        d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=255)
        self.lay(m.filter(ImageFilter.GaussianBlur(min(rx, ry) * 0.5 * K)), color, alpha)

    def water(self, y0, y1, n=12, x0=8, x1=92, color=BLUE):
        for i in range(n):
            y = y0 + (y1 - y0) * i / max(1, n - 1)
            x, w = self.r.uniform(x0, x1 - 20), self.r.uniform(12, 32)
            self.stroke([(x, y), (x + w * 0.3, y - 0.7), (x + w * 0.65, y + 0.6), (x + w, y)], 0.9, color, 0.5, dry=0.2)

    def boat(self, x, y, s=1.0, sail=True, man=True):
        p = lambda a, b: (x + a * s, y + b * s)
        if sail:
            self.wash([p(-1, -21), p(9, -16), p(10, -4), p(-1, -3)], (250, 244, 228), 1, rim=0)
            self.stroke([p(-1, -21), p(8, -17), p(10, -4)], 0.9 * s, INK, 0.8)
            for k in (-16, -12, -8):
                self.stroke([p(-1, k), p(9, k + 1.5)], 0.55 * s, RED, 0.75)
            self.stroke([p(-1, 1), p(-1, -23)], 1.0 * s, INK, 0.95, taper=(1, 0.6))
        if man:
            self.person(x - 6.5 * s, y + 0.5 * s, 0.55 * s)
        self.wash([p(-14, -2), p(-8, 1), p(6, 1), p(14, -3), p(9, 4), p(-8, 4)], INK, 0.95, rim=0)

    def person(self, x, y, s=1.0, robe=(238, 236, 228)):
        """Li Bai seen from afar: pale robe, black cap, base at (x, y)."""
        p = lambda a, b: (x + a * s, y + b * s)
        body = [p(-2.5, -13), p(2.5, -13), p(5.5, -5), p(7, 0), p(-7, 0), p(-5.5, -5)]
        self.wash(body, robe, 1, rim=0)
        self.stroke([p(-2, -13), p(-5, -6), p(-7.5, 0)], 1.4 * s, INK, 0.9)
        self.stroke([p(2, -13), p(5, -6), p(7.5, 0)], 1.4 * s, INK, 0.9)
        self.stroke([p(0, -12), p(-1.5, -5), p(1, 0)], 0.8 * s, BLUE, 0.7)
        self.disc(*p(0, -16), 3.2 * s, (240, 208, 172), 1)
        self.wash([p(-3.5, -17), p(-2.5, -20.5), p(0, -22.5), p(2.5, -20.5), p(3.5, -17), p(0, -18)], INK, 0.95, rim=0)

    def bird(self, x, y, s):
        self.stroke([(x - 4*s, y - 1.5*s), (x - 1.6*s, y - 1.8*s), (x, y)], 0.9 * s, INK, 0.9)
        self.stroke([(x + 4*s, y - 2*s), (x + 1.6*s, y - 2*s), (x, y)], 0.9 * s, INK, 0.9)

    def roof(self, x, y, w, h, color=INK):
        """Upturned eaves, ridge at y, eaves at y + h."""
        self.wash([(x - w * 0.28, y), (x + w * 0.28, y), (x + w * 0.38, y + h * 0.6), (x + w * 0.56, y + h * 0.75),
                   (x + w * 0.45, y + h), (x - w * 0.45, y + h), (x - w * 0.56, y + h * 0.75), (x - w * 0.38, y + h * 0.6)],
                  color, 0.93, curve=False, rim=0, amount=0.2)
        for sgn in (-1, 1):
            self.stroke([(x + sgn * w * 0.4, y + h * 0.85), (x + sgn * w * 0.52, y + h * 0.75), (x + sgn * w * 0.6, y + h * 0.3)], 1.3, color, 0.95)

    def storey(self, x, y, w, h, posts):
        self.wash([(x - w/2, y), (x + w/2, y), (x + w/2, y + h), (x - w/2, y + h)], (238, 214, 176), 1, curve=False, rim=0, amount=0.1)
        for i in range(posts):
            px = x - w/2 + w * i / (posts - 1)
            self.stroke([(px, y), (px, y + h)], 1.5, RED, 0.95, taper=(1, 1))

    def flower(self, x, y, r, color, petals=5, heart=GOLD, turn=0.0):
        for i in range(petals):
            a = turn + 2 * math.pi * i / petals
            self.disc(x + math.cos(a) * r * 0.62, y + math.sin(a) * r * 0.62, r * 0.5, color, 0.8)
            self.disc(x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85, r * 0.2, (255, 240, 235), 0.45, blur=r * 0.1)
        self.disc(x, y, r * 0.26, heart, 0.95)

    def zoom(self, x, y, size):
        """Keep only a square part of the scene, enlarged to the full canvas."""
        self.im = self.im.crop([int(v * K) for v in (x, y, x + size, y + size)]).resize((S, S), Image.LANCZOS)

    def save(self, asset, size=OUT):
        grain = self.fine.point(lambda v: 238 + v * 17 // 255)
        im = ImageChops.multiply(self.im, Image.merge("RGB", [grain] * 3)).resize((size, size), Image.LANCZOS)
        folder = f"{ASSETS}/{asset}.imageset"
        os.makedirs(folder, exist_ok=True)
        im.save(f"{folder}/{asset}.png", optimize=True)
        with open(f"{folder}/Contents.json", "w") as f:
            json.dump({"images": [{"filename": f"{asset}.png", "idiom": "universal"}],
                       "info": {"author": "xcode", "version": 1}}, f, indent=2)


def suiye(k):  # full moon over a Silk Road town
    k.night()
    k.mountain([(-5, 60), (12, 48), (28, 56), (45, 44), (64, 55), (82, 45), (105, 58)], 78, BLUE, 0.5)
    k.moon(52, 29, 17)
    k.mist(50, 66, 60, 8)
    k.wash([(-5, 80), (25, 71), (55, 76), (80, 70), (105, 78), (105, 105), (-5, 105)], OCHRE, 0.6)
    wall = (150, 108, 66)
    k.wash([(26, 66), (74, 66), (76, 80), (24, 80)], wall, 0.95, curve=False)
    for x in range(27, 74, 5):
        k.wash([(x, 63.5), (x + 2.6, 63.5), (x + 2.6, 67), (x, 67)], wall, 0.95, curve=False, rim=0, amount=0.1)
    for x in (22, 70):
        k.wash([(x, 57), (x + 9, 57), (x + 10, 80), (x - 1, 80)], (128, 88, 54), 1, curve=False)
        k.roof(x + 4.5, 51, 14, 6)
    k.wash([(46, 80), (46, 73), (50, 69.5), (54, 73), (54, 80)], INK, 0.9, rim=0)
    k.stroke([(8, 92), (35, 86), (60, 91), (94, 85)], 1.6, INK, 0.35, dry=0.4)


def emei(k):  # half moon, steep peaks, river
    k.night()
    k.moon(29, 27, 12, half=True)
    k.mountain([(-5, 62), (10, 48), (26, 54), (40, 44), (105, 40)], 80, BLUE, 0.4)
    k.mountain([(28, 76), (40, 50), (47, 40), (54, 18), (61, 14), (67, 30), (75, 34), (84, 26), (105, 52)], 84, INK, 0.85, cun=34, line=0.8)
    k.mist(45, 70, 50, 6)
    k.mountain([(-5, 66), (8, 58), (22, 68), (38, 80)], 88, GREEN, 0.85, cun=8, line=0.5)
    k.water(82, 95, 13)
    k.boat(50, 86, 0.6, sail=False)


def lushan(k):  # a waterfall like the Milky Way
    k.mist(50, 16, 45, 14, 0.4, (150, 120, 170))
    k.mountain([(-5, 24), (10, 12), (24, 18), (36, 14), (41, 30), (42, 84)], 100, INK, 0.9, cun=30, line=0.7)
    k.mountain([(58, 84), (59, 30), (66, 10), (80, 16), (92, 8), (105, 20)], 100, INK, 0.85, cun=30, line=0.7)
    k.wash([(41, 20), (50, 17), (60, 20), (61, 50), (64, 84), (36, 84), (40, 50)], (252, 250, 244), 1, rim=0)
    for _ in range(15):
        x = k.r.uniform(42, 58)
        y = k.r.uniform(19, 40)
        k.stroke([(x, y), (x + k.r.uniform(-1, 1), y + 18), (50 + (x - 50) * 1.35, y + 40)], 0.9, BLUE, 0.5, dry=0.3)
    k.mist(50, 82, 30, 7)
    k.wash([(-5, 90), (30, 86), (60, 88), (105, 85), (105, 105), (-5, 105)], BLUE, 0.45)
    k.water(89, 96, 8)
    k.person(24, 88, 0.75)


def tianmenshan(k):  # two mountains like a gate, one sail by the sun
    k.disc(50, 32, 13, RED, 0.15, blur=6)
    k.disc(50, 32, 8.5, RED, 0.9)
    k.mountain([(28, 60), (42, 52), (58, 54), (72, 60)], 68, BLUE, 0.35)
    k.mountain([(-5, 18), (10, 14), (22, 24), (30, 42), (36, 70)], 86, GREEN, 0.95, cun=24, line=0.9)
    k.mountain([(64, 70), (69, 44), (78, 22), (90, 12), (105, 16)], 86, GREEN, 0.95, cun=24, line=0.9)
    k.mist(50, 72, 55, 4, 0.8)
    k.water(76, 95, 16)
    k.boat(49, 82, 1.0)


def yangzhou(k):  # moonlight through a round window, a bed
    k.wash([(-5, -5), (105, -5), (105, 105), (-5, 105)], BLUE, 0.5, curve=False, rim=0)
    k.disc(50, 38, 29, INK, 0.95)
    k.disc(50, 38, 26.5, (58, 78, 104), 1)
    k.moon(56, 31, 11)
    for a in ([(24, 52), (36, 44), (46, 47)], [(26, 58), (38, 54), (50, 58)]):
        k.stroke(a, 1.2, INK, 0.85)
        for x, y in spline(a, 3)[1:]:
            k.stroke([(x, y), (x + 4, y + 3), (x + 6, y + 8)], 1.7, INK, 0.8)
    k.wash([(38, 73), (72, 73), (84, 105), (22, 105)], (250, 240, 205), 0.6, curve=False, rim=0)
    k.wash([(14, 80), (86, 80), (86, 86), (14, 86)], (120, 72, 44), 1, curve=False)
    for x in (18, 82):
        k.stroke([(x, 84), (x, 97)], 3, (120, 72, 44), 1, taper=(1, 1))
    k.wash([(17, 80), (17, 74), (50, 72.5), (83, 74), (83, 80)], (232, 226, 210), 1)
    k.wash([(18, 75), (20, 69), (33, 69), (35, 75)], RED, 0.85)


def huanghelou(k):  # tiered tower, crane, far sail
    k.mountain([(-5, 58), (20, 48), (45, 56), (105, 50)], 72, BLUE, 0.35)
    k.mountain([(24, 90), (38, 80), (62, 76), (84, 78), (105, 84)], 106, GREEN, 0.95, cun=8, line=0.6)
    for y, w in ((66, 33), (51, 27), (36, 21)):
        k.storey(62, y, w, 11, 5)
        k.roof(62, y - 5, w * 1.35, 6)
    k.roof(62, 22, 22, 9)
    k.stroke([(62, 23), (62, 14)], 1.8, INK, 0.95, taper=(1, 0.3))
    k.water(80, 95, 9, 2, 40)
    k.boat(18, 80, 0.5, man=False)
    white = (253, 251, 245)
    k.wash([(16.12, 36.52), (22.68, 33.24), (30.06, 35.7), (24.32, 38.98)], white, 1)
    k.stroke([(22.68, 34.88), (17.76, 26.68), (9.56, 24.22)], 4, white, 1)
    k.stroke([(9.56, 23.4), (17.76, 25.45), (23.5, 34.06)], 1.5, INK, 0.9)
    k.stroke([(24.32, 34.88), (27.6, 25.86), (34.16, 21.76)], 3.5, white, 1)
    k.stroke([(34.16, 20.94), (27.6, 24.22), (25.14, 34.06)], 1.3, INK, 0.9)
    k.stroke([(29.24, 35.7), (33.34, 33.24), (37.44, 34.06)], 1.3, INK, 0.85)
    k.stroke([(37.44, 34.06), (40.72, 34.88)], 0.8, INK, 0.9)
    k.disc(37, 33.5, 1.2, RED, 1)
    k.stroke([(16.94, 36.52), (11.2, 39.8), (7.1, 40.62)], 0.8, INK, 0.8)


def luoyang(k):  # willow in the spring wind, a flute player
    k.night()
    k.moon(30, 30, 11)
    k.mountain([(-5, 70), (20, 64), (50, 68), (105, 62)], 82, BLUE, 0.35)
    k.stroke([(88, 104), (84, 70), (89, 40), (80, 12), (70, 2)], 7, INK, 0.9, taper=(1, 0.4), dry=0.2)
    k.stroke([(87, 36), (74, 16), (54, 9), (40, 8)], 2.6, INK, 0.85, dry=0.15)
    for i in range(17):
        x = 44 + i * 3
        y = 9 + abs(i - 8) * 0.3
        ln = k.r.uniform(28, 52) * (1 if i > 5 else 0.6)
        a = [(x, y), (x - 3, y + ln * 0.5), (x - 9, y + ln)]
        k.stroke(a, 0.6, GREEN, 0.9)
        for u, v in spline(a, 6)[1:]:
            k.stroke([(u, v), (u - 2.4, v + 3.4)], 1.2, GREEN, 0.85)
    k.wash([(-5, 88), (40, 84), (105, 88), (105, 105), (-5, 105)], GREEN, 0.5)
    k.person(37, 90, 1.7)
    k.stroke([(33, 65), (52, 62)], 1.5, (150, 98, 46), 1, taper=(1, 1))
    k.stroke([(33, 72), (40, 70), (44, 64)], 3.2, (238, 236, 228), 1, taper=(1, 0.7))
    k.stroke([(33, 74), (41, 72), (45, 64.5)], 1.1, INK, 0.85)


def changan(k):  # palace hall and peony
    k.disc(50, 28, 32, GOLD, 0.25, blur=9)
    k.wash([(8, 72), (92, 72), (97, 84), (3, 84)], (205, 194, 172), 1, curve=False)
    k.storey(50, 54, 68, 18, 8)
    k.wash([(44, 58), (56, 58), (56, 72), (44, 72)], (110, 34, 28), 0.95, curve=False, rim=0)
    k.roof(50, 41, 84, 14)
    k.storey(50, 32, 42, 9, 6)
    k.roof(50, 18, 58, 14)
    for x in (34, 66):
        k.stroke([(x, 19), (x + (2 if x > 50 else -2), 14)], 2, GOLD, 1)
    k.mist(50, 87, 60, 5, 0.85)
    for x, y, a in ((14, 88, -1), (44, 93, -1), (48, 90, 1)):
        k.wash([(x, y), (x + 8 * a, y - 7), (x + 15 * a, y - 1), (x + 7 * a, y + 4)], GREEN, 0.95)
    for r, n, c in ((11, 9, (206, 70, 92)), (7.5, 7, (226, 110, 126)), (4.2, 5, (242, 160, 166))):
        k.flower(29, 84, r, c, n, turn=r)
    for r, n, c in ((7.5, 8, (206, 70, 92)), (4.6, 6, (236, 140, 150))):
        k.flower(64, 89, r, c, n, turn=r)


def jingtingshan(k):  # alone, facing the mountain
    k.mountain([(-5, 58), (18, 46), (40, 56), (105, 44)], 76, BLUE, 0.35)
    k.mountain([(20, 74), (34, 50), (46, 38), (56, 18), (66, 14), (76, 32), (88, 40), (105, 60)], 84, INK, 0.8, cun=36, line=0.8)
    k.mist(56, 70, 50, 5)
    k.mist(28, 34, 15, 3, 0.95, (255, 253, 247))
    for x, y, s in ((20, 20, 1.2), (30, 14, 0.95), (37, 21, 0.75), (43, 13, 0.6)):
        k.bird(x, y, s)
    k.wash([(-5, 86), (22, 79), (50, 84), (75, 92), (105, 90), (105, 105), (-5, 105)], GREEN, 0.75)
    k.person(33, 87, 1.35)
    k.stroke([(12, 88), (14, 74), (9, 62), (15, 52)], 2.6, INK, 0.9, dry=0.15)
    for x, y in ((8, 60), (18, 53), (12, 49), (20, 62)):
        for a in range(7):
            t = math.pi * (1 + a / 6)
            k.stroke([(x, y), (x + math.cos(t) * 6, y + math.sin(t) * 4)], 0.9, GREEN, 0.95)


def qiupu(k):  # white hair in a bronze mirror
    k.disc(50, 48, 43, OCHRE, 0.95)
    k.disc(50, 48, 39, (120, 82, 40), 0.9)
    k.disc(50, 48, 37, (226, 220, 200), 1)
    elder(k)


def elder(k):
    white, skin = (253, 252, 248), (238, 204, 168)
    k.wash([(18, 90), (26, 74), (42, 68), (58, 68), (74, 74), (82, 90)], BLUE, 0.95)
    k.stroke([(40, 68), (50, 84), (60, 68)], 3, white, 1, taper=(1, 1))
    k.wash([(31, 44), (34, 26), (50, 19), (66, 26), (69, 44), (68, 62), (32, 62)], white, 1, rim=0)
    k.wash([(36, 42), (39, 32), (50, 29), (61, 32), (64, 42), (61, 56), (50, 62), (39, 56)], skin, 1)
    k.disc(50, 17, 6, white, 1)
    k.stroke([(41, 18.5), (59, 16.5)], 1.4, RED, 1, taper=(1, 0.8))
    for s in (-1, 1):
        k.stroke([(50 + s * 4, 38.5), (50 + s * 8, 36), (50 + s * 13, 40)], 2, white, 1)
        k.stroke([(50 + s * 5, 43.5), (50 + s * 7.5, 42), (50 + s * 10, 43.7)], 1.2, INK, 0.95)
        for i in range(5):
            k.stroke([(50 + s * (3 + i * 3), 26 - i * -1), (50 + s * (12 + i * 1.5), 32 + i * 2), (50 + s * (16 + i), 54 + i * 3)], 0.6, GREY, 0.7)
        k.disc(50 + s * 9, 49, 3, (226, 130, 110), 0.4, blur=1.2)
    k.wash([(39, 52), (50, 54), (61, 52), (60, 68), (50, 86), (40, 68)], white, 1, rim=0)
    k.stroke([(46, 56.5), (50, 58), (54, 56.5)], 1, RED, 0.85)
    for i in range(-4, 5):
        k.stroke([(50 + i * 2.1, 60 - abs(i) * 0.6), (50 + i * 2, 70), (50 + i * 0.7, 83 - abs(i) * 2)], 0.6, GREY, 0.75)
    k.stroke([(50, 45), (51.5, 50), (49.5, 50.5)], 0.8, (150, 100, 70), 0.8)


def taohuatan(k):  # peach blossom over the pool, a boat leaving
    k.mountain([(-5, 50), (22, 38), (48, 50), (75, 40), (105, 52)], 66, BLUE, 0.45)
    k.mist(50, 62, 60, 5)
    k.wash([(-5, 70), (50, 67), (105, 70), (105, 105), (-5, 105)], BLUE, 0.4)
    k.water(72, 95, 14)
    k.boat(33, 82, 1.05, sail=False, man=False)
    k.person(33, 82, 0.85)
    k.wash([(62, 84), (74, 77), (90, 75), (105, 74), (105, 105), (78, 100)], GREEN, 0.95)
    k.person(80, 80, 0.95, (226, 190, 140))
    k.stroke([(76, 69), (71, 64), (70, 58)], 2.2, (226, 190, 140), 1, taper=(1, 0.7))
    k.stroke([(76, 70), (70.5, 65), (69, 58)], 0.8, INK, 0.9)
    k.stroke([(104, 10), (84, 20), (64, 18), (44, 26), (28, 22)], 3.8, INK, 0.92, taper=(1, 0.1), dry=0.15)
    k.stroke([(80, 20), (72, 32), (74, 44)], 2, INK, 0.9)
    k.stroke([(58, 19), (50, 11), (40, 10)], 1.7, INK, 0.9)
    for x, y, r in ((30, 22, 5), (42, 26, 6.5), (54, 20, 5.5), (66, 18, 7), (80, 21, 6), (73, 33, 6), (75, 45, 5), (41, 10, 5.5), (53, 13, 4), (90, 15, 6)):
        k.flower(x, y, r, PINK, turn=x)
    for _ in range(9):
        k.disc(k.r.uniform(15, 88), k.r.uniform(48, 92), 1.1, PINK, 0.85)


def baidicheng(k):  # gibbon above the gorge, a light boat
    k.disc(52, 34, 22, (232, 150, 96), 0.35, blur=9)
    k.mist(48, 30, 20, 3, 0.6, (240, 170, 140))
    k.mountain([(20, 50), (38, 40), (58, 46), (80, 38)], 70, BLUE, 0.4)
    k.mountain([(-5, 34), (8, 38), (20, 52), (30, 78)], 92, INK, 0.85, cun=16, line=0.7)
    k.mountain([(62, 78), (70, 50), (80, 26), (105, 14)], 92, INK, 0.85, cun=22, line=0.7)
    k.water(76, 95, 15)
    k.boat(50, 85, 0.85, sail=False)
    k.stroke([(-4, 12), (20, 9), (44, 14), (66, 9)], 3.4, INK, 0.95, taper=(1, 0.1), dry=0.1)
    for x, y in ((14, 10), (52, 13), (62, 10)):
        for a in (-3, 1, 5):
            k.stroke([(x, y), (x + a, y + 5)], 1.7, GREEN, 0.9)
    gibbon(k)


def gibbon(k):
    fur = (62, 48, 42)
    k.stroke([(33, 12), (31, 21), (35, 30)], 3, fur, 1, taper=(0.8, 0.9))
    k.stroke([(38, 32), (48, 29), (52, 20)], 2.8, fur, 1, taper=(1, 0.7))
    k.wash([(32, 32), (37, 29), (42, 33), (42, 44), (36, 48), (31, 43)], fur, 1)
    k.stroke([(34, 45), (28, 51), (31, 57)], 3, fur, 1, taper=(1, 0.7))
    k.stroke([(39, 45), (44, 51), (41, 58)], 3, fur, 1, taper=(1, 0.7))
    k.disc(37, 25, 6.4, fur, 1)
    k.disc(37.4, 26, 4.4, (236, 208, 176), 1)
    for x in (35.7, 39.2):
        k.disc(x, 25, 0.75, INK, 1, rough=False)
    k.stroke([(35.6, 28), (37.4, 29), (39.2, 28)], 0.7, INK, 0.9)


def dangtu(k):  # dancing with the moon among chrysanthemums
    k.night(0.75)
    k.moon(54, 32, 20)
    k.mountain([(-5, 66), (20, 54), (46, 64), (72, 52), (105, 62)], 82, BLUE, 0.45)
    k.wash([(-5, 86), (30, 78), (62, 80), (105, 87), (105, 105), (-5, 105)], GREEN, 0.65)
    robe = (244, 241, 232)
    for a in ([(47, 53), (36, 46), (24, 52)], [(55, 53), (68, 45), (80, 47)]):
        k.stroke(a, 7, robe, 1, taper=(0.7, 0.8))
        k.stroke([(x, y - 3) for x, y in a], 1.1, INK, 0.85)
        k.stroke([(x, y + 3.4) for x, y in a], 1.1, INK, 0.85)
    k.wash([(46, 49), (56, 49), (60, 66), (68, 81), (38, 82), (43, 66)], robe, 1)
    k.stroke([(46, 50), (43, 66), (37, 82)], 1.6, INK, 0.9)
    k.stroke([(56, 50), (60, 66), (69, 81)], 1.6, INK, 0.9)
    k.stroke([(43, 63), (51, 65), (60, 63)], 2, RED, 0.95, taper=(1, 0.8))
    k.stroke([(51, 66), (49, 74), (52, 81)], 0.9, BLUE, 0.7)
    k.disc(51, 42, 5.8, (240, 208, 172), 1)
    k.wash([(44.8, 41), (46, 35.5), (51, 33.5), (56, 35.5), (57.2, 41), (51, 38)], INK, 0.95, rim=0)
    k.disc(51, 32.5, 2.4, INK, 0.95)
    k.stroke([(49, 46), (51, 51), (50, 55)], 1.8, INK, 0.8)
    k.wash([(76, 25), (77, 16), (81, 13), (86, 17), (87, 27)], INK, 1, rim=0)
    k.stroke([(71, 23), (81, 26.5), (92, 30)], 2.6, INK, 1, taper=(0.5, 0.5))
    k.stroke([(77, 23), (82, 24), (87, 26)], 1.2, RED, 1, taper=(1, 1))
    for y in (18, 24):
        k.stroke([(60, y + 14), (66, y + 12), (71, y + 8)], 0.8, PAPER, 0.8)
    for x, y, r in ((16, 82, 7), (29, 89, 8), (74, 88, 8), (87, 80, 6), (52, 93, 6)):
        k.stroke([(x, y), (x + 1, y + 14)], 1.2, GREEN, 0.95)
        for rr, n in ((r, 14), (r * 0.62, 10)):
            for i in range(n):
                a = 2 * math.pi * i / n + rr
                k.stroke([(x, y), (x + math.cos(a) * rr, y + math.sin(a) * rr)], r * 0.27, GOLD if rr == r else (248, 206, 92), 0.95, taper=(0.4, 0.7))
        k.disc(x, y, r * 0.24, (190, 116, 30), 1)


SCENES = [suiye, emei, lushan, tianmenshan, yangzhou, huanghelou, luoyang, changan,
          jingtingshan, qiupu, taohuatan, baidicheng, dangtu]


def render(name):
    k = Ink(name)
    globals()[name](k)
    k.save(f"stop_{name}")


if __name__ == "__main__":
    names = sys.argv[1:] or [f.__name__ for f in SCENES]
    with Pool(min(6, len(names))) as pool:
        pool.map(render, names)
