#!/usr/bin/env python3
"""Draws the ink-wash picture of every vocabulary word into the asset catalog.

Usage: python3 tools/draw_words.py [word ...]     (needs Pillow)
Function names match the "image" field in journey.json. One bold subject per
picture: they are shown small, and children must recognise them by sight.
"""
import math, sys
from multiprocessing import Pool
from draw_stops import *
import draw_stops as scenes

SKIN, WHITE, HAIR = (244, 212, 178), (253, 251, 245), (38, 36, 42)
BROWN, SKY = (120, 72, 44), (120, 156, 176)


def sky(k, color=SKY, alpha=0.45):
    k.wash([(-9, -9), (109, -9), (109, 109), (-9, 109)], color, alpha, curve=False, rim=0)


def many(k, color, draw, alpha=1.0, rough=False):
    """Draw lots of small marks on one layer. draw gets an ImageDraw."""
    m, d = k.blank()
    draw(d)
    k.lay(k.rough(m, 0.2, 2) if rough else m, color, alpha)


def ring(k, x, y, r, w, color, alpha=1.0, a0=0, a1=360):
    n = 40
    pts = [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    many(k, color, lambda d: [d.line([(a * K, b * K) for a, b in pts], fill=255, width=int(w * K), joint="curve")], alpha, True)


def stars(k, n, region=lambda r: (r.uniform(2, 98), r.uniform(2, 98)), size=(0.3, 0.9)):
    def draw(d):
        for _ in range(n):
            (x, y), q = region(k.r), k.r.uniform(*size)
            d.ellipse([(x - q) * K, (y - q) * K, (x + q) * K, (y + q) * K], fill=k.r.randrange(150, 256))
    many(k, (255, 248, 220), draw)


def child(k, x=50, y=56, r=27, eyes="dot", mouth="smile"):
    """Round face with two hair buns. r is the face radius."""
    p = lambda a, b: (x + a * r, y + b * r)
    for s in (-1, 1):
        k.disc(*p(s * 0.82, -0.88), r * 0.34, HAIR, 1)
        k.stroke([p(s * 0.55, -0.72), p(s * 0.78, -0.58)], r * 0.13, RED, 1, taper=(1, 1))
        k.disc(*p(s * 0.98, 0.12), r * 0.19, SKIN, 1)
    k.disc(*p(0, 0), r * 1.03, HAIR, 1)
    face = [p(-0.9, 0.05), p(-0.72, -0.4), p(0, -0.52), p(0.72, -0.4), p(0.9, 0.05), p(0.75, 0.66), p(0, 1.02), p(-0.75, 0.66)]
    # Even skin tone: a normal wash would let the dark hair show through.
    many(k, SKIN, lambda d: d.polygon([(a * K, b * K) for a, b in spline(face + face[:1])], fill=255), rough=True)
    for s in (-1, 1):
        ex = s * 0.38
        k.disc(*p(s * 0.58, 0.36), r * 0.17, (226, 120, 104), 0.5, blur=r * 0.06)
        if eyes == "dot":
            k.disc(*p(ex, 0.05), r * 0.1, INK, 1)
        elif eyes == "up":
            k.disc(*p(ex, 0.02), r * 0.15, WHITE, 1)
            k.disc(*p(ex + 0.04, -0.04), r * 0.09, INK, 1)
        elif eyes == "happy":
            k.stroke([p(ex - 0.17, 0.1), p(ex, -0.05), p(ex + 0.17, 0.1)], r * 0.09, INK, 1, taper=(0.6, 0.6))
        elif eyes == "closed":
            k.stroke([p(ex - 0.17, 0.02), p(ex, 0.13), p(ex + 0.17, 0.02)], r * 0.09, INK, 1, taper=(0.6, 0.6))
        elif eyes == "sad":
            k.disc(*p(ex, 0.1), r * 0.09, INK, 1)
            k.stroke([p(ex - s * 0.16, -0.24), p(ex, -0.18), p(ex + s * 0.18, -0.06)], r * 0.09, INK, 1, taper=(0.7, 0.5))
    if mouth == "smile":
        k.stroke([p(-0.2, 0.48), p(0, 0.6), p(0.2, 0.48)], r * 0.08, RED, 1, taper=(0.6, 0.6))
    elif mouth == "sad":
        k.stroke([p(-0.2, 0.66), p(0, 0.52), p(0.2, 0.66)], r * 0.08, RED, 1, taper=(0.6, 0.6))
    elif mouth == "open":
        k.disc(*p(0, 0.56), r * 0.17, (150, 40, 36), 1)
    elif mouth == "laugh":
        k.wash([p(-0.36, 0.36), p(0, 0.41), p(0.36, 0.36), p(0.22, 0.7), p(0, 0.8), p(-0.22, 0.7)], (150, 40, 36), 1, rim=0)
        k.stroke([p(-0.25, 0.41), p(0, 0.45), p(0.25, 0.41)], r * 0.09, WHITE, 1, taper=(0.8, 0.8))


# 古朗月行
def moon(k):
    k.night(0.95, 150)
    k.moon(50, 48, 30)
    k.mist(22, 78, 26, 4, 0.6)
    k.mist(76, 70, 24, 3, 0.5)

def plate(k):
    k.mist(52, 58, 44, 40, 0.5, GREY)
    k.disc(50, 50, 41, BLUE, 1)
    k.disc(50, 50, 38.5, WHITE, 1)
    ring(k, 50, 50, 32, 1.4, BLUE, 0.9)
    ring(k, 50, 50, 24, 0.9, BLUE, 0.7)
    for i in range(12):
        a = math.pi * i / 6
        k.disc(50 + 28 * math.cos(a), 50 + 28 * math.sin(a), 1.5, BLUE, 0.9)
    k.flower(50, 50, 13, (70, 110, 150), heart=BLUE)

def mirror(k):
    k.stroke([(50, 70), (50, 97)], 9, BROWN, 1, taper=(1, 0.9))
    k.stroke([(46, 90), (54, 90)], 3, RED, 1, taper=(1, 1))
    k.disc(50, 42, 36, OCHRE, 1)
    k.disc(50, 42, 31, (120, 82, 40), 1)
    k.disc(50, 42, 29, (196, 216, 222), 1)
    k.stroke([(33, 46), (38, 33), (49, 24)], 5, WHITE, 0.95, taper=(0.4, 0.4))
    k.stroke([(42, 52), (48, 43), (57, 36)], 3, WHITE, 0.85, taper=(0.4, 0.4))

def cloud(k):
    sky(k, (84, 132, 164), 0.7)
    for x, y, r in ((24, 58, 15), (40, 45, 19), (60, 42, 21), (77, 57, 16), (50, 53, 20)):
        k.disc(x, y, r, WHITE, 1)
    k.wash([(12, 58), (88, 58), (86, 73), (14, 73)], WHITE, 1, rim=0)
    k.stroke([(12, 73), (50, 74.5), (90, 72)], 1.8, BLUE, 0.8)
    for x, y, r in ((40, 52, 9), (63, 50, 10)):
        k.stroke([(x - r, y + 5), (x - r * 0.6, y - r * 0.7), (x + r * 0.5, y - r * 0.6), (x + r * 0.6, y + 3), (x - 1, y + 4), (x - 1, y - 1)], 1.6, BLUE, 0.8)

# 峨眉山月歌
def mountain(k):
    k.mountain([(-5, 60), (15, 40), (30, 55), (105, 50)], 85, BLUE, 0.5)
    k.mountain([(50, 90), (66, 52), (76, 36), (86, 50), (105, 76)], 98, GREEN, 0.9, cun=14, line=0.8)
    k.mountain([(2, 92), (20, 58), (32, 40), (44, 12), (52, 20), (60, 46), (76, 92)], 104, INK, 0.9, cun=30, line=0.9)
    k.mist(50, 95, 60, 5)

def autumn(k):
    def leaf(cx, cy, r, turn, color):
        pts = []
        for i, ln in enumerate((0.35, 0.8, 0.42, 1, 0.4, 1.08, 0.4, 1, 0.42, 0.8, 0.35)):
            a = turn + math.radians(-90 + (i - 5) * 29)
            pts.append((cx + math.cos(a) * r * ln, cy + math.sin(a) * r * ln))
        k.wash(pts, color, 0.95, curve=False, rim=0.3)
        foot = (cx - math.cos(turn - math.pi / 2) * r * 0.95, cy - math.sin(turn - math.pi / 2) * r * 0.95)
        base = (cx - math.cos(turn - math.pi / 2) * r * 0.2, cy - math.sin(turn - math.pi / 2) * r * 0.2)
        k.stroke([base, foot], r * 0.07, (120, 40, 26), 1, taper=(1, 0.6))
        for i in (1, 3, 5, 7, 9):
            k.stroke([base, ((base[0] + pts[i][0]) / 2, (base[1] + pts[i][1]) / 2), pts[i]], r * 0.045, (120, 40, 26), 0.8)
    leaf(20, 80, 15, -0.7, OCHRE)
    leaf(84, 20, 13, 0.6, GOLD)
    leaf(50, 48, 39, 0.15, (200, 66, 38))

def river(k):
    k.mountain([(-5, 30), (25, 14), (48, 28), (72, 12), (105, 28)], 48, BLUE, 0.6)
    k.wash([(-9, 38), (109, 38), (109, 109), (-9, 109)], GREEN, 0.75, curve=False)
    k.wash([(54, 37), (60, 37), (66, 47), (50, 56), (62, 68), (92, 82), (100, 108), (10, 108), (26, 84), (34, 70), (28, 58), (44, 48)], (228, 236, 234), 1)
    k.wash([(54, 38), (59, 38), (64, 47), (49, 56), (60, 69), (89, 83), (96, 108), (14, 108), (29, 84), (37, 70), (31, 58), (46, 48)], (84, 140, 170), 0.85)
    for y, a, b in ((66, 38, 54), (76, 36, 64), (84, 44, 80), (92, 28, 60), (97, 55, 88)):
        k.stroke([(a, y), ((a + b) / 2, y - 2), (b, y)], 1.4, WHITE, 0.85)

def night(k):
    k.night(1, 190)
    stars(k, 70, lambda r: (r.uniform(2, 98), r.uniform(2, 58)))
    def crescent(d):
        d.ellipse([60 * K, 10 * K, 86 * K, 36 * K], fill=255)
        d.ellipse([54 * K, 6 * K, 78 * K, 30 * K], fill=0)
    many(k, (254, 246, 218), crescent, rough=True)
    k.wash([(-9, 84), (50, 79), (109, 84), (109, 109), (-9, 109)], (26, 32, 46), 1)
    for x, y, w in ((26, 62, 32), (68, 67, 38)):
        k.wash([(x - w / 2, y + 7), (x + w / 2, y + 7), (x + w / 2, y + 25), (x - w / 2, y + 25)], (52, 48, 54), 1, curve=False)
        k.wash([(x - 6, y + 11), (x + 6, y + 11), (x + 6, y + 21), (x - 6, y + 21)], GOLD, 1, curve=False, rim=0, amount=0.1)
        k.stroke([(x, y + 11), (x, y + 21)], 1, INK, 1, taper=(1, 1))
        k.roof(x, y - 4, w * 1.1, 12, (22, 24, 32))

# 望庐山瀑布
def sun(k):
    k.disc(50, 50, 40, (240, 160, 70), 0.4, blur=8)
    for i in range(12):
        a = math.pi * i / 6
        c, s = math.cos(a), math.sin(a)
        k.stroke([(50 + 31 * c, 50 + 31 * s), (50 + (45 if i % 2 else 41) * c, 50 + (45 if i % 2 else 41) * s)], 5, (226, 120, 50), 0.95, taper=(1, 0.2))
    k.disc(50, 50, 26, RED, 0.95)

def mist(k):
    bronze = (96, 78, 58)
    for a in ([(50, 58), (40, 46), (54, 34), (42, 20), (50, 4)], [(54, 58), (64, 46), (58, 34), (72, 22), (66, 8)], [(46, 58), (32, 50), (34, 36), (22, 26)]):
        k.stroke(a, 5.5, GREY, 0.5, taper=(0.5, 0.2))
        k.stroke(a, 2, WHITE, 0.6)
    for x in (34, 66):
        k.stroke([(x, 80), (x + (x - 50) * 0.2, 96)], 6, bronze, 1, taper=(1, 0.6))
    k.wash([(24, 64), (76, 64), (74, 78), (62, 86), (38, 86), (26, 78)], bronze, 1)
    k.stroke([(20, 64), (80, 64)], 5, (70, 56, 42), 1, taper=(0.9, 0.9))
    k.stroke([(30, 74), (50, 77), (70, 74)], 1.8, GOLD, 0.9)

def waterfall(k):
    scenes.lushan(k)
    k.zoom(19, 8, 62)

def milkyway(k):
    k.night(1, 260)
    for i in range(9):
        t = i / 8
        k.mist(8 + 84 * t, 86 - 72 * t + 6 * math.sin(i), 17, 11, 0.38, (196, 190, 226))
        k.mist(8 + 84 * t, 86 - 72 * t, 9, 5, 0.4, (255, 240, 226))
    def band(r):
        t = r.random()
        return 100 * t + r.gauss(0, 7), 92 - 84 * t + r.gauss(0, 7)
    stars(k, 340, band)
    stars(k, 60)
    stars(k, 16, size=(1, 1.7))

# 望天门山
def _gate(k):
    k.wash([(10, 26), (90, 26), (90, 94), (10, 94)], (92, 52, 38), 1, curve=False)
    k.roof(50, 6, 88, 20)

def door(k):
    _gate(k)
    for x0, x1 in ((18, 49), (51, 82)):
        k.wash([(x0, 32), (x1, 32), (x1, 92), (x0, 92)], RED, 1, curve=False)
        many(k, GOLD, lambda d: [d.ellipse([(x - 1.6) * K, (y - 1.6) * K, (x + 1.6) * K, (y + 1.6) * K], fill=255)
                                 for x in (x0 + 6, x0 + 15.5, x0 + 25) for y in (39, 48, 76, 85)])
    for x in (43, 57):
        k.disc(x, 60, 2.6, GOLD, 1)
        ring(k, x, 64, 4, 1.4, GOLD)

def open(k):
    _gate(k)
    k.wash([(18, 32), (82, 32), (82, 92), (18, 92)], (252, 234, 180), 1, curve=False, rim=0)
    k.disc(50, 48, 9, (240, 160, 70), 0.95)
    k.wash([(18, 68), (36, 60), (54, 66), (70, 59), (82, 66), (82, 92), (18, 92)], GREEN, 0.9)
    k.wash([(48, 66), (53, 66), (66, 92), (34, 92)], (246, 232, 200), 1)
    for a, b in ((8, 27), (92, 73)):
        k.wash([(a, 24), (b, 33), (b, 91), (a, 101)], RED, 1, curve=False)
        k.disc(b + (-4 if a < 50 else 4), 62, 2.2, GOLD, 1)

def east(k):
    k.disc(50, 50, 42, BROWN, 1)
    k.disc(50, 50, 38, (250, 240, 212), 1)
    for i in range(16):
        a = math.pi * i / 8
        q = 30 if i % 4 == 0 else 34
        k.stroke([(50 + q * math.cos(a), 50 + q * math.sin(a)), (50 + 37 * math.cos(a), 50 + 37 * math.sin(a))], 2.2 if i % 4 == 0 else 1.1, INK, 0.9, taper=(1, 1))
    k.wash([(50, 43), (50, 57), (18, 50)], GREY, 1, curve=False)
    k.wash([(50, 41), (50, 59), (86, 50)], RED, 1, curve=False)
    k.disc(50, 50, 4.5, GOLD, 1)

def _peach(k, x, y, r):
    k.wash([(x - 1.0 * r, y - 0.1 * r), (x - 0.6 * r, y - 0.8 * r), (x, y - 0.72 * r), (x + 0.6 * r, y - 0.8 * r), (x + r, y - 0.1 * r), (x + 0.6 * r, y + 0.7 * r), (x, y + 1.05 * r), (x - 0.6 * r, y + 0.7 * r)], (244, 176, 140), 1)
    k.disc(x, y + 0.55 * r, 0.5 * r, (224, 84, 92), 0.6, blur=r * 0.22)
    k.stroke([(x, y - 0.7 * r), (x - 0.22 * r, y), (x, y + 0.9 * r)], r * 0.07, (190, 70, 70), 0.8)
    for s in (-1, 1):
        k.wash([(x, y - 0.75 * r), (x + s * 0.45 * r, y - 1.2 * r), (x + s * 1.0 * r, y - 1.0 * r), (x + s * 0.5 * r, y - 0.7 * r)], GREEN, 1)

def two(k):
    _peach(k, 29, 54, 21)
    _peach(k, 72, 54, 21)

# 静夜思
def bed(k):
    for x in (10, 90):
        k.stroke([(x, 26 if x < 50 else 44), (x, 90)], 6, BROWN, 1, taper=(1, 1))
    k.wash([(10, 30), (24, 30), (24, 66), (10, 66)], (150, 96, 60), 1, curve=False)
    k.wash([(8, 64), (92, 64), (92, 76), (8, 76)], BROWN, 1, curve=False)
    k.wash([(12, 66), (12, 55), (50, 53), (88, 55), (88, 66)], WHITE, 1)
    k.wash([(16, 56), (18, 45), (34, 44), (37, 55)], GOLD, 0.95)
    k.wash([(38, 67), (39, 50), (62, 46), (87, 51), (89, 72), (62, 73)], (84, 122, 150), 1)
    k.stroke([(41, 58), (62, 54), (87, 59)], 2, WHITE, 0.8)

def frost(k):
    sky(k, (76, 118, 150), 0.8)
    for i in range(6):
        a = math.pi * i / 3 + math.pi / 6
        c, s = math.cos(a), math.sin(a)
        k.stroke([(50, 50), (50 + 41 * c, 50 + 41 * s)], 4, WHITE, 1, taper=(1, 0.7))
        for q, ln in ((16, 9), (28, 11)):
            for t in (-1, 1):
                b = a + t * math.pi / 3
                x, y = 50 + q * c, 50 + q * s
                k.stroke([(x, y), (x + ln * math.cos(b), y + ln * math.sin(b))], 3, WHITE, 1, taper=(1, 0.7))
    stars(k, 22, size=(0.6, 1.4))

def head(k):
    child(k, 50, 55, 34)

def hometown(k):
    k.mountain([(-5, 44), (24, 26), (50, 42), (80, 24), (105, 42)], 66, BLUE, 0.5)
    k.wash([(-9, 70), (50, 62), (109, 70), (109, 109), (-9, 109)], GREEN, 0.8)
    k.stroke([(62, 32), (68, 22), (62, 12), (70, 3)], 4, GREY, 0.55)
    k.wash([(24, 52), (72, 52), (72, 80), (24, 80)], (246, 228, 190), 1, curve=False)
    k.wash([(43, 60), (54, 60), (54, 80), (43, 80)], RED, 1, curve=False)
    for x in (30, 60):
        k.wash([(x, 60), (x + 8, 60), (x + 8, 69), (x, 69)], BROWN, 0.95, curve=False, rim=0)
    k.roof(48, 34, 62, 20)
    k.wash([(44, 80), (53, 80), (66, 109), (34, 109)], (240, 222, 180), 1)
    k.stroke([(88, 86), (87, 62)], 4, BROWN, 1, taper=(1, 0.7))
    for x, y in ((81, 54), (92, 56), (86, 45)):
        k.disc(x, y, 9, GREEN, 1)
    for x, y in ((80, 56), (90, 50), (85, 42), (93, 60)):
        k.flower(x, y, 3.4, PINK)

# 黄鹤楼
def tower(k):
    k.mist(50, 88, 50, 7, 0.9, GREEN)
    for y, w in ((74, 52), (54, 42), (34, 32)):
        k.storey(50, y, w, 15, 5)
        k.roof(50, y - 7, w * 1.35, 9)
    k.roof(50, 12, 34, 14)
    k.stroke([(50, 14), (50, 3)], 2.6, INK, 1, taper=(1, 0.3))
    k.wash([(16, 89), (84, 89), (88, 96), (12, 96)], GREY, 1, curve=False)

def march(k):
    k.wash([(17, 20), (83, 20), (83, 92), (17, 92)], WHITE, 1, curve=False, rim=0.5)
    k.wash([(17, 16), (83, 16), (83, 34), (17, 34)], RED, 1, curve=False)
    for x in (32, 50, 68):
        k.stroke([(x, 9), (x, 23)], 3.4, INK, 1, taper=(1, 1))
    k.stroke([(23, 84), (44, 74), (60, 60), (76, 42)], 2.6, BROWN, 1)
    for x, y in ((36, 74), (52, 60), (66, 47)):
        k.flower(x, y, 11.5, PINK, turn=x)

def yellow(k):
    y = (242, 190, 44)
    for i, a in enumerate(([(12, 24), (50, 20), (90, 26)], [(9, 41), (50, 37), (92, 42)], [(12, 58), (50, 55), (91, 58)], [(10, 75), (48, 73), (86, 76)])):
        k.stroke(a, 23, y, 0.95, taper=(0.8, 0.6), dry=0.06 * i)

def far(k):
    k.disc(54, 26, 6, RED, 0.8)
    k.mountain([(28, 40), (42, 31), (54, 36), (64, 30), (80, 40)], 46, BLUE, 0.75)
    k.wash([(-9, 42), (109, 42), (109, 109), (-9, 109)], GREEN, 0.6, curve=False)
    k.wash([(51, 43), (53, 43), (57, 52), (50, 62), (64, 76), (90, 108), (18, 108), (40, 78), (37, 62), (49, 52)], (246, 230, 190), 1)
    for x, h in ((8, 34), (92, 34), (24, 18), (76, 18), (36, 9), (67, 9)):
        y = 44 + h * 1.15
        k.stroke([(x, y), (x, y - h * 0.6)], h * 0.13, BROWN, 1, taper=(1, 0.7))
        k.disc(x, y - h * 0.75, h * 0.33, GREEN, 1)
    k.person(51.5, 51, 0.3)

# 春夜洛城闻笛
def spring(k):
    k.disc(76, 22, 10, (240, 160, 70), 0.85)
    k.wash([(-9, 84), (28, 76), (72, 76), (109, 84), (109, 109), (-9, 109)], BROWN, 0.85)
    k.stroke([(50, 82), (48, 64), (51, 46)], 4.5, (96, 148, 74), 1, taper=(1, 0.8))
    k.wash([(51, 50), (36, 46), (20, 32), (16, 20), (34, 22), (48, 34)], (110, 162, 80), 1)
    k.wash([(51, 48), (60, 32), (74, 27), (88, 30), (80, 44), (66, 51)], (110, 162, 80), 1)
    k.stroke([(50, 48), (34, 34), (20, 23)], 1.4, GREEN, 1)
    k.stroke([(52, 47), (66, 38), (84, 31)], 1.4, GREEN, 1)
    for x in (18, 80):
        k.stroke([(x, 86), (x, 76)], 1.6, GREEN, 1, taper=(1, 1))
        k.flower(x, 72, 6.5, PINK)

def fly(k):
    sky(k, SKY, 0.6)
    k.wash([(34, 56), (48, 49), (66, 51), (72, 57), (56, 64), (42, 62)], WHITE, 1)
    k.wash([(46, 54), (36, 34), (14, 20), (26, 16), (48, 26), (60, 50)], WHITE, 1)
    k.wash([(54, 53), (62, 32), (84, 15), (88, 24), (76, 42), (66, 55)], WHITE, 1)
    for a in ([(13, 20), (26, 26), (38, 38)], [(17, 27), (29, 34), (40, 45)], [(87, 17), (80, 32), (70, 44)], [(88, 25), (81, 38), (71, 50)]):
        k.stroke(a, 3.2, INK, 0.95)
    k.stroke([(68, 55), (78, 50), (88, 54)], 4.2, WHITE, 1, taper=(1, 0.8))
    k.stroke([(70, 57), (79, 52.5), (87, 56)], 1.8, INK, 0.9)
    k.disc(89, 53.5, 3.2, WHITE, 1)
    k.disc(89.5, 51.5, 1.9, RED, 1)
    k.stroke([(91, 54), (99, 56)], 1.7, INK, 1, taper=(1, 0.3))
    k.stroke([(38, 59), (22, 66), (6, 69)], 1.6, INK, 0.9)
    k.stroke([(40, 61), (24, 70), (9, 74)], 1.6, INK, 0.9)

def willow(k):
    k.wash([(-9, 90), (50, 85), (109, 90), (109, 109), (-9, 109)], GREEN, 0.6)
    k.stroke([(54, 98), (50, 66), (55, 40), (50, 16)], 11, BROWN, 1, taper=(1, 0.5), dry=0.12)
    k.stroke([(53, 34), (34, 14), (16, 16)], 4, BROWN, 1)
    k.stroke([(52, 32), (70, 12), (88, 16)], 4, BROWN, 1)
    for i in range(17):
        x = 8 + i * 5.2
        y = 12 + abs(i - 8) * 0.9
        ln = k.r.uniform(48, 66) * (0.62 if 6 <= i <= 10 else 1)
        a = [(x, y), (x - 2, y + ln / 2), (x - 6, y + ln)]
        k.stroke(a, 1.1, GREEN, 1)
        for u, v in spline(a, 5)[1:]:
            k.stroke([(u, v), (u - 3, v + 5)], 2.2, (96, 142, 84), 0.95)

def city(k):
    for x, y, w in ((22, 36, 24), (78, 36, 24), (50, 20, 34)):
        k.storey(x, y + 9, w * 0.8, 26, 4)
        k.roof(x, y, w * 1.05, 11)
    wall = (158, 122, 88)
    k.wash([(-9, 62), (109, 62), (109, 109), (-9, 109)], wall, 1, curve=False)
    many(k, wall, lambda d: [d.rectangle([x * K, 56 * K, (x + 5) * K, 64 * K], fill=255) for x in range(0, 100, 9)])
    many(k, (110, 80, 58), lambda d: [d.line([((x + (y % 16) / 2) * K, y * K), ((x + 8 + (y % 16) / 2) * K, y * K)], fill=255, width=6) for y in range(70, 100, 8) for x in range(-4, 100, 14)], 0.6)
    k.wash([(36, 101), (36, 80), (50, 69), (64, 80), (64, 101)], INK, 0.95, rim=0)
    k.wash([(41, 101), (41, 83), (50, 75), (59, 83), (59, 101)], RED, 0.95, rim=0)

# 清平调
def think(k):
    child(k, 34, 70, 21, eyes="up")
    for x, y, r in ((54, 45, 2.6), (59, 37, 3.8)):
        k.disc(x, y, r * 1.2, BLUE, 1)
        k.disc(x, y, r, WHITE, 1)
    blobs = ((56, 20, 11), (68, 15, 12), (82, 19, 11), (76, 28, 11), (62, 28, 11))
    for q, c in ((1.4, BLUE), (0, WHITE)):
        for x, y, r in blobs:
            k.disc(x, y, r + q, c, 1)
    k.wash([(69, 32), (59, 23), (60, 16), (65, 14), (69, 18), (73, 14), (78, 16), (79, 23)], RED, 1)

def jade(k):
    g = (112, 170, 138)
    k.stroke([(50, 2), (50, 18)], 2.6, RED, 1, taper=(1, 1))
    k.disc(50, 46, 32, (70, 124, 98), 1)
    k.disc(50, 46, 30, g, 1)
    many(k, (70, 124, 98), lambda d: [d.ellipse([(50 + r * math.cos(a) - 1.2) * K, (46 + r * math.sin(a) - 1.2) * K, (50 + r * math.cos(a) + 1.2) * K, (46 + r * math.sin(a) + 1.2) * K], fill=255)
         for r, n in ((16, 12), (21, 16), (26, 20)) for a in [2 * math.pi * i / n for i in range(n)]], 0.75)
    k.disc(50, 46, 11, (70, 124, 98), 1)
    k.disc(50, 46, 9.5, PAPER, 1)
    k.stroke([(27, 36), (34, 24), (45, 19)], 3, WHITE, 0.7)
    k.disc(50, 80, 3.4, RED, 1)
    for x in (-5, -2.5, 0, 2.5, 5):
        k.stroke([(50, 82), (50 + x * 0.7, 89), (50 + x, 98)], 1.8, RED, 1, taper=(1, 0.8))

def wind(k):
    for a, w in (([(4, 34), (34, 30), (62, 34), (76, 24), (66, 13), (56, 20), (62, 26)], 5),
                 ([(10, 50), (46, 46), (78, 50), (92, 41), (84, 32), (77, 38)], 4.4),
                 ([(2, 64), (30, 61), (52, 65), (62, 74), (52, 80), (46, 74)], 4)):
        k.stroke(a, w, BLUE, 0.9, taper=(0.2, 0.4), dry=0.1)
    k.wash([(-9, 96), (50, 92), (109, 96), (109, 109), (-9, 109)], GREEN, 0.7)
    for x in range(60, 100, 5):
        k.stroke([(x - 6, 97), (x - 3, 82), (x + 9, 72)], 2, GREEN, 1)
    for x, y in ((20, 20), (40, 12), (88, 62)):
        k.wash([(x, y), (x + 5, y - 4), (x + 11, y - 2), (x + 5, y + 2)], (110, 162, 80), 1)

def down(k):
    k.stroke([(50, 8), (51, 34), (50, 72)], 15, RED, 0.95, taper=(1, 1), dry=0.1)
    k.wash([(20, 56), (50, 64), (80, 56), (50, 95)], RED, 1, curve=False)

# 独坐敬亭山
def bird(k):
    k.stroke([(4, 86), (40, 80), (96, 84)], 5, BROWN, 1, taper=(1, 0.3), dry=0.1)
    for x, y in ((14, 80), (82, 79), (90, 88)):
        k.wash([(x, y), (x + 4, y - 7), (x + 12, y - 9), (x + 8, y)], GREEN, 1)
    for x in (45, 54):
        k.stroke([(x, 70), (x, 82)], 2, INK, 1, taper=(1, 1))
    k.wash([(28, 62), (10, 70), (4, 64), (24, 52)], (96, 70, 52), 1)
    k.wash([(22, 56), (32, 40), (52, 32), (70, 40), (72, 56), (60, 70), (42, 73), (28, 68)], (176, 124, 82), 1)
    k.wash([(46, 70), (58, 52), (71, 48), (71, 58), (60, 70)], (248, 234, 208), 1, rim=0)
    k.disc(68, 33, 15, (176, 124, 82), 1)
    k.disc(74, 38, 7.5, (248, 234, 208), 1)
    k.wash([(26, 58), (38, 44), (54, 46), (50, 60), (36, 66)], (96, 70, 52), 1)
    k.stroke([(33, 60), (42, 55), (50, 53)], 1.5, (248, 234, 208), 0.8)
    k.wash([(81, 30), (94, 35), (81, 39)], GOLD, 1, curve=False)
    k.disc(73, 30, 2.7, INK, 1)
    k.disc(73.8, 29.2, 0.8, WHITE, 1, rough=False)

def high(k):
    y, b = (238, 188, 92), (156, 92, 44)
    k.wash([(-9, 92), (50, 89), (109, 92), (109, 109), (-9, 109)], GREEN, 0.75)
    for x in (30, 38, 54, 61):
        k.stroke([(x, 68), (x, 94)], 5, y, 1, taper=(1, 1))
        k.stroke([(x, 90), (x, 95)], 5, b, 1, taper=(1, 1))
    k.wash([(26, 64), (40, 56), (60, 56), (66, 66), (62, 76), (32, 77)], y, 1)
    k.stroke([(58, 66), (64, 44), (68, 20)], 12, y, 1, taper=(1, 0.8))
    k.wash([(62, 20), (66, 11), (76, 12), (89, 20), (87, 26), (74, 26)], y, 1)
    for x in (67, 73):
        k.stroke([(x, 13), (x, 4)], 2, b, 1, taper=(1, 1))
        k.disc(x, 4, 2.1, b, 1)
    k.disc(76, 17, 1.7, INK, 1)
    k.stroke([(80, 24), (86, 24)], 1, b, 1)
    k.stroke([(27, 64), (20, 74)], 2, b, 1)
    for x, q, r in ((36, 64, 4), (46, 61, 3.6), (46, 71, 3.6), (56, 65, 3.6), (62, 53, 3), (66, 43, 3), (64, 33, 2.6), (69, 27, 2.4), (57, 72, 2.6), (35, 72, 2.4)):
        k.disc(x, q, r, b, 0.9)
    child(k, 86, 82, 7)

def look(k):
    for x in (27, 73):
        s = 1 if x > 50 else -1
        k.wash([(x - 20, 54), (x - 10, 41), (x, 37), (x + 10, 41), (x + 20, 54), (x + 10, 64), (x, 67), (x - 10, 64)], WHITE, 1, rim=0)
        k.disc(x + 1, 52, 12.5, BROWN, 1)
        k.disc(x + 1, 52, 7, INK, 1)
        k.disc(x + 5, 47, 3, WHITE, 1)
        k.stroke([(x - 21, 54), (x - 10, 40), (x, 36), (x + 10, 40), (x + 21, 54)], 4, INK, 1, taper=(0.4, 0.4))
        k.stroke([(x - 18, 56), (x, 68), (x + 18, 56)], 1.7, INK, 0.8)
        k.stroke([(x - s * 15, 24), (x, 19), (x + s * 17, 27)], 5.5, INK, 0.95, taper=(0.7, 0.2))

def relaxed(k):
    child(k, 40, 46, 27, eyes="closed")
    k.wash([(58, 74), (90, 74), (86, 92), (76, 96), (70, 96), (62, 92)], (84, 122, 150), 1)
    ring(k, 90, 82, 5.5, 2.4, (84, 122, 150))
    k.stroke([(58, 74), (90, 74)], 3, WHITE, 1, taper=(0.9, 0.9))
    for x in (68, 78):
        k.stroke([(x, 70), (x - 4, 62), (x + 3, 54), (x, 46)], 2.6, GREY, 0.6)

# 秋浦歌
def whitehair(k):
    scenes.elder(k)
    k.zoom(8, 6, 84)

def worry(k):
    child(k, 50, 66, 26, eyes="sad", mouth="sad")
    for x, y, r in ((32, 17, 9), (45, 12, 11), (59, 13, 11), (69, 19, 8), (50, 20, 10)):
        k.disc(x, y, r, (92, 98, 110), 1)
    for x in (30, 40, 60, 70):
        k.stroke([(x, 30), (x - 2, 37)], 2.2, BLUE, 1, taper=(0.6, 1))

def know(k):
    k.disc(50, 25, 26, GOLD, 0.5, blur=6)
    for a in (-160, -125, -90, -55, -20):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.stroke([(50 + 18 * c, 24 + 18 * s), (50 + 23 * c, 24 + 23 * s)], 2.6, (226, 120, 50), 1, taper=(1, 0.6))
    k.disc(50, 22, 12, (250, 206, 80), 1)
    k.wash([(44, 30), (56, 30), (55, 39), (45, 39)], GREY, 1, curve=False)
    k.stroke([(46, 23), (48.5, 18), (51.5, 24), (54, 18)], 1.4, (190, 100, 30), 1)
    child(k, 50, 74, 22, eyes="happy", mouth="laugh")

def where(k):
    k.wash([(-9, 84), (50, 77), (109, 84), (109, 109), (-9, 109)], GREEN, 0.5)
    k.stroke([(28, 34), (34, 15), (54, 8), (72, 20), (70, 38), (54, 48), (50, 66)], 13, RED, 0.95, taper=(0.8, 0.75), dry=0.05)
    k.disc(50, 85, 7.5, RED, 0.95)

# 赠汪伦
def boat(k):
    k.disc(80, 18, 9, RED, 0.85)
    k.water(78, 97, 14, 0, 100)
    k.boat(50, 78, 2.7, man=False)
    k.stroke([(4, 91), (40, 88), (70, 92), (98, 89)], 2, BLUE, 0.7)

def song(k):
    child(k, 38, 60, 28, eyes="happy", mouth="open")
    for x, y, s in ((72, 38, 1), (86, 62, 0.8)):
        k.disc(x, y, 5.4 * s, INK, 1)
        k.stroke([(x + 4.6 * s, y), (x + 4.6 * s, y - 24 * s)], 2.4, INK, 1, taper=(1, 1))
        k.stroke([(x + 4.6 * s, y - 23 * s), (x + 12 * s, y - 18 * s), (x + 11 * s, y - 9 * s)], 3.6 * s, RED, 1, taper=(1, 0.3))

def peachblossom(k):
    k.stroke([(-4, 96), (28, 80), (56, 70), (104, 74)], 5, BROWN, 1, taper=(1, 0.3), dry=0.1)
    k.wash([(76, 72), (84, 60), (97, 58), (90, 70)], GREEN, 1)
    k.wash([(16, 84), (6, 74), (8, 62), (19, 72)], GREEN, 1)
    k.flower(82, 86, 9, PINK, turn=0.4)
    k.flower(50, 44, 34, PINK, turn=-math.pi / 2)
    for i in range(10):
        a = 2 * math.pi * i / 10
        k.stroke([(50 + 7 * math.cos(a), 44 + 7 * math.sin(a)), (50 + 15 * math.cos(a), 44 + 15 * math.sin(a))], 1.2, (190, 50, 70), 0.9, taper=(1, 1))
        k.disc(50 + 16 * math.cos(a), 44 + 16 * math.sin(a), 1.7, GOLD, 1)

def water(k):
    c = (70, 132, 172)
    for r, a in ((42, 0.5), (30, 0.65)):
        many(k, c, lambda d: d.ellipse([(50 - r) * K, (84 - r * 0.28) * K, (50 + r) * K, (84 + r * 0.28) * K], outline=255, width=int(1.6 * K)), a, True)
    k.wash([(50, 4), (56, 20), (70, 40), (73, 56), (64, 71), (50, 76), (36, 71), (27, 56), (30, 40), (44, 20)], c, 1)
    k.stroke([(36, 50), (36, 60), (43, 67)], 4.6, WHITE, 0.95, taper=(0.5, 0.5))

# 早发白帝城
def ape(k):
    k.stroke([(-4, 12), (20, 9), (44, 14), (66, 9)], 3.4, BROWN, 1, taper=(1, 0.4), dry=0.1)
    for x, y in ((18, 10), (58, 11)):
        for a in (-3, 1, 5):
            k.stroke([(x, y), (x + a, y + 5)], 1.7, GREEN, 1)
    scenes.gibbon(k)
    k.zoom(12, 6, 55)

def sound(k):
    b = (112, 92, 60)
    ring(k, 50, 14, 7, 3.4, b)
    k.wash([(36, 24), (50, 18), (64, 24), (68, 48), (74, 72), (26, 72), (32, 48)], b, 1)
    k.stroke([(24, 73), (50, 77), (76, 73)], 6, (84, 68, 44), 1, taper=(1, 1))
    for y, w in ((34, 15), (56, 19)):
        k.stroke([(50 - w, y), (50, y + 2), (50 + w, y)], 2, GOLD, 0.9, taper=(1, 1))
    k.disc(50, 82, 5, (84, 68, 44), 1)
    for r in (34, 43):
        ring(k, 50, 50, r, 3, RED, 0.9, -28, 28)
        ring(k, 50, 50, r, 3, RED, 0.9, 152, 208)

def shore(k):
    k.wash([(-9, -9), (109, -9), (109, 109), (-9, 109)], (84, 146, 176), 0.75, curve=False, rim=0)
    for y in (16, 28, 42):
        k.stroke([(4, y), (20, y - 3), (36, y + 1), (54, y - 3)], 2, WHITE, 0.8)
    k.wash([(109, 12), (76, 30), (66, 50), (40, 62), (26, 82), (-9, 92), (-9, 112), (112, 112)], WHITE, 1)
    k.wash([(112, 20), (81, 35), (71, 54), (45, 67), (32, 87), (-9, 98), (-9, 114), (114, 114)], (232, 198, 134), 1)
    k.wash([(112, 52), (88, 62), (74, 82), (60, 112), (112, 112)], GREEN, 0.95)
    k.stroke([(84, 78), (82, 60), (88, 42)], 3.4, BROWN, 1)
    for a in range(-170, 11, 30):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.stroke([(88, 42), (88 + 9 * c, 40 + 9 * s), (88 + 17 * c, 45 + 14 * s)], 3.2, GREEN, 1)
    for x, y in ((52, 80), (44, 92)):
        k.disc(x, y, 3, RED, 0.85)

def tenthousand(k):
    pts = [(x * 7.4 + (y % 2) * 3.7 + k.r.uniform(-0.6, 0.6), y * 6.4 + k.r.uniform(-0.6, 0.6)) for y in range(17) for x in range(15)]
    c = lambda d, r, f: [d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=f) for x, y in pts]
    many(k, (150, 96, 30), lambda d: c(d, 3.5, 255))
    many(k, GOLD, lambda d: c(d, 2.9, 255))
    many(k, (110, 70, 26), lambda d: [d.rectangle([(x - 0.9) * K, (y - 0.9) * K, (x + 0.9) * K, (y + 0.9) * K], fill=255) for x, y in pts])

# 九日龙山饮
def nine(k):
    for x in (20, 50, 80):
        for y in (20, 50, 80):
            k.stroke([(x, y - 14), (x, y + 14)], 1.4, INK, 1, taper=(1, 1))
            k.wash([(x - 11, y), (x - 7, y - 8), (x + 7, y - 8), (x + 11, y), (x + 7, y + 8), (x - 7, y + 8)], RED, 1)
            for q in (-9, 9):
                k.stroke([(x - 5, y + q), (x + 5, y + q)], 2.4, GOLD, 1, taper=(1, 1))

def laugh(k):
    child(k, 50, 55, 34, eyes="happy", mouth="laugh")

def hat(k):
    k.mist(50, 80, 42, 6, 0.5, GREY)
    k.wash([(26, 70), (28, 38), (36, 22), (50, 17), (64, 22), (72, 38), (74, 70)], INK, 1, rim=0)
    k.stroke([(28, 60), (50, 65), (72, 60)], 8, RED, 1, taper=(1, 1))
    k.wash([(6, 68), (28, 66), (50, 70), (72, 66), (94, 68), (80, 79), (50, 83), (20, 79)], INK, 1, rim=0)
    k.stroke([(36, 48), (39, 34), (47, 26)], 2.6, GREY, 0.8)

def dance(k):
    scenes.dangtu(k)
    k.zoom(18, 27, 68)


WORDS = [f.__name__ for f in (
    moon, plate, mirror, cloud, mountain, autumn, river, night, sun, mist, waterfall, milkyway, door, open, east, two,
    bed, frost, head, hometown, tower, march, yellow, far, spring, fly, willow, city, think, jade, wind, down,
    bird, high, look, relaxed, whitehair, worry, know, where, boat, song, peachblossom, water, ape, sound, shore,
    tenthousand, nine, laugh, hat, dance)]


def render_word(name):
    k = Ink("word " + name)
    globals()[name](k)
    k.save(f"word_{name}", 288)


if __name__ == "__main__":
    names = sys.argv[1:] or WORDS
    with Pool(min(8, len(names))) as pool:
        pool.map(render_word, names, chunksize=1)
