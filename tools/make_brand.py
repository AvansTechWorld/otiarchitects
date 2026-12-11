#!/usr/bin/env python3
"""Draws the Oti Architects logo lockups as clean SVG, plus the favicon raster files.

Run: python3 tools/make_brand.py
Output: src/assets/images/logo.svg, logo-light.svg, logo-mono.svg, logo-mark.svg,
        logo-stacked.svg, favicon.svg, favicon.png, apple-touch-icon.png
The mark is three shapes: a roof triangle, a ring node on a broken base line, and a disc.
"""
import os
try:
    from PIL import Image, ImageDraw
except ImportError:  # the SVG lockups do not need Pillow; the PNG icons do
    Image = ImageDraw = None

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'src', 'assets', 'images')
SERIF = "Georgia,'Times New Roman',serif"
SANS = "'Helvetica Neue',Arial,sans-serif"

# mark geometry in a 640 x 400 box
TRI = '320,40 96,286 544,286'
BASE_L = '20 286 H 250'
BASE_R = '390 286 H 620'


def mark(tri='#0459F1', line='#0A1560', disc='#000191', halo='#FFFFFF', stroke='#0A1560'):
    return (
        f'<g><polygon points="{TRI}" fill="{tri}"/>'
        f'<path d="M{BASE_L}" stroke="{line}" stroke-width="7" fill="none"/>'
        f'<path d="M{BASE_R}" stroke="{line}" stroke-width="7" fill="none"/>'
        f'<circle cx="320" cy="286" r="72" fill="{halo}"/>'
        f'<circle cx="320" cy="286" r="72" fill="none" stroke="{stroke}" stroke-width="7"/>'
        f'<circle cx="320" cy="286" r="50" fill="{disc}"/></g>'
    )


def wordmark(x, main, sub, fill, subfill):
    return (
        f'<text x="{x}" y="196" font-family="{SERIF}" font-weight="700" font-size="112" '
        f'letter-spacing="1" fill="{fill}">Oti Architects</text>'
        f'<text x="{x}" y="252" font-family="{SANS}" font-weight="600" font-size="34" '
        f'letter-spacing="7" fill="{subfill}">Architects &amp; Project Managers</text>'
    )


def svg(w, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 400" role="img" '
        f'aria-label="{title}">{body}</svg>\n'
    )


def write(name, text):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        f.write(text)
    print('wrote', name)


# 1. primary lockup, for light backgrounds
write('logo.svg', svg(1560, mark() + wordmark(700, '', '', '#0A1560', '#46506F'),
                      'Oti Architects logo'))
# 2. reversed lockup, for dark backgrounds
write('logo-light.svg', svg(1560, mark(tri='#A9C6FF', line='#FFFFFF', disc='#FFFFFF', halo='#0A1560', stroke='#FFFFFF')
                            + wordmark(700, '', '', '#FFFFFF', '#A9C6FF'), 'Oti Architects logo, reversed'))
# 3. single colour (one ink, for stamps, faxes and embroidery)
write('logo-mono.svg', svg(1560, mark(tri='none', line='#0A1560', disc='#0A1560', halo='none', stroke='#0A1560')
                           + wordmark(700, '', '', '#0A1560', '#0A1560'), 'Oti Architects logo, single colour'))
# 4. icon only, square
write('logo-mark.svg',
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="40 20 560 380" role="img" '
      'aria-label="Oti Architects mark">' + mark() + '</svg>\n')
# 5. stacked lockup, for square and portrait spaces
write('logo-stacked.svg',
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 560" role="img" aria-label="Oti Architects logo, stacked">'
      + mark()
      + '<text x="320" y="470" text-anchor="middle" font-family="' + SERIF + '" font-weight="700" font-size="64" '
        'letter-spacing="1" fill="#0A1560">Oti Architects</text>'
      + '<text x="320" y="516" text-anchor="middle" font-family="' + SANS + '" font-weight="600" font-size="22" '
        'letter-spacing="4" fill="#46506F">Architects &amp; Project Managers</text></svg>\n')

# 6. favicon, a small mark that stays readable at 16 px
write('favicon.svg',
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
      '<rect width="64" height="64" rx="8" fill="#0A1560"/>'
      '<polygon points="32,10 10,44 54,44" fill="#A9C6FF"/>'
      '<path d="M6 44h16M42 44h16" stroke="#fff" stroke-width="3"/>'
      '<circle cx="32" cy="44" r="9" fill="#fff"/><circle cx="32" cy="44" r="6" fill="#000191"/></svg>\n')

# 7. raster icons for browsers that want PNG
def icon(px, pad_ratio=0.10, rounded=True):
    img = Image.new('RGBA', (px, px), (255, 255, 255, 0))
    dr = ImageDraw.Draw(img)
    pad = int(px * pad_ratio)
    if rounded:
        dr.rounded_rectangle([0, 0, px - 1, px - 1], radius=int(px * 0.16), fill=(10, 21, 96, 255))
        bg = (10, 21, 96)
    else:
        dr.rectangle([0, 0, px, px], fill=(255, 255, 255, 255))
        bg = (255, 255, 255)
    inner = px - 2 * pad
    # triangle
    apex = (px / 2, pad + inner * 0.10)
    left = (pad + inner * 0.06, pad + inner * 0.78)
    right = (pad + inner * 0.94, pad + inner * 0.78)
    dr.polygon([apex, left, right], fill=(169, 198, 255 if bg != (255, 255, 255) else 241))
    # base line
    y = pad + inner * 0.78
    dr.line([(pad * 0.4, y), (left[0], y)], fill=(255, 255, 255), width=max(2, px // 32))
    dr.line([(right[0], y), (px - pad * 0.4, y)], fill=(255, 255, 255), width=max(2, px // 32))
    # ring node
    r = inner * 0.20
    cx, cy = px / 2, y
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255))
    r2 = r * 0.68
    dr.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=(0, 1, 145, 255))
    return img


if Image:
    icon(180, 0.12).save(os.path.join(OUT, 'apple-touch-icon.png'))
    icon(32, 0.08).save(os.path.join(OUT, 'favicon.png'))
    print('wrote apple-touch-icon.png, favicon.png')
else:
    print('Pillow is not installed: SVG lockups written, PNG icons kept as they are')
