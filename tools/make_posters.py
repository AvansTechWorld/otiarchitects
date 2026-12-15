#!/usr/bin/env python3
"""Generates the chapter posters used by the static and low-tier film.

Eight chapters by three places (Port Moresby, Lae, Daru) as WebP stills at
1200x630, each under 60 KB. They are the fallback when WebGL, JavaScript or
the three.js engine is not available, and the stills for the Low quality tier.
Each poster is an illustrative drawing, not a picture of any real project.
Run: python3 tools/make_posters.py
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'src', 'assets', 'images', 'posters')
os.makedirs(OUT, exist_ok=True)
W, H = 1200, 630
PLACES = ('pom', 'lae', 'daru')

# chapter, visible cues
CHAPTERS = ['hero', 'since', 'pom', 'lae', 'daru', 'brace', 'services', 'contact']

# place palettes: sky top, sky bottom, ink, accent, ground, water
PLACE_PAL = {
    'pom': ((47, 95, 158), (217, 230, 242), (10, 21, 96), (180, 118, 42), (176, 138, 74), (61, 127, 134)),
    'lae': ((77, 111, 106), (201, 214, 198), (10, 21, 96), (47, 107, 60), (63, 107, 69), (74, 138, 126)),
    'daru': ((58, 110, 168), (217, 233, 234), (10, 21, 96), (47, 127, 140), (194, 168, 120), (47, 127, 140)),
}
NIGHT = ((7, 12, 34), (18, 32, 82), (169, 198, 255), (4, 89, 241), (10, 21, 96), (18, 32, 82))
DUSK = ((44, 26, 66), (140, 72, 90), (255, 255, 255), (224, 164, 88), (44, 26, 66), (26, 20, 48))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(d, top, bottom):
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, (y / H) ** 1.25))


def grid(d, ink, a=20):
    for gx in range(0, W, 48):
        d.line([(gx, 0), (gx, H)], fill=ink + (a,), width=1)
    for gy in range(0, H, 48):
        d.line([(0, gy), (W, gy)], fill=ink + (a,), width=1)


def mark(d, ink, accent, mx=165, my=150):
    d.line([(mx, my - 42), (mx - 54, my + 36), (mx + 54, my + 36), (mx, my - 42)], fill=ink + (220,), width=4)
    d.ellipse([mx - 26, my + 10, mx + 26, my + 62], outline=ink + (220,), width=4)
    d.line([(mx - 86, my + 36), (mx - 40, my + 36)], fill=ink + (220,), width=4)
    d.line([(mx + 40, my + 36), (mx + 86, my + 36)], fill=ink + (220,), width=4)


def building(d, ink, accent, solid=True, gy=470, bx0=390, bx1=810, by0=210):
    """Illustrative contemporary tropical building: plinth, body, deep pitched roof."""
    if solid:
        d.rectangle([bx0, by0, bx1, gy], fill=accent + (34,), outline=ink + (180,), width=2)
        d.polygon([(bx0 - 56, by0 - 4), ((bx0 + bx1) // 2, by0 - 86), (bx1 + 56, by0 - 4)],
                  fill=ink + (150,), outline=ink + (210,))
        for cx in (465, 600, 735):
            d.rectangle([cx - 34, 270, cx + 34, 430], outline=ink + (130,), width=2)
        d.line([(bx0, 440), (bx1, 440)], fill=ink + (110,), width=1)
        d.line([(bx0 - 20, gy), (bx1 + 20, gy)], fill=ink + (200,), width=4)
    else:
        for yy in range(by0, gy + 1, 65):
            d.line([(bx0, yy), (bx1, yy)], fill=ink + (160,), width=2)
        for xx in range(bx0, bx1 + 1, 105):
            d.line([(xx, by0), (xx, gy)], fill=ink + (160,), width=2)
        d.line([(bx0, gy), (bx1, by0)], fill=ink + (80,), width=1)
        d.line([(bx0, by0), (bx1, gy)], fill=ink + (80,), width=1)
        d.line([(bx0 - 56, by0 - 4), ((bx0 + bx1) // 2, by0 - 86), (bx1 + 56, by0 - 4)],
               fill=ink + (160,), width=2)


def scene(name, place, index):
    if index == 0:
        top, bottom, ink, accent, ground, water = NIGHT
    elif index == 7:
        top, bottom, ink, accent, ground, water = DUSK
    else:
        top, bottom, ink, accent, ground, water = PLACE_PAL[place]
    im = Image.new('RGB', (W, H))
    px = im.load()
    for y in range(H):
        c = lerp(top, bottom, (y / H) ** 1.25)
        for x in range(W):
            px[x, y] = c
    d = ImageDraw.Draw(im, 'RGBA')
    gy = 470

    # place dressing
    if place == 'pom' and index not in (0, 7):
        for i, (ox, oy, ww) in enumerate([(-60, 36, 520), (360, 10, 560), (820, 44, 480)]):
            d.ellipse([ox, gy - oy, ox + ww, gy + 220], fill=ground + (150 - i * 20,))
        d.ellipse([960, 70, 1060, 170], fill=(255, 244, 214, 180))
    elif place == 'lae' and index not in (0, 7):
        for i in range(16):
            cx = 40 + i * 78
            hh = 150 + (i * 53) % 150
            d.polygon([(cx - 70, gy - 10), (cx, gy - hh - 120), (cx + 70, gy - 10)], fill=(40, 96, 58, 150))
        for i in range(110):
            rx = 30 + (i * 97) % (W - 60)
            ry = 20 + (i * 53) % (H - 200)
            d.line([(rx, ry), (rx - 6, ry + 24)], fill=ink + (64,), width=1)
    elif place == 'daru' and index not in (0, 7):
        d.rectangle([0, gy - 40, W, H], fill=water + (120,))
        for k in range(1, 7):
            yy = gy - 40 + k * 22
            d.line([(0, yy), (W, yy)], fill=(255, 255, 255, 46), width=1)
        for sx in range(60, W, 240):
            d.rectangle([sx, gy - 64, sx + 130, gy - 40], fill=ground + (200,))

    # ground line
    if index != 4:
        d.line([(60, gy), (1140, gy)], fill=ink + (150,), width=2)

    if index == 0:  # hero: wireframe on a drawn grid
        grid(d, ink, 26)
        building(d, ink, accent, solid=False)
        mark(d, ink, accent)
    elif index == 1:  # since 1996: dimension lines
        grid(d, ink, 14)
        building(d, ink, accent, solid=False)
        dy = gy + 46
        d.line([(340, dy), (860, dy)], fill=ink + (180,), width=2)
        for xx in (340, 860):
            d.line([(xx, dy - 10), (xx, dy + 10)], fill=ink + (180,), width=2)
        d.line([(860, 190), (860, gy + 60)], fill=accent + (170,), width=2)
    elif index == 2:  # Port Moresby
        building(d, ink, accent, solid=True)
        for i in range(120):
            gx = 10 + (i * 101) % (W - 10)
            gh = 10 + (i * 37) % 22
            d.line([(gx, gy - 2), (gx + 4, gy - gh)], fill=accent + (130,), width=2)
    elif index == 3:  # Lae
        building(d, ink, accent, solid=True)
    elif index == 4:  # Daru: raised building over the tide
        d.rectangle([0, gy, W, H], fill=water + (150,))
        for k in range(1, 8):
            d.line([(0, gy + k * 20), (W, gy + k * 20)], fill=(255, 255, 255, 40), width=1)
        bx0, bx1, by0 = 390, 810, 190
        d.polygon([(bx0 - 56, by0), ((bx0 + bx1) // 2, by0 - 80), (bx1 + 56, by0)], fill=ink + (150,), outline=ink + (210,))
        d.rectangle([bx0, by0, bx1, gy - 40], fill=accent + (40,), outline=ink + (190,), width=2)
        for cx in (430, 540, 660, 770):
            d.line([(cx, gy - 40), (cx, gy + 60)], fill=ink + (200,), width=5)
        d.line([(370, gy + 60), (830, gy + 60)], fill=ink + (200,), width=5)
        for i in range(60):
            gx = 20 + (i * 131) % (W - 20)
            d.line([(gx, gy - 8), (gx + 3, gy - 28)], fill=accent + (120,), width=2)
    elif index == 5:  # built to stand: braced frame
        building(d, ink, accent, solid=False)
        for (x0, x1) in [(390, 600), (600, 810)]:
            d.line([(x0, gy), (x1, 230)], fill=accent + (230,), width=6)
            d.line([(x1, gy), (x0, 230)], fill=accent + (230,), width=6)
        d.line([(370, 230), (830, 230)], fill=accent + (230,), width=6)
        for cx in (450, 600, 750):
            d.line([(cx, 230), (cx, gy)], fill=ink + (220,), width=5)
    elif index == 6:  # services: seven lit stage bars
        building(d, ink, accent, solid=True)
        for i in range(7):
            x = 430 + i * 50
            a = 90 + i * 22
            d.rectangle([x, 250, x + 32, 430], fill=accent + (min(255, a),), outline=ink + (170,), width=1)
    else:  # contact: dusk pull-back
        d.ellipse([700, 330, 880, 510], fill=(224, 164, 88, 90))
        d.ellipse([930, 90, 1010, 170], fill=(240, 226, 210, 130))
        building(d, ink, accent, solid=True, gy=500, by0=300)
        d.line([(60, 500), (1140, 500)], fill=ink + (150,), width=2)

    im.save(os.path.join(OUT, f'ch-{index + 1}-{place}.webp'), 'WEBP', quality=44, method=6)


for i, _c in enumerate(CHAPTERS):
    for pl in PLACES:
        scene(_c, pl, i)
sizes = [os.path.getsize(os.path.join(OUT, f'ch-{i + 1}-{pl}.webp'))
         for i in range(len(CHAPTERS)) for pl in PLACES]
print(f'posters: {len(sizes)} files, {min(sizes)} to {max(sizes)} bytes, total {sum(sizes)} bytes')
