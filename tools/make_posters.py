#!/usr/bin/env python3
"""Generates one 1200x630 poster per home chapter.

Each poster is a simple line drawing of the illustrative building on a
structural grid, over a sky gradient that follows the chapter. They are the
static fallback when WebGL, JavaScript or the three.js engine is not available.
Run: python3 tools/make_posters.py
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'src', 'assets', 'images', 'posters')
os.makedirs(OUT, exist_ok=True)
W, H = 1200, 630

# chapter, sky top, sky bottom, ink, line
CHAPTERS = [
    ('ch-1', (7, 12, 34), (18, 32, 82), (169, 198, 255), (4, 89, 241)),
    ('ch-2', (26, 42, 96), (120, 150, 200), (255, 255, 255), (169, 198, 255)),
    ('ch-3', (150, 185, 220), (232, 240, 248), (10, 21, 96), (4, 89, 241)),
    ('ch-4', (110, 140, 175), (200, 216, 228), (10, 21, 96), (4, 89, 241)),
    ('ch-5', (224, 190, 140), (250, 236, 214), (10, 21, 96), (180, 118, 42)),
    ('ch-6', (44, 26, 66), (140, 72, 90), (255, 255, 255), (224, 164, 88)),
]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_chapter(name, top, bottom, ink, line, index):
    im = Image.new('RGB', (W, H))
    px = im.load()
    for y in range(H):
        c = lerp(top, bottom, (y / H) ** 1.2)
        for x in range(W):
            px[x, y] = c
    d = ImageDraw.Draw(im, 'RGBA')
    # structural grid
    for gx in range(0, W, 40):
        d.line([(gx, 0), (gx, H)], fill=ink + (22,), width=1)
    for gy in range(0, H, 40):
        d.line([(0, gy), (W, gy)], fill=ink + (22,), width=1)
    # ground line
    gy = 470
    d.line([(120, gy), (1080, gy)], fill=ink + (150,), width=2)
    # illustrative building massing: plinth, body, deep roof overhang
    bx0, bx1, by0 = 390, 810, 190
    solid = index >= 2
    if solid:
        d.rectangle([bx0, by0, bx1, gy], fill=line + (26,), outline=ink + (170,), width=2)
        d.rectangle([bx0 - 50, by0 - 26, bx1 + 50, by0], fill=ink + (150,), outline=ink + (190,), width=2)
        for cx in (465, 600, 735):
            d.rectangle([cx - 34, 260, cx + 34, 430], outline=ink + (130,), width=2)
        d.line([(bx0, 440), (bx1, 440)], fill=ink + (110,), width=1)
        d.line([(bx0, 455), (bx1, 455)], fill=ink + (110,), width=1)
    else:
        # wireframe
        for yy in range(by0, gy + 1, 70):
            d.line([(bx0, yy), (bx1, yy)], fill=ink + (160,), width=2)
        for xx in range(bx0, bx1 + 1, 105):
            d.line([(xx, by0), (xx, gy)], fill=ink + (160,), width=2)
        d.line([(bx0, gy), (bx1, by0)], fill=ink + (80,), width=1)
        d.line([(bx0, by0), (bx1, gy)], fill=ink + (80,), width=1)
    # dimension line with ticks
    dy = gy + 46
    d.line([(bx0 - 50, dy), (bx1 + 50, dy)], fill=ink + (170,), width=2)
    for xx in (bx0 - 50, bx1 + 50):
        d.line([(xx, dy - 10), (xx, dy + 10)], fill=ink + (170,), width=2)
    # brand mark: roof triangle over a ring on a broken base line
    mx, my = 165, 150
    d.line([(mx, my - 42), (mx - 54, my + 36), (mx + 54, my + 36), (mx, my - 42)], fill=ink + (210,), width=4)
    d.ellipse([mx - 26, my + 10, mx + 26, my + 62], outline=ink + (210,), width=4)
    d.line([(mx - 86, my + 36), (mx - 40, my + 36)], fill=ink + (210,), width=4)
    d.line([(mx + 40, my + 36), (mx + 86, my + 36)], fill=ink + (210,), width=4)
    if index == 3:  # rain
        for i in range(90):
            rx = 60 + (i * 97) % (W - 100)
            ry = 30 + (i * 53) % (H - 160)
            d.line([(rx, ry), (rx - 6, ry + 22)], fill=ink + (70,), width=1)
    if index == 5:  # dusk glow
        d.ellipse([900, 380, 1010, 490], fill=(224, 164, 88, 60))
    im.save(os.path.join(OUT, name + '.jpg'), 'JPEG', quality=82, optimize=True)


for i, (name, top, bottom, ink, line) in enumerate(CHAPTERS):
    draw_chapter(name, top, bottom, ink, line, i)
print('posters:', ', '.join(c[0] for c in CHAPTERS))
