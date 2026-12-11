#!/usr/bin/env python3
"""Builds the image set: responsive JPEG and WebP widths, 1200x630 social cards, icons.

Run once (and again when a photo changes): python3 tools/make_images.py
The output is committed, so the site build needs only the Python standard library.
"""
import os, glob, math, json, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = ROOT + '/src/assets/images'
NAVY = (10, 21, 96); BLUE = (4, 89, 241); OCHRE = (180, 118, 42)
WHITE = (255, 255, 255)
SKIP = ('logo', 'favicon', 'apple-touch', 'strip', 'icon-')

def sources():
    out = []
    for f in sorted(glob.glob(IMG + '/*.jpg') + glob.glob(IMG + '/*.png')):
        b = os.path.basename(f)
        if b.startswith(SKIP): continue
        out.append(f)
    return out

def widths(w):
    ws = [x for x in (480, 800, 1280) if x < w]
    ws.append(min(w, 1280))
    return sorted(set(ws))

def variants():
    os.makedirs(IMG + '/w', exist_ok=True)
    n = 0
    for f in sources():
        stem = os.path.splitext(os.path.basename(f))[0]
        im = Image.open(f).convert('RGB')
        for w in widths(im.width):
            h = round(im.height * w / im.width)
            r = im.resize((w, h), Image.LANCZOS)
            r.save(f'{IMG}/w/{stem}-{w}.jpg', 'JPEG', quality=82, optimize=True, progressive=True)
            r.save(f'{IMG}/w/{stem}-{w}.webp', 'WEBP', quality=80, method=6)
            n += 2
    return n

def mark(d, x, y, s, colour=WHITE):
    """Draw the logo mark: roof triangle over a white ring with a navy disc, on a broken base line."""
    tri = [ (x + s * .5, y), (x, y + s * .62), (x + s, y + s * .62) ]
    d.polygon(tri, fill=BLUE)
    d.line([(x - s * .22, y + s * .62), (x + s * .2, y + s * .62)], fill=colour, width=max(2, int(s * .045)))
    d.line([(x + s * .8, y + s * .62), (x + s * 1.22, y + s * .62)], fill=colour, width=max(2, int(s * .045)))
    cy = y + s * .62; r = s * .26
    d.ellipse([x + s * .5 - r, cy - r, x + s * .5 + r, cy + r], fill=WHITE, outline=colour, width=max(2, int(s * .045)))
    d.ellipse([x + s * .5 - r * .62, cy - r * .62, x + s * .5 + r * .62, cy + r * .62], fill=NAVY)

def font(size):
    try: return ImageFont.load_default(size=size)
    except Exception: return ImageFont.load_default()

def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def og_cards(projects):
    os.makedirs(IMG + '/og', exist_ok=True)
    W, H = 1200, 630
    made = []
    jobs = [(p['image'], p['title'], p['type'] + ' · ' + p['location']) for p in projects]
    jobs.append(('lae-central.jpg', 'Architects and project managers for Papua New Guinea.', 'Oti Architects · Port Moresby'))
    jobs.append(('workers-mutual.jpg', 'Projects across Papua New Guinea since 1996.', 'Oti Architects · Port Moresby'))
    for src, title, sub in jobs:
        im = Image.open(f'{IMG}/{src}').convert('RGB')
        # cover crop
        sc = max(W / im.width, H / im.height)
        im = im.resize((math.ceil(im.width * sc), math.ceil(im.height * sc)), Image.LANCZOS)
        left = (im.width - W) // 2; top = (im.height - H) // 2
        im = im.crop((left, top, left + W, top + H)).filter(ImageFilter.GaussianBlur(0.4))
        card = im.convert('RGBA')
        scrim = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(scrim)
        for i in range(300):
            a = int(232 * (i / 300) ** 1.5)
            sd.rectangle([0, H - 300 + i, W, H - 300 + i + 1], fill=NAVY + (a,))
        card = Image.alpha_composite(card, scrim)
        d = ImageDraw.Draw(card)
        mark(d, 64, 56, 88)
        d.line([(64, H - 268), (160, H - 268)], fill=OCHRE + (255,), width=4)
        f1 = font(58); f2 = font(26)
        lines = wrap(d, title, f1, W - 128)[:2]
        y = H - 210
        for ln in lines:
            d.text((64, y), ln, font=f1, fill=WHITE + (255,)); y += 68
        d.text((64, y + 14), sub, font=f2, fill=(201, 211, 236, 255))
        name = os.path.splitext(src)[0]
        out = f'{IMG}/og/{name}.jpg'
        card.convert('RGB').save(out, 'JPEG', quality=84, optimize=True, progressive=True)
        made.append(out)
    # a plain brand card for pages without a photo
    card = Image.new('RGB', (W, H), NAVY)
    d = ImageDraw.Draw(card)
    for i in range(40):
        d.rectangle([0, i * 16, W, i * 16 + 1], fill=(255, 255, 255, 6))
    mark(d, 64, 70, 120, WHITE)
    d.text((64, H - 200), 'Oti Architects', font=font(64), fill=WHITE)
    d.text((64, H - 118), 'Architects & Project Managers · Port Moresby, Papua New Guinea', font=font(26), fill=(201, 211, 236))
    d.line([(64, H - 240), (170, H - 240)], fill=OCHRE, width=4)
    card.save(f'{IMG}/og/site.jpg', 'JPEG', quality=86, optimize=True)
    return len(made) + 1

def og_insight_cards():
    """One text card per insight note, so each note has its own share image."""
    data = json.load(open(ROOT + '/content/insights.json', encoding='utf-8'))
    W, H = 1200, 630
    label = datetime.date.today().strftime('%b %Y')
    for a in data:
        card = Image.new('RGB', (W, H), NAVY)
        d = ImageDraw.Draw(card)
        for i in range(40):
            d.rectangle([0, i * 16, W, i * 16 + 1], fill=(24, 36, 112))
        mark(d, 64, 56, 96, WHITE)
        d.line([(64, H - 300), (170, H - 300)], fill=OCHRE, width=4)
        f1 = font(52)
        y = H - 240
        for ln in wrap(d, a['title'], f1, W - 128)[:3]:
            d.text((64, y), ln, font=f1, fill=WHITE); y += 60
        d.text((64, y + 10), f'Insight \u00b7 {label}', font=font(24), fill=(201, 211, 236))
        card.save(f'{IMG}/og/insight-{a["slug"]}.jpg', 'JPEG', quality=86, optimize=True, progressive=True)
    return len(data)


def icon(size, pad=0.0, bg=None):
    im = Image.new('RGBA', (size, size), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size * (1 - pad * 2)
    x = size * pad
    mark(d, x, x + s * .04, s, NAVY)
    return im

def icons():
    mask = Image.new('RGBA', (512, 512), NAVY + (255,))
    d = ImageDraw.Draw(mask)
    mark(d, 512 * .32, 512 * .34, 512 * .36, WHITE)
    mask.convert('RGB').save(f'{IMG}/icon-512-maskable.png', 'PNG', optimize=True)
    for s in (192, 512):
        im = Image.new('RGBA', (s, s), NAVY + (255,))
        d = ImageDraw.Draw(im)
        mark(d, s * .22, s * .26, s * .56, WHITE)
        im.convert('RGB').save(f'{IMG}/icon-{s}.png', 'PNG', optimize=True)
    a = Image.new('RGBA', (180, 180), NAVY + (255,))
    d = ImageDraw.Draw(a)
    mark(d, 180 * .24, 180 * .28, 180 * .52, WHITE)
    a.convert('RGB').save(f'{IMG}/apple-touch-icon.png', 'PNG', optimize=True)
    fav = Image.new('RGBA', (32, 32), NAVY + (255,))
    d = ImageDraw.Draw(fav)
    mark(d, 32 * .2, 32 * .24, 32 * .6, WHITE)
    fav.save(f'{IMG}/favicon.png', 'PNG', optimize=True)
    big = Image.new('RGBA', (256, 256), NAVY + (255,))
    d = ImageDraw.Draw(big)
    mark(d, 256 * .2, 256 * .24, 256 * .6, WHITE)
    big.save(f'{IMG}/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])

if __name__ == '__main__':
    projects = json.load(open(ROOT + '/content/projects.json', encoding='utf-8'))
    n = variants()
    c = og_cards(projects) + og_insight_cards()
    icons()
    print(f'OK: {n} image variants, {c} social cards, icons written to src/assets/images')
