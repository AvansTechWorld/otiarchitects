#!/usr/bin/env python3
"""Shared building blocks for the Oti Architects site.

Everything that appears on every page lives here once: head, header, footer,
dialogs, the enquiry form, and the drawing-sheet components. build.py only
arranges pages, so a page cannot drift from the rest of the site.
"""
import json, os, re, struct, html, datetime
from urllib.parse import quote, urlparse

E = html.escape
ROOT = os.path.dirname(os.path.abspath(__file__))
C = ROOT + '/content'; S = ROOT + '/src'; DIST = ROOT + '/dist'
errors, warnings = [], []


def load(n, default=None):
    p = f'{C}/{n}.json'
    if not os.path.exists(p): return default if default is not None else []
    return json.load(open(p, encoding='utf-8'))


site = load('site'); projects = load('projects'); services = load('services')
team = load('team'); clients = load('clients'); faq = load('faq')
locations = load('locations'); testimonials = load('testimonials')
fees = load('fees')
NAME = site['name']; LEGAL = site.get('legalName', NAME); SHORT = site.get('short', NAME)
EM = site['email']; CITY = site['city']; AREAS = site.get('areas', [])
URL = site.get('url', '').rstrip('/'); BASE = site.get('base', '/')
YEAR = datetime.date.today().year
SHOWV = site.get('showValues', True)
FOUNDED = int(site.get('foundedYear', 1996))
YEARS = YEAR - FOUNDED
PH = site['phones'][0]; PH_DISP = PH['label']; PH_TEL = PH['tel']
HOURS = next((l.get('hours') for l in locations if l.get('hours')), 'Mon to Fri, 8:00 am to 5:00 pm')

EP = (site.get('formEndpoint') or '').strip(); KEY = (site.get('formKey') or '').strip()
EPO = EPH = ''
if EP:
    _u = urlparse(EP)
    if _u.scheme != 'https' or not _u.netloc:
        errors.append('content/site.json: formEndpoint must be a full https:// address')
    else:
        EPO, EPH = f'{_u.scheme}://{_u.netloc}', _u.netloc
ENQ = ' data-enquire' if EP else ''
MAIL_SUB = 'Project%20enquiry'
MAIL_BODY = ('Hello%20Oti%20Architects,%0D%0A%0D%0AMy%20name:%0D%0APhone:%0D%0AEmail:%0D%0A'
             'Project%20type:%0D%0ALocation:%0D%0ABudget%20range:%0D%0AStart:%0D%0ADescription:%0D%0A')
MAIL = f'mailto:{EM}?subject={MAIL_SUB}&body={MAIL_BODY}'


def wa_text():
    return f'Hello {NAME}, I found your website and would like to discuss a project.'


WA_NUM = re.sub(r'[^0-9]', '', site.get('whatsapp') or '')
WA = f'https://wa.me/{WA_NUM}?text={quote(wa_text())}' if WA_NUM else ''

CSP = ("default-src 'none'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
       "connect-src " + (EPO or "'none'") + "; font-src 'self'; media-src 'self'; form-action " + (EPO or "'none'") +
       "; base-uri 'self'; object-src 'none'; manifest-src 'self'; worker-src 'self'; upgrade-insecure-requests")

FORMNOTE = (f'If you use the enquiry form, the details you type are sent over a secure connection to our form '
            f'service ({EPH}), which delivers them to our email inbox. They are used only to reply to you.'
            if EP else
            'The enquiry form on this site does not send anything by itself. It prepares a message that you send '
            'from WhatsApp, from your own email service (Gmail, Outlook or your email app), or copy and paste anywhere.')

NAVDATA = load('nav', None)
if not isinstance(NAVDATA, dict) or not NAVDATA.get('primary') or not NAVDATA.get('footer'):
    errors.append('content/nav.json: define "primary" and "footer" lists')
    NAVDATA = {'primary': [], 'footer': []}
NAV = [tuple(x) for x in NAVDATA.get('primary', [])]
FOOT = [(g, [tuple(x) for x in links]) for g, links in NAVDATA.get('footer', [])]
pages = []

# ---------------------------------------------------------------- data helpers
VW = (480, 800, 1280)


def dims(p):
    b = open(p, 'rb').read()
    if b[:8] == b'\x89PNG\r\n\x1a\n': return struct.unpack('>II', b[16:24])
    i = 2
    while i < len(b) - 9:
        if b[i] != 0xFF: i += 1; continue
        m = b[i + 1]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack('>HH', b[i + 5:i + 9]); return w, h
        if m in (0xFF, 0x00, 0x01) or 0xD0 <= m <= 0xD9: i += 2; continue
        i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
    return None


def img(f, alt, R, cls='', lazy=True, sizes=None):
    """Responsive picture: WebP and JPEG widths with width and height, so nothing shifts."""
    path = f'{S}/assets/images/{f}'
    d = dims(path) if os.path.exists(path) else None
    if not d: return f'<img src="{R}assets/images/{f}" alt="{E(alt)}">'
    w, h = d
    ws = sorted({x for x in VW if x < w} | {min(w, 1280)})
    stem = os.path.splitext(f)[0]
    have = [x for x in ws if os.path.exists(f'{S}/assets/images/w/{stem}-{x}.jpg')]
    sz = sizes or '(max-width:700px) 92vw, (max-width:1100px) 46vw, 33vw'
    cls_a = f' class="{cls}"' if cls else ''
    load_a = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high" decoding="async"'
    small = f' data-small="{R}assets/images/w/{stem}-{have[0]}.jpg"' if len(have) > 1 else ''
    if len(have) > 1:
        jpg = ', '.join(f'{R}assets/images/w/{stem}-{x}.jpg {x}w' for x in have)
        webp = ', '.join(f'{R}assets/images/w/{stem}-{x}.webp {x}w' for x in have)
        if any(os.path.exists(f'{S}/assets/images/w/{stem}-{x}.webp') for x in have):
            return (f'<picture><source type="image/webp" srcset="{webp}" sizes="{sz}">'
                    f'<img{cls_a} src="{R}assets/images/{f}" srcset="{jpg}" sizes="{sz}" alt="{E(alt)}" '
                    f'width="{w}" height="{h}"{small}{load_a}></picture>')
        return (f'<picture><img{cls_a} src="{R}assets/images/{f}" srcset="{jpg}" sizes="{sz}" alt="{E(alt)}" '
                f'width="{w}" height="{h}"{small}{load_a}></picture>')
    return (f'<img{cls_a} src="{R}assets/images/{f}" alt="{E(alt)}" width="{w}" height="{h}"{small}{load_a}>')


def pyear(p):
    m = re.search(r'(19|20)\d{2}', p.get('statusLabel', ''))
    return int(m.group(0)) if m else None


def placeof(loc):
    for k in ('Port Moresby', 'Lae', 'Daru'):
        if k in loc: return k
    return loc.split(',')[-1].strip()


def pplace(p): return placeof(p['location'])


def date_label(p):
    y = pyear(p)
    return str(y) if y else 'Current'


# ---------------------------------------------------------------- head
def head(path, title, desc, R, home=False, og='site', ogalt=None, ld=''):
    canon = ''
    if URL:
        canon = (f'<link rel="canonical" href="{URL}/{path}"><meta property="og:url" content="{URL}/{path}">')
        canon += (f'<meta property="og:image" content="{URL}/assets/images/og/{og}.jpg">'
                  f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
                  f'<meta property="og:image:alt" content="{E(ogalt or title)}">'
                  f'<meta property="og:site_name" content="{E(NAME)}"><meta name="twitter:card" content="summary_large_image">'
                  f'<meta name="twitter:image" content="{URL}/assets/images/og/{og}.jpg">')
    if path == '404.html': canon += '<meta name="robots" content="noindex">'
    if home:
        d = {"@context": "https://schema.org", "@type": "Architect", "name": NAME, "foundingDate": "1996-02-08",
             "email": EM, "telephone": [p['tel'] for p in site['phones']], "areaServed": AREAS,
             "openingHours": "Mo-Fr 08:00-17:00",
             "address": {"@type": "PostalAddress", "streetAddress": site.get('postal', ''),
                         "addressLocality": CITY, "addressCountry": "PG"}}
        if URL: d['url'] = URL + '/'
        ld += '<script type="application/ld+json">' + json.dumps(d).replace('<', '\\u003c') + '</script>'
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<meta http-equiv="Content-Security-Policy" content="{CSP}">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<meta name="referrer" content="strict-origin-when-cross-origin">'
            '<meta name="theme-color" content="#0A1560" media="(prefers-color-scheme: light)">'
            '<meta name="theme-color" content="#070C22" media="(prefers-color-scheme: dark)">'
            '<meta name="color-scheme" content="light dark">'
            f'<title>{E(title)}</title><meta name="description" content="{E(desc)}">'
            f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">'
            f'<meta property="og:type" content="website">{canon}'
            f'<link rel="manifest" href="{R}site.webmanifest">'
            f'<link rel="icon" href="{R}assets/images/favicon.svg" type="image/svg+xml">'
            f'<link rel="icon" href="{R}assets/images/favicon.png" type="image/png" sizes="32x32">'
            f'<link rel="stylesheet" href="{R}assets/css/site.css">'
            f'<script src="{R}assets/js/boot.js"></script>{ld}</head><body>'
            '<a class="skip" href="#main">Skip to content</a>')


# ---------------------------------------------------------------- brand
def lockup(R='', light=False, stacked=False, link=True, tag=True):
    ink = '#FFFFFF' if light else '#0A1560'
    tri = '#A9C6FF' if light else '#0459F1'
    svg = ('<svg class="lkm" viewBox="0 0 120 96" aria-hidden="true" focusable="false">'
           f'<polygon points="60,6 8,66 112,66" fill="{tri}"/>'
           f'<path d="M2 66h34M84 66h34" stroke="{ink}" stroke-width="4" fill="none"/>'
           f'<circle cx="60" cy="66" r="19" fill="#fff"/>'
           f'<circle cx="60" cy="66" r="19" fill="none" stroke="{ink}" stroke-width="4"/>'
           f'<circle cx="60" cy="66" r="12" fill="{ink}"/></svg>')
    word = ('<span class="lk-t"><b>Oti Architects</b>'
            + (f'<i aria-hidden="true">Architects &amp; Project Managers</i>' if tag else '') + '</span>')
    return (f'<span class="lk{" stacked" if stacked else ""}{" lt" if light else ""}">{svg}{word}</span>')


# ---------------------------------------------------------------- header / footer
def header(R, cur):
    nav = ''.join(f'<a href="{R}{h}"' + (' aria-current="page"' if h == cur else '') + f'>{l}</a>'
                  for h, l in NAV)
    cta = (f'<button type="button" class="btn line" data-book>Book a scoping call</button>'
           f'<a class="btn" href="{R}contact.html#enquire" data-enqopen>Start a project</a>')
    return (f'<header class="top"><div class="wrap bar"><a class="brand" href="{R}index.html" '
            f'aria-label="{E(NAME)} home">{lockup(tag=False)}</a>'
            f'<nav id="nav" class="nav" aria-label="Main"><button type="button" class="nav-x" id="navClose" '
            f'aria-label="Close menu">Close</button>{nav}'
            f'<div class="nav-cta">{cta}</div></nav>'
            f'<div class="hdr-cta"><a class="hdr-tel" href="tel:{PH_TEL}">Call {PH_DISP}</a>{cta}</div>'
            '<details class="disp" id="disp"><summary>Display</summary><div class="dispin">'
            '<button class="set" type="button" id="themeBtn" aria-pressed="false">Dark theme</button>'
            '<button class="set" type="button" id="lbBtn" aria-pressed="false">Low bandwidth</button>'
            '<button class="set mt" type="button" aria-pressed="false">Pause animation</button>'
            '<label class="qlab" for="qSel">Quality</label>'
            '<select id="qSel" class="qsel"><option value="auto">Auto (detected)</option>'
            '<option value="high">High</option><option value="medium">Medium</option>'
            '<option value="low">Low: stills only</option></select>'
            '<button class="set" type="button" id="sndBtn" aria-pressed="false" hidden>Sound off</button>'
            '</div></details>'
            '<button id="menuBtn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>'
            '</div></header><main id="main">')


def footer(R):
    ph = ''.join(f'<a href="tel:{p["tel"]}">{p["label"]}</a>' for p in site['phones'])
    groups = ''.join(
        f'<nav class="fn" aria-label="{E(g)}"><p class="fh">{E(g)}</p>'
        + ''.join(f'<a href="{R}{h}">{l}</a>' for h, l in links) + '</nav>'
        for g, links in FOOT)
    wa = (f'<a href="{WA}" target="_blank" rel="noopener" data-wa="{E(WA)}">WhatsApp</a>' if WA else '')
    return (f'</main><footer><div class="wrap bw wm" aria-hidden="true"><div class="bigword">Oti</div></div>'
            f'<div class="wrap fg"><div class="fbrand">{lockup(light=True)}'
            f'<p>Nationally owned architects and project managers, {E(CITY)}, Papua New Guinea. '
            f'Founded {FOUNDED}.</p>'
            '<p class="tpi" lang="tpi">Kam toktok wantaim mipela. Come and talk with us.</p></div>'
            f'<div class="fc"><p class="fh">Contact</p><a href="{MAIL}"{ENQ}>{EM}</a>{ph}'
            f'<p>{E(site["postal"])}</p><p class="hours">{E(HOURS)}</p>{wa}</div>'
            f'{groups}</div>'
            f'<div class="wrap fset"><div class="fl"><button class="btt" type="button" id="toTop">Back to top</button>'
            f'<span>&copy; {YEAR} {E(NAME)}</span>'
            f'</div></div></footer>'             + dialogs(R) + '<div class="curtain" aria-hidden="true"></div>'
            + '<aside class="quick" aria-label="Contact shortcuts">'
            + (f'<a class="wa-fab" href="{WA}" target="_blank" rel="noopener" data-wa="{E(WA)}" '
               f'aria-label="Chat on WhatsApp">WhatsApp</a>' if WA else '')
            + f'<nav class="dock" aria-label="Quick contact"><a href="tel:{PH_TEL}">Call</a>'
            f'<a href="{MAIL}"{ENQ}>Email</a>' + (f'<a href="{WA}" target="_blank" rel="noopener">WhatsApp</a>' if WA else '')
            + '</nav></aside><script src="' + R + 'assets/js/app.js" defer></script></body></html>')


# ---------------------------------------------------------------- enquiry form
PROJ_TYPES = ['Residential', 'Commercial', 'Industrial', 'Institutional', 'Not sure yet']
BUDGETS = ['Not sure yet', 'Under PGK 500,000', 'PGK 500,000 to 2 million',
           'PGK 2 million to 5 million', 'Over PGK 5 million']
STARTS = ['As soon as possible', 'In the next 3 months', 'In 3 to 6 months', 'In 6 to 12 months', 'Just planning']
SOURCES = ['Choose one (optional)', 'Search engine', 'Referral from someone I know', 'Social media',
           'Tender or notice board', 'Existing client or past project', 'Saw a building on site', 'Other']


def enquiry_fields(p, R):
    def sel(i, lab, name, opts):
        return (f'<div class="f"><label for="{p}-{i}">{lab}</label>'
                f'<select id="{p}-{i}" name="{name}">' + ''.join(f'<option>{E(o)}</option>' for o in opts) + '</select></div>')
    return ('<div class="g2">'
            f'<div class="f"><label for="{p}-name">Your name</label><input id="{p}-name" name="name" type="text" '
            f'autocomplete="name" aria-describedby="{p}Msg" required></div>'
            f'<div class="f"><label for="{p}-phone">Phone</label><input id="{p}-phone" name="phone" type="tel" '
            'autocomplete="tel" inputmode="tel" placeholder="+675"></div></div>'
            '<div class="g2">'
            f'<div class="f"><label for="{p}-email">Email</label><input id="{p}-email" name="email" type="email" '
            'autocomplete="email"></div>'
            + sel('type', 'Project type', 'type', PROJ_TYPES) + '</div>'
            f'<div class="f"><label for="{p}-loc">Project location</label><input id="{p}-loc" name="location" '
            'type="text" placeholder="Suburb, town or province"></div>'
            '<div class="g2">' + sel('budget', 'Budget range', 'budget', BUDGETS)
            + sel('start', 'Target start', 'start', STARTS) + '</div>'
            f'<div class="f"><label for="{p}-det">About the project</label><textarea id="{p}-det" name="details" '
            f'aria-describedby="{p}Msg" required placeholder="What do you want to build, roughly how big, and when do you want to start?"></textarea></div>'
            f'<div class="f"><label for="{p}-src">How did you hear about us? <span class="opt">(optional)</span></label>'
            f'<select id="{p}-src" name="source">' + ''.join(f'<option>{E(o)}</option>' for o in SOURCES) + '</select></div>'
            f'<div class="f chk"><label for="{p}-ok"><input id="{p}-ok" name="consent" type="checkbox" required> '
            'I agree that Oti Architects may use these details to reply to this enquiry. '
            f'<a href="{R}privacy.html">Privacy</a>.</label></div>'
            '<div class="hp" aria-hidden="true"><label>Leave this empty<input type="text" name="website" '
            'tabindex="-1" autocomplete="off"></label></div>'
            '<p class="how">Required: your name, a phone number or an email address, a few words about the project, '
            'and your consent.</p>'
            '<p class="how">I would rather talk first? <button class="link" type="button" data-book>Book a '
            'scoping call</button></p>')


def enquiry_form(p, R, inline=False):
    ways = ('<div class="ways"><button class="btn out" type="button" data-way="wa">Send on WhatsApp</button>'
            '<button class="btn out" type="button" data-way="gmail">Send with Gmail</button>'
            '<button class="btn out" type="button" data-way="outlook">Send with Outlook</button>'
            '<button class="btn out" type="button" data-way="app">Open my email app</button>'
            '<button class="btn out" type="button" data-way="copy">Copy message</button></div>')
    if EP:
        send = (f'<button class="btn" type="submit" id="{p}Send">Send enquiry</button>'
                f'<details class="alt"><summary>Prefer WhatsApp or your own email?</summary>{ways}</details>')
    else:
        send = ('<p class="how">Choose how to send this. The message is filled in for you, and you send it '
                'yourself from WhatsApp or your email.</p>' + ways)
    return (f'<form class="enq-form" id="{p}Form" data-enq data-email="{E(EM)}" data-endpoint="{E(EP)}" '
            f'data-key="{E(KEY)}" data-wa="{E(WA)}" novalidate>'
            f'<div id="{p}Body">{enquiry_fields(p, R)}{send}</div>'
            f'<p id="{p}Msg" class="msg" role="status" aria-live="polite"></p>'
            f'<div id="{p}Done" hidden><h3>Thank you. Your enquiry is with us.</h3><p>We will reply by phone or email. '
            'If you need an answer sooner, call {PH_DISP}.</p>'
            f'<button class="btn" type="button" data-enq-again>Send another</button></div></form>')


def dialogs(R=''):
    ph = ' or '.join(f'<a href="tel:{p["tel"]}">{p["label"]}</a>' for p in site['phones'])
    enq = (f'<dialog id="enq" class="enq" aria-labelledby="enqT"><div class="in">'
           f'<button class="x" type="button" id="enqX" aria-label="Close">Close</button>'
           f'<p class="kicker">Start a project</p><h2 id="enqT">Tell us about your project.</h2>'
           f'<p class="lead">A few details are enough. We reply by phone or email.</p>'
           + enquiry_form('q', R) +
           f'<p class="alt2">Or call {ph}, or email <a href="mailto:{E(EM)}">{E(EM)}</a> '
           f'<button class="cp" type="button" data-copy="{E(EM)}">Copy address</button></p></div></dialog>')
    times = ['Morning (8:00 am to 11:00 am)', 'Midday (11:00 am to 2:00 pm)', 'Afternoon (2:00 pm to 5:00 pm)']
    book = (f'<dialog id="book" class="enq book" aria-labelledby="bookT" data-email="{E(EM)}" data-wa-num="{WA_NUM}">'
            '<div class="in"><button class="x" type="button" id="bookX" aria-label="Close">Close</button>'
            '<p class="kicker">Scoping call</p><h2 id="bookT">Pick a time that suits you.</h2>'
            '<p class="lead">A scoping call takes 20 to 30 minutes. We listen to your project and tell you the next step.</p>'
            '<form id="bookForm" novalidate><div class="g2">'
            '<div class="f"><label for="b-name">Your name</label><input id="b-name" name="name" type="text" '
            'autocomplete="name" required></div>'
            '<div class="f"><label for="b-phone">Phone</label><input id="b-phone" name="phone" type="tel" '
            'autocomplete="tel"></div></div><div class="g2">'
            '<div class="f"><label for="b-day">Preferred day</label><input id="b-day" name="day" type="date" required></div>'
            f'<div class="f"><label for="b-time">Preferred time</label><select id="b-time" name="time">'
            + ''.join(f'<option>{t}</option>' for t in times) + '</select></div></div>'
            '<p class="how">Send the request and we confirm the exact time by phone or email.</p>'
            '<div class="ways"><button class="btn out" type="button" data-booknow="wa">Send on WhatsApp</button>'
            '<button class="btn out" type="button" data-booknow="email">Send by email</button></div>'
            '<p id="bookMsg" class="msg" role="status" aria-live="polite"></p></form>'
            f'<p class="alt2">Or call <a href="tel:{PH_TEL}">{PH_DISP}</a>, {E(HOURS)}.</p></div></dialog>')
    mp = (f'<dialog id="mp" class="enq mp" aria-labelledby="mpT" data-email="{E(EM)}"><div class="in">'
          '<button class="x" type="button" id="mpX" aria-label="Close">Close</button>'
          '<p class="kicker">Email us</p><h2 id="mpT">Where do you write your email?</h2>'
          '<p class="how">Pick one and your message opens ready to send. This choice is kept on your device only.</p>'
          '<div class="ways"><button class="btn out" type="button" data-mp="gmail">Gmail</button>'
          '<button class="btn out" type="button" data-mp="outlook">Outlook</button>'
          '<button class="btn out" type="button" data-mp="app">Email app on this device</button>'
          f'<button class="btn out" type="button" data-mp="copy">Copy {E(EM)}</button></div>'
          '<p id="mpMsg" class="msg" role="status" aria-live="polite"></p>'
          f'<p class="alt2">Prefer to call? {ph}</p></div></dialog>')
    return enq + book + mp


# ---------------------------------------------------------------- page furniture
def crumbs(R, trail):
    """trail: list of (label, href or None)."""
    items = ['<a href="{}index.html">Home</a>'.format(R)] + [
        (f'<a href="{R}{h}">{E(t)}</a>' if h else E(t)) for t, h in trail]
    return '<p class="crumb">' + ' / '.join(items) + '</p>'


def PH(R, crumb, h1, lead, trail=None):
    c = crumbs(R, trail) if trail else crumbs(R, [(crumb, None)])
    return f'<div class="ph"><div class="wrap">{c}<h1>{h1}</h1><p class="lead">{lead}</p></div></div>'


def cta(R, h='Have a project in mind?', brief=True,
        t='Send a short description of your project, its location and your timeline. We reply by phone or email.'):
    second = (f'<a class="btn ghost" href="{R}brief.html">Build a short brief</a>' if brief else
              f'<a class="btn ghost" href="{R}services.html">How the stages run</a>')
    return (f'<div class="band"><div class="wrap"><h2>{h}</h2><p class="lead">{t}</p><div class="actions">'
            f'<a class="btn light" href="{R}contact.html#enquire" data-enqopen>Start a project</a>'
            f'{second}</div></div>'
            '<div class="tapa" aria-hidden="true"></div></div>')


def testimonials_html():
    """Client quotes. Rendered only when content/testimonials.json is approved and holds a real quote."""
    if not isinstance(testimonials, dict) or not testimonials.get('approved'):
        return ''
    items = [t for t in (testimonials.get('items') or [])
             if isinstance(t, dict) and (t.get('quote') or '').strip() and (t.get('name') or '').strip()]
    if not items:
        return ''
    cells = ''
    for t in items:
        who = E(t['name'].strip())
        if (t.get('role') or '').strip(): who += ', ' + E(t['role'].strip())
        if (t.get('project') or '').strip(): who += ' &middot; ' + E(t['project'].strip())
        cells += (f'<figure class="quote"><blockquote>{E(t["quote"].strip())}</blockquote>'
                  f'<figcaption>{who}</figcaption></figure>')
    return ('<section class="sec"><div class="wrap"><h2>What clients say.</h2>'
            '<p class="note">A quote appears here only after the client approves it.</p>'
            f'<div class="quotes">{cells}</div></div></section>')


def faq_section(R, limit=None):
    if not faq: return ''
    items = ''.join(f'<details class="faq"><summary>{E(f["q"])}</summary><div class="fa"><p>{E(f["a"])}</p></div></details>'
                    for f in (faq[:limit] if limit else faq))
    more = (f'<p class="note"><a class="link" href="{R}contact.html#faq">All questions</a></p>'
            if limit else '')
    return ('<section class="sec" id="faq"><div class="wrap"><h2>Frequently asked questions.</h2>'
            '<p class="note">Quick answers to the questions we hear most often.</p>'
            f'<div class="faqs">{items}</div>{more}</div></section>')


def locations_html(R):
    if not locations: return ''
    cells = ''
    for l in locations:
        cells += (f'<div class="loc"><h3>{E(l["name"])}</h3><p>{E(l["address"])}</p>'
                  f'<p><a href="tel:{E(l["phone"])}">{E(l["phoneLabel"])}</a></p>'
                  f'<p class="hours">{E(l["hours"])}</p></div>')
    chips = ''.join(f'<span>{E(a)}</span>' for a in AREAS)
    return ('<section class="sec"><div class="wrap"><h2>Where we work.</h2>'
            '<p class="lead">Port Moresby based, active across Papua New Guinea.</p>'
            f'<div class="locs">{cells}</div><div class="areas"><p class="kicker">Areas served</p>'
            f'<div class="areachips">{chips}</div></div></div></section>')


def crumb_ld(R, trail):
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": f'{URL}/index.html'}] if URL else []
    for i, (t, h) in enumerate(trail, start=2):
        if URL and h: items.append({"@type": "ListItem", "position": i, "name": t, "item": f'{URL}/{h}'})
    if not items: return ''
    d = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}
    return '<script type="application/ld+json">' + json.dumps(d).replace('<', '\\u003c') + '</script>'


def seo_ld():
    org = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": NAME,
           "image": (URL + '/assets/images/og/site.jpg' if URL else ''),
           "telephone": [p['tel'] for p in site['phones']], "email": EM,
           "address": {"@type": "PostalAddress", "streetAddress": site.get('postal', ''),
                       "addressLocality": CITY, "addressCountry": "PG"},
           "areaServed": AREAS, "openingHours": "Mo-Fr 08:00-17:00", "url": (URL + '/' if URL else '')}
    if WA_NUM: org['contactPoint'] = {"@type": "ContactPoint", "telephone": WA_NUM,
                                      "contactType": "customer service", "availableLanguage": ["en", "tpi"]}
    out = '<script type="application/ld+json">' + json.dumps(org).replace('<', '\\u003c') + '</script>'
    if faq:
        fq = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": f['q'],
                              "acceptedAnswer": {"@type": "Answer", "text": f['a']}} for f in faq]}
        out += '<script type="application/ld+json">' + json.dumps(fq).replace('<', '\\u003c') + '</script>'
    svcs = {"@context": "https://schema.org", "@type": "ItemList",
            "itemListElement": [{"@type": "Service", "name": s['title'], "description": s['text'],
                                 "provider": {"@type": "Organization", "name": NAME}} for s in services]}
    out += '<script type="application/ld+json">' + json.dumps(svcs).replace('<', '\\u003c') + '</script>'
    return out


# ---------------------------------------------------------------- project card
def card(p, i, R):
    live = p['status'] == 'current'
    yr = pyear(p)
    cl = f'<p class="cl">{E(p["client"])}</p>' if p.get('client') else ''
    return (f'<a class="card" href="{R}projects/{p["slug"]}.html" data-t="{p["type"].lower()}" '
            f'data-p="{E(pplace(p).lower())}" data-s="{p["status"]}" data-y="{yr or ""}" '
            f'data-title="{E(p["title"].lower())}"><div class="im">{img(p["image"], p["alt"], R)}'
            f'<span class="st{" live" if live else ""}">{E(p["statusLabel"])}</span></div>'
            f'<div class="bd"><p class="meta"><span class="ref">{i + 1:02d}</span>'
            f'<span>{E(p["type"])}</span></p><h3>{E(p["title"])}</h3>'
            f'<p class="cl">{E(p["location"])}</p>{cl}</div></a>')


# ---------------------------------------------------------------- drawing-sheet parts
def annotations(p, R):
    """Decorative sheet layer over the lead image: grid, dimension line, level mark, north arrow.
    aria-hidden and pointer-events none. The CSS hides it with reduced motion, Pause animation or
    low bandwidth. Hotspot pins are separate real controls, because they need keyboard focus."""
    yr = pyear(p)
    value = p.get('value') if (SHOWV and p.get('valueConsent')) else ''
    labels = []
    if yr: labels.append(f'Completed {yr}' if p['status'] == 'completed' else 'In progress')
    if value: labels.append(f'Built value {value}')
    lay = ('<svg class="ann" viewBox="0 0 1000 560" role="presentation" focusable="false" aria-hidden="true">'
           '<g class="ag">' + ''.join(f'<path class="al" pathLength="1" d="M{x} 0V560"/>'
                                       for x in (60, 250, 500, 750, 940)) + '</g>'
           '<g class="ag dim"><path class="al" pathLength="1" d="M60 512H940M60 498v28M940 498v28"/></g>'
           '<g class="na"><circle cx="900" cy="80" r="30"/><path d="M900 46V114M900 46l-10 18M900 46l10 18"/>'
           '<text x="900" y="140">N</text></g></svg>')
    lab = ('<div class="ann-lab" aria-hidden="true">'
           + ''.join(f'<span class="anc">{E(t)}</span>' for t in labels) + '</div>') if labels else ''
    pins = ''
    hot = [h for h in (p.get('hotspots') or []) if h.get('x') and h.get('y') and h.get('note')]
    if hot:
        cells = ''.join(
            f'<g class="pin" tabindex="0" role="button" data-note="{E(h["note"])}" '
            f'aria-label="{E(h.get("label") or "Note " + str(n))}">'
            f'<circle cx="{int(h["x"])}" cy="{int(h["y"])}" r="17"/><text x="{int(h["x"])}" y="{int(h["y"]) + 5}">{n}</text></g>'
            for n, h in enumerate(hot, start=1))
        pins = (f'<svg class="pins" viewBox="0 0 1000 560" aria-label="Notes on this photograph">{cells}</svg>'
                '<p class="pin-note" role="status" aria-live="polite"></p>')
    return f'<div class="sheets" aria-hidden="true">{lay}{lab}</div>' + pins


def title_block(p, i):
    """Drawing title block. Checked-by appears only when the client confirmed a checker."""
    yr = pyear(p)
    cells = [('Project', p['title']), ('Sheet', f'P-{i + 1:02d} of {len(projects):02d}')]
    if p.get('client'): cells.append(('Client', p['client']))
    if p.get('location'): cells.append(('Location', p['location']))
    if p.get('type'): cells.append(('Type', p['type']))
    cells.append(('Status', p['statusLabel']))
    if yr: cells.append(('Year', str(yr)))
    if p.get('checkedBy'): cells.append(('Checked', p['checkedBy']))
    if p.get('coords'): cells.append(('Coordinates', p['coords']))
    body = ''.join(f'<div><small>{E(k)}</small><b>{E(v)}</b></div>' for k, v in cells)
    return (f'<div class="tb">{body}<div class="tbn" aria-hidden="true">'
            '<svg viewBox="0 0 60 60" focusable="false"><circle cx="30" cy="30" r="22"/>'
            '<path d="M30 12V48M30 12l-7 13M30 12l7 13"/><text x="30" y="58">N</text></svg></div></div>')


def spec(p):
    """Project record. Known facts only; the rest is one honest note, not five placeholders."""
    yr = pyear(p)
    rows = [('Client', p.get('client')), ('Location', p['location']), ('Type', p['type']),
            ('Status', p['statusLabel']), ('Year', str(yr) if yr else 'In progress')]
    if SHOWV and p.get('valueConsent'): rows.append(('Built value', p.get('value')))
    optional = [('Role', p.get('role')), ('Floor area', p.get('area')),
                ('Services provided', p.get('services')), ('Credits', p.get('credits'))]
    known = [r for r in rows + optional if r[1]]
    missing = [k for k, v in optional if not v]
    cells = ''.join(f'<div><small>{E(k)}</small><b>{E(v)}</b></div>' for k, v in known)
    out = f'<div class="spec">{cells}</div>'
    if missing:
        out += ('<p class="note more-detail"><strong>More detail coming.</strong> Still with the client: '
                + ', '.join(E(m.lower()) for m in missing) + '. We publish only confirmed information.</p>')
    return out


def sheet_strip(cur, R):
    """Clickable sheet index: one small tile per project. Current sheet is marked."""
    tiles = ''.join(
        f'<a class="sh{" on" if q["slug"] == cur["slug"] else ""}" href="{R}projects/{q["slug"]}.html"'
        + (' aria-current="page"' if q['slug'] == cur['slug'] else '')
        + f' aria-label="{n + 1:02d} {E(q["type"][:3].upper())} &middot; {E(q["title"])}, '
        f'{E(q["type"])} project, {E(q["location"])}">'
        f'<span>{n + 1:02d}</span> <i>{E(q["type"][:3].upper())}</i></a>'
        for n, q in enumerate(projects))
    return ('<nav class="sheetstrip" aria-label="Project sheets"><p class="sslab">Sheet index</p>'
            f'<div class="ss">{tiles}</div>'
            '<p class="ssleg">INS Institutional · COM Commercial · RES Residential · IND Industrial</p></nav>')


def related(p, n=3):
    """Three related projects: same type first, then same place, then same client."""
    others = [q for q in projects if q['slug'] != p['slug']]
    def score(q):
        s = 0
        if q['type'] == p['type']: s += 4
        if placeof(q['location']) == placeof(p['location']): s += 2
        if q.get('client') and q.get('client') == p.get('client'): s += 1
        return s
    ranked = sorted(others, key=lambda q: (-score(q), -abs((pyear(q) or YEAR) - (pyear(p) or YEAR)), q['title']))
    return ranked[:n]


def places(R):
    """Where we have built, with completed and in-progress counts kept apart."""
    g = {}
    for p in projects:
        k = placeof(p['location'])
        d = g.setdefault(k, {'done': 0, 'live': 0, 'types': set()})
        d['live' if p['status'] == 'current' else 'done'] += 1
        d['types'].add(p['type'])
    cells = ''
    for k, v in sorted(g.items(), key=lambda kv: -(kv[1]['done'] + kv[1]['live'])):
        cells += (f'<div class="place"><i>{v["done"] + v["live"]:02d}</i><b>{E(k)}</b>'
                  f'<span class="split"><em>{v["done"]} completed</em><em>{v["live"]} in progress</em></span>'
                  f'<span>{E(", ".join(sorted(v["types"])))}</span></div>')
    return ('<section class="sec tint" id="places"><div class="wrap"><h2>Where we have built.</h2>'
            '<p class="lead">Projects by place. Completed work and projects on site now are counted separately.</p>'
            f'<div class="places">{cells}</div></div></section>')


LAND = [
    "M578.6 220.2 568.1 223.9 551.8 209.5 535.3 185.5 527.2 156.8 532.4 153.2 536.4 164.4 547.9 173.0 566.1 196.8 583.9 209.6Z",
    "M431.8 169.6 412.1 172.7 406.1 183.3 366.2 201.2 346.2 201.2 293.8 179.8 296.9 168.1 330.7 173.6 351.3 170.6 357.0 152.6 362.4 151.7 366.0 171.7 387.5 168.8 398.2 155.9 419.2 142.4 415.0 120.2 437.6 119.5 445.2 125.7 444.5 146.6Z",
    "M251.3 241.6 284.9 266.3 309.4 306.3 331.0 305.0 329.5 321.7 358.6 328.1 347.3 335.2 387.3 351.1 383.1 361.9 358.2 364.6 348.9 354.8 278.5 344.9 227.8 300.1 208.2 267.2 159.1 250.7 104.1 273.9 109.0 301.7 79.4 314.6 58.2 308.3 19.3 306.8 18.0 61.2 83.4 87.1 153.0 108.7 200.0 146.9 205.7 169.1 268.5 192.4 277.6 212.4 243.0 216.5Z",
    "M475.4 132.8 463.6 142.8 447.7 106.0 409.3 77.6 382.0 66.5 392.5 57.4 412.9 68.0 441.5 85.3 470.9 113.2Z",
]

def map_section(R):
    """Outline map of Papua New Guinea. No map tiles, no external requests. Pins filter the portfolio."""
    pins = ''
    spots = [('Port Moresby', 251, 319), ('Lae', 244, 217), ('Daru', 101, 305)]
    for name, x, y in spots:
        ps = [p for p in projects if placeof(p['location']) == name]
        done = sum(1 for p in ps if p['status'] == 'completed')
        live = len(ps) - done
        cls = 'live' if live and not done else 'done'
        pins += (f'<a class="mpin {cls}" href="{R}projects.html?place={quote(name)}"'
                 f' aria-label="{name}: {done} completed, {live} in progress. Filter the portfolio">'
                 f'<circle cx="{x}" cy="{y}" r="9"/><circle class="ring" cx="{x}" cy="{y}" r="16"/>'
                 f'<text x="{x + 18}" y="{y + 5}">{name}</text></a>')
    svg = ('<svg class="pngmap" viewBox="0 0 620 420" role="group" aria-labelledby="mapT">'
           '<title id="mapT">Outline map of Papua New Guinea with pins for Port Moresby, Lae and Daru</title>'
           '<g class="mgrid" aria-hidden="true">'
           + ''.join(f'<path d="M{x} 20V400"/>' for x in (155, 310, 465))
           + ''.join(f'<path d="M20 {y}H600"/>' for y in (110, 220, 330))
           + '</g><g class="land">' + ''.join(f'<path d="{d}"/>' for d in LAND) + '</g>' + pins + '</svg>')
    return ('<section class="sec" id="map"><div class="wrap"><p class="kicker">Project map</p>'
            '<h2>Where the work is.</h2><p class="lead">Pins filter the portfolio by place. '
            'This is a schematic drawing, not a survey or a scale map.</p>'
            f'<div class="mapwrap">{svg}<div class="mleg"><p><span class="d"></span> Completed</p>'
            '<p><span class="l"></span> In progress</p><p class="mnote">Select a pin to see that place in the portfolio.</p>'
            '</div></div></div></section>')


PROCESS = [
    ('Pre-design', 'Your brief, the site details you hold, and your budget range.',
     'A written scope, a site survey, and a report on what the site allows.',
     'Confirm the site and the scope before design starts.'),
    ('Schematic design', 'Your feedback on early options, and any site constraints you know.',
     'Measured drawings and preliminary concept options.',
     'Choose one concept direction to develop.'),
    ('Design development', 'Decisions on layout, finishes and services, and your budget check.',
     'Coordinated design with structural, civil and services engineers.',
     'Freeze the design before documentation.'),
    ('Contract documentation', 'Sign-off of the design and any client-supplied reports.',
     'Construction drawings, schedules and specifications ready to build or tender.',
     'Approve the documents for approval or tender.'),
    ('Statutory approvals', 'Signed applications, fees, and any title or lease documents.',
     'Lodged drawings, responses to authority comments, and a record of approvals.',
     'Decide how to answer each comment from the authority.'),
    ('Tender and negotiation', 'Approval of the tender list or the builder you prefer.',
     'Tender documents, a comparison of returns, and a recommendation.',
     'Appoint the builder and sign the contract.'),
    ('Project management', 'Timely decisions, approvals of payment claims, and site access.',
     'Site supervision, progress reports, payment certificates and handover.',
     'Accept practical completion and close out defects.'),
]


def process_section(R):
    rows = ''
    stext = {s['title']: s['text'] for s in services}
    for n, (t, client, oti, decide) in enumerate(PROCESS, start=1):
        rows += (f'<li class="pstep"><div class="pnum"><span>{n:02d}</span></div><div class="pbody">'
                 f'<h3>{E(t)}</h3><p class="pdesc">{E(stext.get(t, ""))}</p>'
                 f'<dl><div><dt>You provide</dt><dd>{E(client)}</dd></div>'
                 f'<div><dt>We deliver</dt><dd>{E(oti)}</dd></div>'
                 f'<div><dt>Decision point</dt><dd>{E(decide)}</dd></div></dl></div></li>')
    return ('<section class="sec" id="process"><div class="wrap"><p class="kicker">How a commission runs</p>'
            '<h2>Seven stages, and what each one needs from you.</h2>'
            '<p class="lead">The stages match our seven services. You choose which stages you need. '
            'Not every project uses all seven.</p>'
            f'<ol class="process">{rows}</ol></div></section>')


def fees_section(R):
    if fees and fees.get('published') and fees.get('rows'):
        rows = ''.join(f'<tr><td>{E(r["stage"])}</td><td>{E(r["range"])}</td><td>{E(r.get("note", ""))}</td></tr>'
                       for r in fees['rows'])
        table = ('<div class="cap-tbl"><table><caption class="sr">Indicative fee ranges</caption><thead>'
                 '<tr><th scope="col">Stage</th><th scope="col">Indicative range</th><th scope="col">Note</th></tr>'
                 f'</thead><tbody>{rows}</tbody></table></div>')
    else:
        table = ('<p class="note">We do not publish fee ranges, because the same building costs a different fee '
                 'on a flat site in town and on a remote site with no road access. You get one fixed fee in writing '
                 'after the scoping call. <a class="link" href="' + R + 'brief.html">Send a short brief</a> to start.</p>')
    return ('<section class="sec tint" id="fees"><div class="wrap"><p class="kicker">Fees and programme</p>'
            '<h2>One fixed fee, quoted after scoping.</h2>'
            '<p class="lead">Indicative only until scoped: a written fee and a written programme follow the '
            'scoping call. Fees are fixed for the agreed stages, not charged by the hour.</p>' + table +
            '<div class="twocol"><div><h3>What moves the fee</h3><ul>'
            '<li>Size and complexity of the building.</li><li>How far the site is from Port Moresby.</li>'
            '<li>Number of approval authorities involved.</li><li>How much documentation and site supervision you need.</li>'
            '</ul></div><div><h3>What moves the programme</h3><ul>'
            '<li>Approval queues, which the authorities control.</li><li>Wet season access to the site.</li>'
            '<li>Lead time on imported materials.</li><li>How quickly decisions are made.</li>'
            '</ul></div></div></div></section>')


def approvals_section(R):
    ncd = ['Planning permission from the city authority for the National Capital District.',
           'Building approval for the structure and its fire and access provisions.',
           'Service connections and any land or title clearances that apply.']
    prov = ['Planning through the provincial physical planning office.',
            'Building approval through the local authority or the provincial works office.',
            'Provincial works or health requirements for institutional buildings.']
    def ul(items): return '<ul>' + ''.join(f'<li>{E(i)}</li>' for i in items) + '</ul>'
    return ('<section class="sec" id="approvals"><div class="wrap"><p class="kicker">Approvals</p>'
            '<h2>Planning and building approvals.</h2>'
            '<p class="lead">General practice, not legal advice. Requirements differ by site and by authority, '
            'so confirm the current rules with the authority before you lodge.</p><div class="twocol">'
            f'<div><h3>National Capital District</h3>{ul(ncd)}</div>'
            f'<div><h3>Provinces</h3>{ul(prov)}</div></div>'
            '<p class="note">We prepare and lodge the drawings, answer the comments and keep a record. '
            'Approval times are set by the authority, not by us. Confirm the current process and fees with the '
            'authority handling your site.</p></div></section>')


def brief_builder(R):
    step = lambda n, t: f'<p class="bstep"><span>{n}</span>{t}</p>'
    return (f'<div class="brief" id="brief"><form id="briefForm" data-wa="{E(WA)}" data-email="{E(EM)}" novalidate>'
            '<div class="bgrid">'
            f'<fieldset><legend>{step(1, "What do you want to build?")}</legend>'
            '<div class="f"><label for="br-what">Building type</label><select id="br-what" name="what">'
            + ''.join(f'<option>{E(t)}</option>' for t in PROJ_TYPES) + '</select></div>'
            '<div class="f"><label for="br-desc">In a few words</label><textarea id="br-desc" name="desc" '
            'placeholder="A three bedroom house, a warehouse with an office, a school hall"></textarea></div></fieldset>'
            f'<fieldset><legend>{step(2, "Where is the site?")}</legend>'
            '<div class="f"><label for="br-loc">Suburb, town or province</label><input id="br-loc" name="loc" type="text"></div>'
            '<div class="f"><label for="br-site">Site status</label><select id="br-site" name="site">'
            + ''.join(f'<option>{E(o)}</option>' for o in ['Land already owned', 'Looking for land', 'Lease or state land', 'Not sure yet']) + '</select></div></fieldset>'
            f'<fieldset><legend>{step(3, "What size?")}</legend>'
            '<div class="f"><label for="br-size">Approximate floor area, m2</label><input id="br-size" name="size" type="text" inputmode="numeric" placeholder="Leave empty if you do not know"></div></fieldset>'
            f'<fieldset><legend>{step(4, "What is your budget range?")}</legend>'
            '<div class="f"><label for="br-budget">Budget range</label><select id="br-budget" name="budget">'
            + ''.join(f'<option>{E(b)}</option>' for b in BUDGETS) + '</select></div></fieldset>'
            f'<fieldset><legend>{step(5, "When, and who do we reply to?")}</legend>'
            '<div class="f"><label for="br-start">Target start</label><select id="br-start" name="start">'
            + ''.join(f'<option>{E(s)}</option>' for s in STARTS) + '</select></div>'
            '<div class="g2"><div class="f"><label for="br-name">Your name</label><input id="br-name" name="name" type="text" autocomplete="name"></div>'
            '<div class="f"><label for="br-phone">Phone or email</label><input id="br-phone" name="phone" type="text" autocomplete="tel"></div></div></fieldset>'
            '</div><h2 class="sr">The brief builder</h2><div class="bout"><h3>Your brief</h3>'
            '<div class="bprogwrap"><progress id="briefProg" max="5" value="1" aria-label="Brief progress">Step 1 of 5</progress>'
            '<p id="briefStep" class="bprog" role="status" aria-live="polite">Step 1 of 5</p></div>'
            '<pre id="briefOut" tabindex="0" role="region" aria-label="Your brief" aria-live="polite" aria-atomic="true">Fill the five steps and your brief appears here.</pre>'
            '<div class="bnav"><button class="btn out" type="button" data-bstep="prev">Back</button>'
            '<button class="btn out" type="button" data-bstep="next">Next</button></div>'
            '<p class="note">Send it on WhatsApp or by email. To print it or save it as a PDF, use your browser\u2019s '
            'Print command (Ctrl+P, or Command+P on a Mac) and choose Save as PDF. This page does not print by itself.</p>'
            '<div class="ways"><button class="btn out" type="button" data-brief="wa">Send on WhatsApp</button>'
            '<button class="btn out" type="button" data-brief="email">Send by email</button>'
            '<button class="btn out" type="button" data-brief="copy">Copy brief</button>'
            '<button class="btn out" type="button" data-brief="clear">Clear the brief</button></div>'
            '<p id="briefMsg" class="msg" role="status" aria-live="polite"></p></div></form></div>')
