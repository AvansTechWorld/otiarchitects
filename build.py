#!/usr/bin/env python3
"""Builds the Oti Architects site from content/*.json into dist/.

Usage: python3 build.py     build, then run every safety check (exit code 1 on any failure)
Pure standard library. Images come from tools/make_images.py and are committed.
"""
import os, re, sys, shutil, json, datetime, gzip
from html.parser import HTMLParser
from core import *  # noqa: F401,F403  (shared components and data)
import core

INSURANCE_EXPIRY = datetime.date.fromisoformat(site.get('insuranceReview', '2027-02-28'))

# ---------------------------------------------------------------- validation
def need(d, keys, where):
    for k in keys:
        if k not in d or d[k] in (None, ''):
            if k in ('alt',): continue
            errors.append(f'{where}: missing "{k}"')

slugs = set()
for p in projects:
    need(p, ['slug', 'title', 'type', 'location', 'status', 'statusLabel', 'value', 'image', 'alt'],
         f'projects.json ({p.get("slug", "?")})')
    if p.get('slug') in slugs: errors.append(f'projects.json: duplicate slug {p.get("slug")}')
    slugs.add(p.get('slug'))
    if p.get('status') not in ('current', 'completed'):
        errors.append(f'projects.json ({p.get("slug")}): status must be "current" or "completed"')
    if not os.path.exists(f'{S}/assets/images/{p.get("image")}'):
        errors.append(f'projects.json ({p.get("slug")}): image {p.get("image")} not found')
    if not os.path.exists(f'{S}/assets/images/og/{os.path.splitext(str(p.get("image")))[0]}.jpg'):
        warnings.append(f'no social card for {p.get("slug")}: run python3 tools/make_images.py')
for t in team:
    need(t, ['name', 'role', 'bio'], f'team.json ({t.get("name", "?")})')
    if t.get('img') and not os.path.exists(f'{S}/assets/images/{t["img"]}'):
        errors.append(f'team.json ({t["name"]}): image {t["img"]} not found')
for c in clients:
    if c.get('logo') and not any(os.path.exists(f'{S}/assets/images/{pre}{c["logo"]}')
                                 for pre in ('', 'clients/')):
        errors.append(f'clients.json ({c.get("name")}): logo {c["logo"]} not found')

# content-review reminders
try:
    ins = datetime.date.fromisoformat(site.get('insuranceReview', ''))
    if ins < datetime.date.today() + datetime.timedelta(days=60):
        warnings.append(f'CONTENT REVIEW: insurance certificates expire {ins:%B %Y}. '
                        'Ask Oti Architects for current certificates and update content/site.json.')
except ValueError:
    warnings.append('content/site.json: set "insuranceReview" to the insurance expiry date (YYYY-MM-DD).')
if site.get('showValues', True):
    hidden = sum(1 for p in projects if p.get('value') and not p.get('valueConsent'))
    if hidden:
        warnings.append(f'{hidden} project values are hidden until that client gives written consent '
                        '(projects.json "valueConsent").')
if not EP:
    warnings.append('No form service key set (formEndpoint/formKey): the enquiry form falls back to '
                    'WhatsApp and email. See README, "Turn on the form".')
missing_story = [p['slug'] for p in projects if not (p.get('story') or {}).get('brief')]
if missing_story:
    warnings.append(f'{len(missing_story)} projects have no supplied story. They show no story text rather than '
                    'an invented one. Template: content/project-story-template.md')

if errors:
    print('\n'.join('ERROR ' + e for e in errors)); sys.exit(1)

# ---------------------------------------------------------------- page writer
def page(path, title, desc, body, cur=None, home=False, og='site', ogalt=None, ld=''):
    R = BASE if path == '404.html' else '../' * path.count('/')
    out = f'{DIST}/{path}'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(
        head(path, title, desc, R, home=home, og=og, ogalt=ogalt, ld=ld)
        + header(R, cur or path) + body(R) + footer(R))
    pages.append(path)


# ---------------------------------------------------------------- home
def facts_html():
    out = ''
    for f in site['facts']:
        since = f' data-since="{f["since"]}"' if f.get('since') else ''
        out += f'<div class="fact"><b{since}>{E(f["b"])}</b><span>{E(f["s"])}</span></div>'
    return out


def gallery(R):
    fp = [p for p in projects if p.get('featured')]
    slides = ''.join(
        f'<a class="slide" href="{R}projects/{p["slug"]}.html">'
        f'{img(p["image"], p["alt"], R, lazy=(i > 0), sizes="(max-width:700px) 88vw, 42vw")}'
        f'<div class="cap"><p class="meta"><span class="ref">{i + 1:02d} / {len(fp):02d}</span>'
        f'<span>{E(p["type"])}</span><span>{E(p["statusLabel"])}</span></p><h3>{E(p["title"])}</h3>'
        f'<p class="where">{E(p["location"])}</p></div></a>' for i, p in enumerate(fp))
    more = (f'<a class="slide more" href="{R}projects.html"><div class="mo"><p class="meta">Full portfolio</p>'
            f'<h3>All {len(projects)} projects, in one index.</h3><p class="where">{E(site.get("workNote", ""))}</p>'
            '<span class="btn light">View all projects</span></div></a>')
    return ('<section class="sec work"><div class="wrap"><div class="sh"><div><h2>Selected work.</h2>'
            f'<p class="note">Four projects, one from each sector we build in.</p></div>'
            f'<a class="link" href="{R}projects.html">View all projects</a></div></div>'
            f'<div class="gal" id="gal" tabindex="0" role="region" aria-label="Selected projects, scroll sideways">'
            f'{slides}{more}</div><div class="wrap"><div class="gal-bar"><div class="gal-ctl">'
            '<button type="button" id="galPrev">Previous project</button>'
            '<button type="button" id="galNext">Next project</button></div>'
            '<div class="gal-prog" aria-hidden="true"><span id="galBar"></span></div>'
            f'<p class="gal-count" id="galCount">01 / {len(fp):02d}</p></div></div></section>')


def marquee():
    items = list(site['sectors']) + list(dict.fromkeys(placeof(p['location']) for p in projects))
    one = ''.join(f'<span>{E(t)}</span><i></i>' for t in items)
    return f'<div class="marq" aria-hidden="true"><div class="trk"><div class="set">{one}</div><div class="set">{one}</div></div></div>'


DESIGN = [
    ('Ventilation first', 'Port Moresby is hot and humid all year. We plan openings on two sides of a room so air '
     'moves through, and we keep ceilings high enough for warm air to rise away from people.'),
    ('Roofs made for heavy rain', 'Tropical downpours are short and heavy. A pitched roof sheds water fast, and deep '
     'overhangs keep rain off walls, windows and doors. Gutters and downpipes are sized for the wet season.'),
    ('Cyclone and seismic awareness', 'PNG sits on active faults and in a cyclone region. We keep structures simple, '
     'tied together and braced, and we take advice from structural engineers on every non-trivial building.'),
    ('Flood-aware siting', 'We look at how water moves across a site before we place a building. Floor levels, '
     'drainage and the route to the road matter more than the view in the wet season.'),
    ('Durable local materials', 'Materials that are available, repairable and suited to the climate last longer than '
     'imported finishes that need a specialist to fix them. We say where a cheaper material is the better choice.'),
    ('Cost-conscious construction', 'A clear brief and a complete drawing set cost less than changes on site. We build '
     'in allowances for the wet season and for the lead time on imported items.'),
]


def home(R):
    h = site['hero']
    done = sum(1 for p in projects if p['status'] == 'completed')
    live = sum(1 for p in projects if p['status'] == 'current')
    nav = [('ch-hero', 'Hero'), ('ch-since', 'Since 1996'), ('ch-work', 'Selected work'),
           ('ch-climate', 'Climate'), ('ch-services', 'Services and process'), ('ch-contact', 'Contact')]

    def poster(n, alt):
        return (f'<img class="cine-poster" src="{R}assets/images/posters/ch-{n}.jpg" alt="{E(alt)}" '
                f'width="1200" height="630" loading="{"eager" if n == 1 else "lazy"}" decoding="async">')

    nav_html = ''.join(f'<button type="button" class="cbtn" data-go="{i}">{E(l)}</button>' for i, l in nav)
    facts = [('Founded 1996', 'Independent and PNG-run'), ('40 years of practice', 'Managing Director'),
             (f'{done} completed projects', 'In the portfolio'), (f'{live} projects in progress', 'On site now'),
             ('100% nationally owned', 'Independent and PNG-run')]
    facts_html = ''.join(f'<div class="fact"><b>{E(b)}</b><span>{E(s)}</span></div>' for b, s in facts)

    work = ''.join(
        f'<li><a href="{R}projects/{p["slug"]}.html" data-p="{i}"><b>{E(p["title"])}</b>'
        f'<span>{E(p["location"])} &middot; {E(p["statusLabel"])} &middot; {E(date_label(p))}</span></a></li>'
        for i, p in enumerate(projects))
    labels = ''.join(
        f'<span class="cine-callout cine-proj" data-pt="p{i}" aria-hidden="true">'
        f'<b>{E(p["title"])}</b><i>{E(p["location"])}</i>'
        f'<em>{E(p["statusLabel"])} &middot; {E(date_label(p))}</em></span>'
        for i, p in enumerate(projects))

    climate = ''.join(f'<li><b>{E(t)}</b> {E(d)}</li>' for t, d in DESIGN)
    stages = ''
    for i, sv in enumerate(services):
        stages += (f'<li><span class="n">{i + 1:02d}</span><div><h3>{E(sv["title"])}</h3><p>{E(sv["text"])}</p>'
                   f'<p class="cine-role"><b>You provide:</b> {E(sv.get("you", ""))} '
                   f'<b>We deliver:</b> {E(sv.get("deliver", sv["text"]))} '
                   f'<b>Decision point:</b> {E(sv.get("decision", ""))}</p></div></li>')
    wa_link = (f'<a href="{WA}" target="_blank" rel="noopener" data-wa="{E(WA)}">WhatsApp</a>' if WA else '')
    faq = faq_section(R, limit=5)

    return ('<div class="cine" id="cine" data-cine>'
            '<div class="cine-pin" aria-hidden="true"><canvas id="cineCanvas" aria-hidden="true"></canvas></div>'
            f'<nav class="cine-nav" aria-label="Chapters"><div class="cine-btns">{nav_html}</div>'
            '<p class="cine-pos" id="cinePos" role="status" aria-live="polite">Chapter 1 of 6: Hero</p></nav>'
            # 1 hero
            '<section class="cine-ch" id="ch-hero" data-chapter="0" data-name="Hero" aria-labelledby="ch-hero-t">'
            + poster(1, 'Illustrative wireframe building on a structural grid at night') +
            '<div class="cine-panel">'
            f'<p class="kicker">Architects in {E(CITY)}, Papua New Guinea</p>'
            '<h1 id="ch-hero-t">Oti Architects</h1>'
            '<p class="cine-tag">Architects &amp; Project Managers</p>'
            f'<p class="lead">{E(h["sub"])}</p><div class="actions">'
            f'<a class="btn" href="{R}contact.html#enquire" data-enqopen>Start a project</a>'
            f'<a class="btn line" href="tel:{PH_TEL}">Call {PH_DISP}</a></div></div>'
            '<span class="cine-callout" data-pt="mark" aria-hidden="true">Since 1996</span></section>'
            # 2 since 1996
            '<section class="cine-ch" id="ch-since" data-chapter="1" data-name="Since 1996" aria-labelledby="ch-since-t">'
            + poster(2, 'Illustrative building with dimension lines at first light') +
            '<div class="cine-panel wide"><h2 id="ch-since-t">Since 1996.</h2>'
            '<p class="lead">Founded on 8 February 1996. Nationally owned and based in Port Moresby, with work across '
            'the country.</p>'
            f'<div class="facts cine-facts"><div class="wrap">{facts_html}</div></div></div>'
            '<span class="cine-callout" data-pt="dim" aria-hidden="true">Founded 1996</span></section>'
            # 3 work
            '<section class="cine-ch" id="ch-work" data-chapter="2" data-name="Selected work" aria-labelledby="ch-work-t">'
            + poster(3, 'Illustrative row of twelve massing models') +
            '<div class="cine-panel wide"><h2 id="ch-work-t">Selected work.</h2>'
            '<p class="lead">Twelve projects across residential, commercial, industrial and institutional work. '
            'Select one for its record.</p>'
            f'<ul class="cine-work">{work}</ul>'
            '<p class="note">The models in the scene are illustrative block massing, not the design of any project.</p>'
            f'<p><a class="link" href="{R}projects.html">View all projects</a></p></div>{labels}</section>'
            # 4 climate
            '<section class="cine-ch" id="ch-climate" data-chapter="3" data-name="Climate" aria-labelledby="ch-climate-t">'
            + poster(4, 'Illustrative building in tropical rain with deep roof overhangs') +
            '<div class="cine-panel"><h2 id="ch-climate-t">Designed for this climate.</h2>'
            '<p class="lead">Not a promise about any one site. Every project gets its own survey, engineers and '
            'approvals.</p>'
            f'<ul class="cine-list">{climate}</ul>'
            f'<p><a class="link" href="{R}about.html#design">How we design for PNG</a></p></div>'
            '<span class="cine-callout" data-pt="rain" aria-hidden="true">Deep roof overhangs</span>'
            '<span class="cine-callout" data-pt="vent" aria-hidden="true">Cross-ventilation</span>'
            '<span class="cine-callout" data-pt="floor" aria-hidden="true">Flood-aware floor level</span></section>'
            # 5 services
            '<section class="cine-ch" id="ch-services" data-chapter="4" data-name="Services and process" aria-labelledby="ch-services-t">'
            + poster(5, 'Illustrative building with service stages lit in sequence') +
            '<div class="cine-panel wide"><h2 id="ch-services-t">Services and process.</h2>'
            '<p class="lead">Seven stages from brief to handover. One fixed fee, quoted after scoping.</p>'
            f'<ol class="cine-stages">{stages}</ol>'
            f'<p><a class="link" href="{R}services.html">How the seven stages run</a></p></div>'
            '<span class="cine-callout" data-pt="stage" aria-hidden="true">One fixed fee, quoted after scoping</span>'
            '</section>'
            # 6 contact
            '<section class="cine-ch" id="ch-contact" data-chapter="5" data-name="Contact" aria-labelledby="ch-contact-t">'
            + poster(6, 'Illustrative building at dusk, wide view') +
            '<div class="cine-panel"><h2 id="ch-contact-t">Have a project in mind?</h2>'
            '<p class="lead">Tell us what you want to build, where, and when. We reply by phone or email.</p>'
            '<div class="actions"><a class="btn" href="' + R + 'contact.html#enquire" data-enqopen>Start a project</a>'
            '<button class="btn line" type="button" data-book>Book a scoping call</button></div>'
            f'<p class="cine-contact"><a href="tel:{PH_TEL}">Call {PH_DISP}</a> &middot; '
            f'<a href="mailto:{EM}">{EM}</a> &middot; {wa_link}</p>'
            f'<p class="note">{E(site["postal"])} &middot; {E(HOURS)}</p></div>'
            '<span class="cine-callout" data-pt="contact" aria-hidden="true">Port Moresby</span></section>'
            '</div>'
            '<script type="module" src="' + R + 'assets/js/scene.js"></script>'
            + f'<section class="sec tint"><div class="wrap"><p class="kicker">Clients</p>'
            f'<h2>Clients we have worked for.</h2>{clients_html(R)}</div></section>'
            + faq)


def clients_html(R):
    cells = []
    for c in clients:
        lg = client_logo(c)
        if lg:
            art = f'<span class="lg">{img(lg, "", R)}</span>'
        else:
            ini = (c.get('initials') or '').strip() or ''.join(w[0] for w in c['name'].split()[:2])
            art = f'<span class="lg mono" aria-hidden="true">{E(ini.upper())}</span>'
        cells.append(f'<li class="client">{art}<span class="nm">{E(c["name"])}</span></li>')
    return '<ul class="clients">' + ''.join(cells) + '</ul>'


def client_logo(c):
    l = (c.get('logo') or '').strip()
    if l:
        for pre in ('', 'clients/'):
            if os.path.exists(f'{S}/assets/images/{pre}{l}'): return pre + l
    for ext in ('svg', 'png', 'webp', 'jpg', 'jpeg'):
        f = f'clients/{re.sub(r"[^a-z0-9]+", "-", c["name"].lower()).strip("-")}.{ext}'
        if os.path.exists(f'{S}/assets/images/{f}'): return f
    return ''


LEAD = lambda t: '<p class="lead">' + E(t) + '</p>'

page('index.html', f'{SHORT} | Architects in {CITY}, Papua New Guinea',
     f'Nationally owned architects and project managers in {CITY}. Residential, commercial, industrial and '
     'institutional buildings across PNG since 1996.',
     home, home=True, og='lae-central', ogalt='Lae Central Complex, designed by Alama Oti')

# ---------------------------------------------------------------- about
def design_section():
    cells = ''.join(f'<div class="dfp"><h3>{E(t)}</h3><p>{E(p)}</p></div>' for t, p in DESIGN)
    return ('<section class="sec tint" id="design"><div class="wrap"><p class="kicker">Design for PNG</p>'
            '<h2>Building for this climate and this country.</h2>'
            '<p class="lead">General practice, not a promise about any one site. Every project gets its own survey, '
            f'engineers and approvals.</p><div class="dfps">{cells}</div></div></section>')


def about(R):
    tl = ''.join(f'<li><b>{E(t["y"])}</b>{E(t["t"])}</li>' for t in site['timeline'])
    cr = ''.join(f'<div><b>{E(c["b"])}</b>{E(c["t"])}</div>' for c in site['credentials'])
    fig = (f'<figure class="fig">{img("atrium.jpg", "Glazed barrel-vault atrium in an Oti project", R)}'
           f'{img("workers-mutual.jpg", "Workers Mutual Centre, Gordons, Port Moresby", R, "ins")}</figure>')
    return (seo_ld() + crumb_ld(R, [('About', 'about.html')])
            + PH(R, 'About', f'About {NAME}.',
                 f'A nationally owned architectural design and project management firm, founded {FOUNDED}.',
                 trail=[('About', None)])
            + '<section class="sec"><div class="wrap"><div class="split"><div><h2>Working together.</h2>'
            f'{"".join(LEAD(t) for t in site["about"])}<div class="sectors">'
            f'{"".join(f"<span>{E(s)}</span>" for s in site["sectors"])}</div></div>{fig}</div>'
            f'<ol class="tl" aria-label="Milestones">{tl}</ol></div></section>'
            f'<div class="band"><div class="wrap"><blockquote>{E(site["quote"])}</blockquote>'
            f'<cite>{E(NAME)}</cite></div></div>'
            '<section class="sec"><div class="wrap"><h2>Registered and insured.</h2>'
            f'<div class="creds">{cr}</div>'
            f'<p class="note">Registration numbers are printed above. Current certificates are supplied with each '
            f'tender response. <a class="link" href="{R}capability.html">Capability statement</a></p></div></section>'
            + design_section() + cta(R))

page('about.html', f'About | {NAME}',
     f'{NAME} is a nationally owned architecture and project management firm founded in {CITY} in {FOUNDED}.',
     about, og='workers-mutual', ogalt='Workers Mutual Centre, Gordons, Port Moresby')


# ---------------------------------------------------------------- services
def services_page(R):
    return (seo_ld() + crumb_ld(R, [('Services', 'services.html')])
            + PH(R, 'Services', 'Services and stages.',
                 'Seven stages, from first brief to handover. You choose which stages you need.',
                 trail=[('Services', None)])
            + process_section(R) + fees_section(R) + approvals_section(R)
            + cta(R, h='Not sure which stages you need?',
                  t='A scoping call sets the stages with you, then one fixed fee in writing.'))

page('services.html', f'Services and stages | {NAME}',
     f'The seven services of {NAME}: pre-design, schematic design, design development, documentation, approvals, '
     'tender and project management, with fees and approvals guidance.',
     services_page, og='aquatic', ogalt='Koroboro Aquatic Centre, Boroko, Port Moresby')


# ---------------------------------------------------------------- projects
def plist(R):
    types = ['Residential', 'Commercial', 'Industrial', 'Institutional']
    chips = ('<button class="chip on" type="button" data-f="all" aria-pressed="true">All types</button>'
             + ''.join(f'<button class="chip" type="button" data-f="{t.lower()}" aria-pressed="false">{t}</button>'
                       for t in types))
    views = ('<div class="vt" role="group" aria-label="View"><button class="chip on" type="button" data-v="grid" '
             'aria-pressed="true">Images</button><button class="chip" type="button" data-v="list" '
             'aria-pressed="false">Index</button></div>')
    places_ = list(dict.fromkeys(pplace(p) for p in projects))
    years = sorted({pyear(p) for p in projects if pyear(p)}, reverse=True)
    sel = lambda i, lab, opts: (f'<label class="fsel" for="{i}"><span>{lab}</span><select id="{i}">'
                                + ''.join(opts) + '</select></label>')
    filters = ('<div class="filters">'
               + sel('fPlace', 'Location', ['<option value="">All locations</option>']
                     + [f'<option value="{E(k)}">{E(k)}</option>' for k in places_])
               + sel('fStatus', 'Status', ['<option value="">Any status</option>', '<option value="current">In progress</option>',
                                           '<option value="completed">Completed</option>'])
               + sel('fYear', 'Year', ['<option value="">Any year</option>'] + [f'<option value="{y}">{y}</option>' for y in years])
               + sel('fSort', 'Sort', ['<option value="new">Newest first</option>', '<option value="old">Oldest first</option>',
                                       '<option value="az">Title, A to Z</option>'])
               + '<button class="link" type="button" id="fReset">Clear filters</button>'
               + '</div>')

    def row(p, i):
        live = p['status'] == 'current'
        ry = pyear(p)
        return (f'<a class="row" href="{R}projects/{p["slug"]}.html" data-t="{p["type"].lower()}" '
                f'data-p="{E(pplace(p).lower())}" data-s="{p["status"]}" data-y="{ry or ""}" '
                f'data-title="{E(p["title"].lower())}">{img(p["image"], p["alt"], R, "th")}'
                f'<span class="ref">{i + 1:02d}</span><span class="tt"><h3>{E(p["title"])}</h3>'
                f'<small>{E(p["location"])}</small></span><span class="ty">{E(p["type"])}</span>'
                f'<span class="stx{" live" if live else ""}">{E(p["statusLabel"])}</span></a>')

    return (crumb_ld(R, [('Projects', 'projects.html')])
            + PH(R, 'Projects', 'Projects.',
                 'Completed and current work across Port Moresby, Lae and Western Province. Select a project for '
                 'its record.', trail=[('Projects', None)])
            + '<section class="sec"><div class="wrap"><div class="bar2">'
            f'<div class="chips" role="group" aria-label="Filter projects by type">{chips}</div>{views}</div>'
            + filters + '<p class="fnote" id="fNote"></p><p id="count" class="sr" aria-live="polite"></p>'
            + f'<h2 class="sr">All projects</h2><div class="grid" id="vGrid">'
            + ''.join(card(p, i, R) for i, p in enumerate(projects))
            + f'</div><div class="idx" id="vList" hidden>{"".join(row(p, i) for i, p in enumerate(projects))}</div>'
            + '<p class="empty" id="empty" hidden>No projects match those filters. '
              'Use Clear filters to show all projects.</p></div></section>'
            + map_section(R) + cta(R))

page('projects.html', f'Projects | {NAME}',
     f'Completed and current projects by {NAME} across Port Moresby, Lae and Western Province.',
     plist, og='biscuit-lae', ogalt='Lae Biscuit Co. factory, Lae')


def project_body(p, i):
    def body(R):
        prev = projects[i - 1]; nxt = projects[(i + 1) % len(projects)]
        yr = pyear(p)
        story = p.get('story') or {}
        story_html = ''
        if story.get('brief'):
            parts = [('Brief', story.get('brief')), ('Response', story.get('response')), ('Outcome', story.get('outcome'))]
            story_html = ('<section class="story"><h2>The project in three sentences.</h2>'
                          + ''.join(f'<p><strong>{k}.</strong> {E(v)}</p>' for k, v in parts if v) + '</section>')
        ld = ''
        if URL:
            d = {"@context": "https://schema.org", "@type": "CreativeWork", "name": p['title'],
                 "about": p['type'] + ' project', "locationCreated": {"@type": "Place", "name": p['location']},
                 "creator": {"@type": "Organization", "name": NAME, "url": URL + '/'},
                 "url": f'{URL}/projects/{p["slug"]}.html'}
            if yr: d['dateCreated'] = str(yr)
            if p.get('client'): d['sponsor'] = {"@type": "Organization", "name": p['client']}
            ld = '<script type="application/ld+json">' + json.dumps(d).replace('<', '\\u003c') + '</script>'
        return (ld + crumb_ld(R, [('Projects', 'projects.html'), (p['title'], f'projects/{p["slug"]}.html')])
                + PH(R, f'Projects / {E(p["title"])}', E(p['title']),
                     f'{E(p["type"])} project in {E(p["location"])}.',
                     trail=[('Projects', 'projects.html'), (p['title'], None)])
                + sheet_strip(p, R)
                + f'<section class="sec"><div class="wrap"><figure class="sheet">{img(p["image"], p["alt"], R, lazy=False, sizes="(max-width:900px) 94vw, 70vw")}'
                + annotations(p, R) + '</figure>'
                + title_block(p, i) + '<h2>Project record.</h2>' + spec(p) + story_html
                + '<nav class="pn" aria-label="Other projects">'
                f'<a class="link prv" href="{R}projects/{prev["slug"]}.html">Previous: {E(prev["title"])}</a>'
                f'<a class="nextp" href="{R}projects/{nxt["slug"]}.html">{img(nxt["image"], "", R)}'
                f'<span class="lbl">Next project &middot; {(i + 1) % len(projects) + 1:02d} / {len(projects):02d}</span>'
                f'<b>{E(nxt["title"])}</b></a></nav>'
                + '</div></section>'
                + '<section class="sec tint"><div class="wrap"><h2>Related projects.</h2>'
                + f'<div class="grid">{"".join(card(q, projects.index(q), R) for q in related(p))}</div>'
                + '</div></section>' + cta(R))
    return body


for i, p in enumerate(projects):
    page(f'projects/{p["slug"]}.html', f'{p["title"]} | {NAME}',
         f'{p["title"]}, {p["type"].lower()} project in {p["location"]} by {NAME}.',
         project_body(p, i), cur='projects.html', og=os.path.splitext(p['image'])[0], ogalt=p['alt'])


# ---------------------------------------------------------------- team
def tpage(R):
    photos = all((t.get('img') or '').strip() for t in team)
    def person(t):
        if photos and t.get('img'):
            art = img(t['img'],
                      f'{t["name"]}, {t["role"]}', R, 'face',
                      sizes='(max-width:700px) 40vw, 220px')
        else:
            ini = t.get('initials') or ''.join(w[0] for w in t['name'].split()[:2])
            art = f'<span class="face mono" aria-hidden="true">{E(ini.upper())}</span>'
        facts = ''
        if t.get('quals'): facts += f'<li><span>Qualification</span>{E(t["quals"])}</li>'
        if t.get('years'): facts += f'<li><span>Experience</span>{E(t["years"])}</li>'
        if t.get('registration'): facts += f'<li><span>Registration</span>{E(t["registration"])}</li>'
        return (f'<article class="person">{art}<div><h3>{E(t["name"])}</h3>'
                f'<p class="role">{E(t["role"])}</p><p>{E(t["bio"])}</p>'
                + (f'<ul class="pfacts">{facts}</ul>' if facts else '') + '</div></article>')
    return (seo_ld() + crumb_ld(R, [('Team', 'team.html')])
            + PH(R, 'Team', 'Our team.', 'Registered architects and graduates, working together on every project.',
                 trail=[('Team', None)])
            + '<section class="sec"><div class="wrap"><h2 class="sr">Team members</h2><div class="team">'
            + ''.join(person(t) for t in team) + '</div>'
            '<p class="note">Years of experience are shown only where Oti Architects confirmed them.</p>'
            '</div></section>' + cta(R))

page('team.html', f'Team | {NAME}', f'Meet the architects of {NAME}, {CITY}.', tpage, og='site')


# ---------------------------------------------------------------- careers
def careers_page(R):
    c = load('careers')
    places = c.get('places') or []
    if places:
        body = '<ul>' + ''.join(f'<li><strong>{E(p["title"])}</strong>'
                                + (f' {E(p["text"])}' if p.get('text') else '') + '</li>' for p in places) + '</ul>'
    else:
        body = '<p class="lead">No attachment or graduate places are listed at this time.</p>'
    send = ''.join(f'<li>{E(s)}</li>' for s in c.get('send', []))
    return (crumb_ld(R, [('Careers', 'careers.html')])
            + PH(R, 'Careers', 'Attachment and graduate places.',
                 'For students and graduates who want to work on buildings in Papua New Guinea.',
                 trail=[('Careers', None)])
            + '<section class="sec"><div class="wrap prose">'
            + '<h2>Current places</h2>' + body
            + f'<p class="note">{E(c.get("note", ""))}</p>'
            + '<h2>What to send</h2><ul>' + send + '</ul>'
            + f'<p>Send your application to <a href="mailto:{EM}">{EM}</a>. Tell us the course, the dates you '
              'need, and the kind of building you want to work on.</p>'
            '<p>No place listed? Send a general expression of interest anyway. We keep it on file and contact '
            'you when a place fits.</p>'
            + f'<p class="note">Last reviewed {E(c.get("updated", ""))}. This page lists a place only after '
              'Oti Architects has confirmed it.</p>'
            + '</div></section>' + cta(R))


page('careers.html', f'Careers and attachment | {NAME}',
     f'Attachment and graduate places at {NAME} in {CITY}, and what to send with an application.',
     careers_page, og='site')


# ---------------------------------------------------------------- contact
def cpage(R):
    ph_ = ' / '.join(f'<a href="tel:{p["tel"]}">{p["label"]}</a>' for p in site['phones'])
    return (seo_ld() + crumb_ld(R, [('Contact', 'contact.html')])
            + PH(R, 'Contact', 'Contact us.',
                 'Tell us about your project, its location and your timeline. We reply by phone or email.',
                 trail=[('Contact', None)])
            + '<section class="sec" id="enquire"><div class="wrap split2"><div>'
            '<h2>Send an enquiry.</h2><p class="lead">A few details are enough.</p>'
            + enquiry_form('c', R) + '</div><div class="cdwrap"><h2>Or contact us directly.</h2>'
            f'<ul class="cd"><li><small>Email</small><a href="{MAIL}"{ENQ}>{EM}</a> '
            f'<button class="cp" type="button" data-mpchoose>Choose Gmail, Outlook or app</button></li>'
            f'<li><small>Phone</small>{ph_}</li><li><small>Hours</small><strong>{E(HOURS)}</strong></li>'
            f'<li><small>Postal</small><strong>{E(site["postal"])}</strong></li>'
            f'<li><small>WhatsApp</small><a href="{WA}" target="_blank" rel="noopener">Message us on WhatsApp</a></li>'
            '</ul><p class="note">For a tender or a quotation, the '
            f'<a class="link" href="{R}capability.html">capability statement</a> has the registrations and project list.</p>'
            '</div></div></section>' + faq_section(R) + locations_html(R))

page('contact.html', f'Contact | {NAME}',
     f'Contact {NAME} in {CITY}: phone, email, WhatsApp or the enquiry form.', cpage, og='site')

# ---------------------------------------------------------------- brief
def brief_page(R):
    return (crumb_ld(R, [('Brief builder', 'brief.html')])
            + PH(R, 'Brief builder', 'Build a short brief.',
                 'Five steps, one page. Send it on WhatsApp or by email, or print it and save it as a PDF.',
                 trail=[('Brief builder', None)])
            + '<section class="sec"><div class="wrap">' + brief_builder(R) + '</div></section>'
            + cta(R, h='Prefer to talk it through?', brief=False,
                  t='Book a scoping call and we will fill the brief with you.'))

page('brief.html', f'Brief builder | {NAME}',
     'Build a one-page project brief for Oti Architects in five steps, then send it on WhatsApp or by email.',
     brief_page, og='site')


# ---------------------------------------------------------------- accessibility
def accessibility(R):
    return (crumb_ld(R, [('Accessibility', 'accessibility.html')])
            + PH(R, 'Accessibility', 'Accessibility statement.',
                 f'Last reviewed {datetime.date.today():%d %B %Y}.',
                 trail=[('Accessibility', None)])
            + '<section class="sec"><div class="wrap prose">'
            '<h2>What we aim for</h2>'
            '<p>This website targets WCAG 2.2 level AA. The content works without JavaScript, with the keyboard '
            'only, at 200% and 400% zoom, at 320 px wide, and in a forced-colours mode.</p>'
            '<h2>What we test</h2><ul>'
            '<li>axe-core and Pa11y on every page, at desktop and phone widths.</li>'
            '<li>Keyboard only: tab order, visible focus, Escape in every dialog, no keyboard traps.</li>'
            '<li>Reflow at 320 px and at 400% zoom, and a text-spacing override.</li>'
            '<li>Colour contrast for every text and background pair, and 3:1 for focus rings and controls.</li>'
            '<li>Screen readers: NVDA and VoiceOver, plus TalkBack on Android.</li></ul>'
            '<h2>Known gaps</h2><ul>'
            '<li>The site has not yet been tested on a physical iOS or Android device by Oti Architects.</li>'
            '<li>The drawing layer on project pages is decorative and hidden from assistive technology. '
            'No information depends on it.</li>'
            '<li>The Tok Pisin line is displayed with its language marked. A full translation is not published '
            'until a speaker reviews it.</li>'
            '<li>Some photographs are supplied by the client and may lack a detailed description of the view. '
            'Alternative text names the building and place.</li></ul>'
            '<h2>If something blocks you</h2>'
            f'<p>Email <a href="mailto:{EM}">{EM}</a> or call <a href="tel:{PH_TEL}">{PH_DISP}</a>. Tell us the '
            'page and what happened, and we will send the information another way and fix the page.</p>'
            '<p class="note">This statement is reviewed at each site update. It is not a certificate.</p>'
            '</div></section>')


page('accessibility.html', f'Accessibility | {NAME}',
     f'Accessibility statement for the {NAME} website: target, tests, known gaps and contact route.',
     accessibility, og='site')


# ---------------------------------------------------------------- insights
INSIGHTS = load('insights')
INS_DATE = datetime.date.today()
INS_LABEL = f'{INS_DATE:%b %Y}'
INS_ISO = INS_DATE.isoformat()


def insight_ld(a):
    d = {"@context": "https://schema.org", "@type": "Article", "headline": a['title'],
         "description": a['summary'], "datePublished": INS_ISO, "dateModified": INS_ISO,
         "inLanguage": "en", "author": {"@type": "Organization", "name": NAME},
         "publisher": {"@type": "Organization", "name": NAME}}
    if URL: d['mainEntityOfPage'] = f'{URL}/insights/{a["slug"]}.html'
    return '<script type="application/ld+json">' + json.dumps(d).replace('<', '\\u003c') + '</script>'


def insights_page(R):
    cards = ''.join(
        f'<article class="ins"><p class="kicker">{i + 1:02d} &middot; {INS_LABEL}</p>'
        f'<h3><a href="{R}insights/{a["slug"]}.html">{E(a["title"])}</a></h3>'
        f'<p>{E(a["summary"])}</p>'
        f'<p><a class="link" href="{R}insights/{a["slug"]}.html">Read the note</a></p></article>'
        for i, a in enumerate(INSIGHTS))
    return (seo_ld() + crumb_ld(R, [('Insights', 'insights.html')])
            + PH(R, 'Insights', 'Notes on building in PNG.',
                 'Three short notes from current practice: choosing an architect, approvals in the capital, and '
                 'building in the provinces.', trail=[('Insights', None)])
            + f'<section class="sec"><div class="wrap"><h2 class="sr">Notes</h2><div class="insg">{cards}</div></div></section>' + cta(R))


def insight_body(i):
    def body(R):
        a = INSIGHTS[i]
        prev = INSIGHTS[i - 1]; nxt = INSIGHTS[(i + 1) % len(INSIGHTS)]
        secs = ''.join(f'<h2>{E(s["h"])}</h2><p>{E(s["p"])}</p>' for s in a['sections'])
        return (insight_ld(a) + crumb_ld(R, [('Insights', 'insights.html'),
                                            (a['title'], f'insights/{a["slug"]}.html')])
                + PH(R, f'Insights / {E(a["title"])}', E(a['title']), E(a['summary']),
                     trail=[('Insights', 'insights.html'), (a['title'], None)])
                + '<section class="sec"><div class="wrap prose arts"><article class="art">'
                + f'<p class="meta"><span class="ref">Note {i + 1:02d}</span><span>Published {INS_LABEL}</span>'
                  f'<span>Last reviewed {INS_LABEL}</span></p>'
                + secs
                + '<p class="note">General practice for Papua New Guinea. It is not advice about a particular '
                  'site. Ask us about your project.</p></article>'
                + f'<nav class="pn" aria-label="More notes">'
                  f'<a class="link prv" href="{R}insights/{prev["slug"]}.html">Previous: {E(prev["title"])}</a>'
                  f'<a class="link" href="{R}insights/{nxt["slug"]}.html">Next: {E(nxt["title"])}</a></nav>'
                + '</div></section>' + cta(R))
    return body


page('insights.html', f'Insights | {NAME}',
     'Short notes from Oti Architects on choosing an architect, approvals in the National Capital District, and '
     'building in the provinces.', insights_page)
for _i, _a in enumerate(INSIGHTS):
    page(f'insights/{_a["slug"]}.html', f'{_a["title"]} | {NAME}', _a['summary'],
         insight_body(_i), cur='insights.html', og=f'insight-{_a["slug"]}', ogalt=_a['title'])


# ---------------------------------------------------------------- capability
def capability(R):
    creds = ''.join(f'<li><strong>{E(c["b"])}</strong> {E(c["t"])}</li>' for c in site['credentials'])
    people = ''.join(f'<li><strong>{E(t["name"])}</strong>, {E(t["role"])}.'
                     + (f' {E(t["quals"])}.' if t.get('quals') else '') + '</li>' for t in team)
    showv = SHOWV and any(p.get('valueConsent') for p in projects)
    head_cells = ('<th scope="col">Project</th><th scope="col">Type</th><th scope="col">Location</th>'
                  '<th scope="col">Client</th><th scope="col">Status</th>' + ('<th scope="col">Built value</th>' if showv else ''))
    rows = ''.join('<tr>' + f'<td>{E(p["title"])}</td><td>{E(p["type"])}</td><td>{E(p["location"])}</td>'
                   f'<td>{E(p.get("client", ""))}</td><td>{E(p["statusLabel"])}</td>'
                   + (f'<td>{E(p["value"])}</td>' if (showv and p.get('valueConsent')) else '') + '</tr>' for p in projects)
    return (seo_ld() + crumb_ld(R, [('Capability', 'capability.html')])
            + PH(R, 'Capability', 'Capability statement.',
                 'A one-page summary for tender panels and procurement teams. Print this page, or save it as a PDF '
                 'from your browser.', trail=[('Capability', None)])
            + '<section class="sec"><div class="wrap prose cap">'
            + f'<h2>Who we are</h2><p>{E(LEGAL)} is a nationally owned architectural design and project management '
            f'firm in {E(CITY)}, Papua New Guinea. The firm was founded in {FOUNDED} by Alama Oti, a registered '
            'architect. We work on residential, commercial, industrial and institutional buildings, from home owners '
            'to government and corporate clients.</p>'
            + f'<h2>Registrations and memberships</h2><ul>{creds}</ul>'
            + f'<p class="note">Registrations are printed above as supplied. Current certificates and insurance '
              f'schedules go with each tender response. Insurances are recorded as current to '
              f'{INSURANCE_EXPIRY:%B %Y}; last reviewed {datetime.date.today():%d %B %Y}.</p>'
            + f'<h2>Key personnel</h2><ul>{people}</ul>'
            + f'<h2>Sectors</h2><p>{", ".join(E(s) for s in site["sectors"])}.</p>'
            + f'<h2>Areas served</h2><p>{", ".join(E(a) for a in AREAS)}.</p>'
            + '<h2>Selected projects</h2><div class="cap-tbl" tabindex="0" role="region" aria-label="Projects table, scroll sideways on a small screen"><table>'
              '<caption class="sr">Projects by Oti Architects</caption><thead><tr>' + head_cells + '</tr></thead><tbody>'
            + rows + '</tbody></table></div>'
            + ('<p class="note">Built values are published only where that client has given written consent. '
               'Confirm consent before each tender.</p>' if showv else
               '<p class="note">Built values are not published on this page. Each project record shows a value only '
               'after that client gives written consent.</p>')
            + f'<h2>Contact</h2><p>{E(LEGAL)}, {E(site["postal"])}, {E(CITY)}, Papua New Guinea.<br>'
              f'Phone <a href="tel:{PH_TEL}">{PH_DISP}</a>. Email <a href="mailto:{EM}">{EM}</a>.</p>'
              '<p class="note">Fee proposals, insurance certificates and referee contacts are supplied with each '
              'tender response. To save this page as a PDF, use your browser\'s Print command and choose Save as PDF.</p>'
              '</div></section>')

page('capability.html', f'Capability statement | {NAME}',
     f'Capability statement of {LEGAL}: registrations, key personnel, sectors and projects for PNG tenders.',
     capability, og='site')


# ---------------------------------------------------------------- brand
def contrast(fg, bg):
    def lum(h):
        h = h.lstrip('#')
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
        return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
    x, y = sorted((lum(fg), lum(bg)), reverse=True)
    return (x + .05) / (y + .05)


def swatch(name, hexv, note):
    return (f'<li class="sw"><span class="chipc" data-c="{hexv}" aria-hidden="true"></span>'
            f'<b>{E(name)}</b><code>{hexv}</code><em>{E(note)}</em></li>')


def brand(R):
    r = lambda a, b: f'{contrast(a, b):.1f}:1'
    palette = [
        ('Navy', '#0A1560', f'Primary. Body text and backgrounds. {r("#0A1560", "#FFFFFF")} on white.'),
        ('Ochre', '#B4762A', f'Warm accent for rules and large marks. {r("#B4762A", "#FFFFFF")} on white, '
                                'so not for small text.'),
        ('Ochre ink', '#8F5A1C', f'Small ochre labels. {r("#8F5A1C", "#FFFFFF")} on white.'),
        ('Ochre light', '#E0A458', f'Ochre for the dark theme. {r("#E0A458", "#070C22")} on Night.'),
        ('Signal blue', '#0459F1', f'Graphic only. Marks and drawing lines. {r("#0459F1", "#FFFFFF")} on white.'),
        ('Pale blue', '#A9C6FF', f'Drawing lines and secondary text on navy. {r("#A9C6FF", "#0A1560")} on navy.'),
        ('Paper', '#FFFFFF', 'Page background in the light theme.'),
        ('Mist', '#F4F5F8', 'Section tint.'),
        ('Rule', '#E2E5EC', 'Hairlines and table borders.'),
        ('Slate', '#4A5266', f'Secondary text. {r("#4A5266", "#FFFFFF")} on white.'),
        ('Night', '#070C22', 'Page background in the dark theme. Text on it is Paper or Pale blue.'),
    ]
    sw = ''.join(swatch(*p) for p in palette)
    def lockfile(f, alt, cls):
        return (f'<div class="bkbox {cls}"><img src="{R}assets/images/{f}" alt="{E(alt)}" loading="lazy">'
                f'<a class="link" href="{R}assets/images/{f}" download>{f}</a></div>')
    lock = ('<div class="bk">'
            + lockfile('logo.svg', 'Primary Oti Architects lockup on white', 'on-light')
            + lockfile('logo-light.svg', 'Reversed Oti Architects lockup on navy', 'on-navy')
            + lockfile('logo-stacked.svg', 'Stacked Oti Architects lockup', 'on-light')
            + lockfile('logo-mono.svg', 'Single-colour Oti Architects lockup', 'on-light')
            + lockfile('logo-mark.svg', 'Oti Architects mark, icon only', 'on-light')
            + '</div>')
    return (crumb_ld(R, [('Brand', 'brand.html')])
            + PH(R, 'Brand', 'Brand guidelines.',
                 'The mark, the lockups, the palette and the rules that keep them consistent.',
                 trail=[('Brand', None)])
            + '<section class="sec"><div class="wrap prose">'
            '<h2>The mark</h2><p>A roof triangle above a ring on a broken base line. It is drawn on a structural grid: '
            'the triangle sits on the baseline, the ring centres on the same line, and the line breaks where the ring '
            'passes. Use the supplied SVG files, never a redraw.</p>'
            '<h2>Lockups</h2><p>Primary (mark and name side by side), stacked (mark above the name), icon only, and a '
            'one-colour version. Use the reversed files on navy or on a photograph, never the navy version.</p>'
            + lock +
            '<h2>Clearspace and minimum size</h2><p>Keep clear space of at least the height of the ring on every side. '
            'Primary lockup: 120 px wide minimum on screen, 32 mm in print. Icon: 24 px minimum. Below that, use the '
            'icon alone.</p>'
            '<h2>Colour</h2><p>Navy is the identity. Ochre is the one warm accent: use it for rules, marks and small '
            'labels, not for large fills. Contrast ratios below are measured against white unless stated.</p>'
            f'<ul class="pal">{sw}</ul>'
            '<h2>Type</h2><p>Two faces, both already on the reader\u2019s device, so no font is downloaded. '
            'Display: Georgia, \u201cTimes New Roman\u201d, serif, for h1, h2 and quotations. Text: system-ui, Segoe UI, '
            'Roboto, Helvetica Neue, Arial, for body, labels and tables. Labels and sheet references use the monospace '
            'stack (ui-monospace, Menlo, Consolas). Letter-spacing is normal; headings stay at or above -0.025em.</p>'
            '<h2>Do and do not</h2><div class="dodont"><div><h3>Do</h3><ul>'
            '<li>Use the supplied SVG on a plain background.</li>'
            '<li>Keep the mark and the name in proportion.</li>'
            '<li>Use ochre for one accent at a time.</li>'
            '<li>Keep body copy at 4.5:1 contrast or better.</li></ul></div>'
            '<div><h3>Do not</h3><ul>'
            '<li>Stretch, rotate or outline the mark.</li>'
            '<li>Put the navy lockup on a dark photo.</li>'
            '<li>Re-letter the wordmark in another font.</li>'
            '<li>Use the drawing grid as a decorative background behind text.</li></ul></div></div>'
            f'<h2>Files</h2><p>logo.svg, logo-light.svg, logo-stacked.svg, logo-mono.svg, logo-mark.svg, favicon.svg, '
            f'favicon.ico, icon-192.png, icon-512.png and icon-512-maskable.png in <code>assets/images</code>. '
            'Regenerate them with <code>python3 tools/make_brand.py</code>.</p>'
            '</div></section>')

page('brand.html', f'Brand guidelines | {NAME}',
     'The Oti Architects mark, lockups, palette, type and usage rules, with contrast ratios.', brand, og='site')


# ---------------------------------------------------------------- legal pages
CDNNOTE = (' and delivered through Cloudflare, which processes visitors\' IP addresses to deliver pages quickly '
           'and to block attacks') if site.get('cdn') == 'cloudflare' else ''


def priv(R):
    return (crumb_ld(R, [('Privacy', 'privacy.html')])
            + PH(R, 'Privacy', 'Privacy and data security.',
                 f'Last updated {datetime.date.today():%d %B %Y}.', trail=[('Privacy', None)])
            + f'''<section class="sec"><div class="wrap prose"><h2>What this website collects</h2>
<p>Nothing is collected automatically. This website has no accounts, no cookies, no analytics, no advertising and no
third-party scripts, fonts or images. Everything you see is served from this site. Your browser keeps a few small
settings on your own device only: whether you paused the animation, which email service you picked, whether you chose
the dark theme, and whether you turned on low bandwidth. They are never sent to us or anyone else.</p>
<h2>When you contact us</h2><p>{E(FORMNOTE)}</p>
<p>If you use WhatsApp, your message travels through WhatsApp under its own privacy terms. If you email or phone us we
receive the details you choose to send, such as your name, contact details and project information. We use them only to
answer your enquiry and to deliver the project, and we do not sell or share them for marketing. To ask us to delete your
messages, write to <a href="mailto:{EM}">{EM}</a>.</p>
<p>Email and WhatsApp travel through other providers, so please do not send passwords or bank details that way.</p>
<h2>Hosting</h2><p>The website is hosted on GitHub Pages{CDNNOTE}. Like most hosts it may keep standard technical logs,
such as IP address, time and page requested, for security and reliability. These logs are not used to identify or profile
visitors.</p>
<h2>How long we keep it</h2><p>We keep an enquiry for up to two years so we can answer it and pick up the conversation later. If the enquiry
leads to a commission, the project record is kept for as long as professional and tax rules require. You can ask us to
delete an enquiry sooner. The purpose is to reply to you and to deliver any project you ask us to do; we do not use the
details for anything else.</p>
<h2>How the site is protected</h2><ul><li>Each page carries a content security policy: a browser rule that allows scripts, styles and connections
from this site only{(" and from our form service, " + EPH) if EP else ""}. GitHub Pages cannot send this rule as a
response header, so it is enforced by the page itself.</li>
<li>The build checks every page on every update for scripts, tracking, broken links and private details before they
are published.</li><li>Photographs are checked before publishing, and images carrying camera or location data are rejected.</li></ul>
<h2>Reporting a security problem</h2><p>Please email <a href="mailto:{EM}">{EM}</a>. Details are in our
<a href="{R}.well-known/security.txt">security.txt</a> file.</p></div></section>''')

page('privacy.html', f'Privacy and security | {NAME}',
     f'How {LEGAL} handles data and protects this website.', priv, og='site')


def legal(R):
    ph_ = ' / '.join(f'<a href="tel:{p["tel"]}">{p["label"]}</a>' for p in site['phones'])
    return (crumb_ld(R, [('Legal', 'legal.html')])
            + PH(R, 'Legal notice', 'Legal notice and website terms.',
                 f'Last updated {datetime.date.today():%d %B %Y}.', trail=[('Legal notice', None)])
            + f'''<section class="sec"><div class="wrap prose"><h2>Who runs this website</h2>
<p>This website is published by {E(LEGAL)}, a company based in {E(CITY)}, Papua New Guinea. Postal address:
{E(site["postal"])}. Email: <a href="mailto:{EM}">{EM}</a>. Phone: {ph_}.</p>
<h2>Professional registration</h2><p>Our registration with the Papua New Guinea Board of Architects and our professional
memberships are listed on the <a href="{R}about.html">About page</a> and the
<a href="{R}capability.html">capability statement</a>. The title "architect" is used only by registered persons and
practices.</p>
<h2>Information on this site</h2><p>Descriptions, project values and dates are given in good faith and may be updated as
projects progress. They are general information, not professional advice, and do not form an offer or a contract. A
commission starts only when a written agreement is signed.</p>
<h2>Copyright</h2><p>Drawings, photographs, text and the Oti Architects logo belong to {E(LEGAL)} or to the client or
photographer who allowed their use. Please ask before you copy, publish or change them. Linking to this site is
welcome.</p>
<h2>Using the website safely</h2><p>Please do not attempt to disrupt this website or gain access to systems that are not
public. Unauthorised access to computer systems is an offence under the Cybercrime Code Act 2016. To report a weakness,
see our <a href="{R}.well-known/security.txt">security.txt</a> file.</p>
<h2>Privacy</h2><p>How we handle the details you give us is explained on the
<a href="{R}privacy.html">privacy page</a>.</p>
<h2>Governing law</h2><p>This website and these terms are governed by the laws of the Independent State of Papua New
Guinea.</p></div></section>''')

page('legal.html', f'Legal notice | {NAME}',
     f'Legal notice, copyright and website terms of {LEGAL}.', legal, og='site')


# ---------------------------------------------------------------- offline
def offline(R):
    ph_ = ' or '.join(f'<a href="tel:{p["tel"]}">{p["label"]}</a>' for p in site['phones'])
    return (PH(R, 'Offline', 'You are offline.',
               'This page is stored on your device. Other pages need a connection.')
            + '<section class="sec"><div class="wrap prose"><h2>Contact Oti Architects</h2>'
            f'<p>Phone {ph_}. Email <a href="mailto:{EM}">{EM}</a>. '
            f'<a href="{WA}" target="_blank" rel="noopener">WhatsApp</a>.</p>'
            '<p>Connect to the internet and try the page again. If the problem continues, call us.</p>'
            f'<p class="note">This page is kept on your device by the site. It is not a live page. '
            f'<a class="link" href="{R}index.html">Try the home page</a>.</p></div></section>')

page('offline.html', f'Offline | {NAME}',
     'A page for when the connection is down. Contact Oti Architects by phone, email or WhatsApp.',
     offline, og='site')


# ---------------------------------------------------------------- 404
def nf(R):
    links = ''.join(f'<a class="btn line" href="{R}{h}">{l}</a>' for h, l in NAV if h != 'index.html')
    return (PH(R, 'Page not found', 'Page not found.',
               'The page may have moved, or the address may have a typing mistake.')
            + f'<section class="sec"><div class="wrap"><h2>Try one of these.</h2>'
            f'<p class="actions">{links}</p><p><a class="btn" href="{R}index.html">Back to home</a></p>'
            '<p class="note">If you followed a link from another site, the page may have been renamed. '
            f'<a class="link" href="{R}projects.html">Projects</a> and '
            f'<a class="link" href="{R}contact.html">Contact</a> are always a good start.</p></div></section>')

page('404.html', f'Page not found | {NAME}', 'Page not found.', nf, og='site')

# ---------------------------------------------------------------- static files
shutil.copytree(S + '/assets', DIST + '/assets', dirs_exist_ok=True)
if os.path.isdir(S + '/static'):
    shutil.copytree(S + '/static', DIST, dirs_exist_ok=True)
for _f in ('_headers', '.htaccess'):
    _p = f'{DIST}/{_f}'
    if os.path.exists(_p):
        txt = open(_p, encoding='utf-8').read()
        txt = txt.replace("connect-src 'none'", 'connect-src ' + (EPO or "'none'"))
        txt = txt.replace("form-action 'none'", 'form-action ' + (EPO or "'none'"))
        open(_p, 'w', encoding='utf-8').write(txt)

os.makedirs(DIST + '/.well-known', exist_ok=True)
open(DIST + '/.well-known/security.txt', 'w').write(
    f'Contact: mailto:{EM}\nExpires: {site["securityExpires"]}T00:00:00.000Z\nPreferred-Languages: en, tpi\n'
    + (f'Canonical: {URL}/.well-known/security.txt\n' if URL else ''))

open(DIST + '/site.webmanifest', 'w', encoding='utf-8').write(json.dumps({
    "name": NAME, "short_name": NAME, "description": f'Architects and project managers in {CITY}, Papua New Guinea.',
    "start_url": BASE, "scope": BASE, "display": "standalone", "background_color": "#F4F5F8",
    "theme_color": "#070C22", "lang": "en", "dir": "ltr",
    "icons": [{"src": "assets/images/icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "assets/images/icon-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": "assets/images/icon-512-maskable.png", "sizes": "512x512", "type": "image/png",
               "purpose": "maskable"}]}, indent=1))

open(DIST + '/robots.txt', 'w').write('User-agent: *\nAllow: /\n' + (f'Sitemap: {URL}/sitemap.xml\n' if URL else ''))
if URL:
    open(DIST + '/sitemap.xml', 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + ''.join(f'<url><loc>{URL}/{p}</loc></url>' for p in pages if p not in ('404.html', 'offline.html')) + '</urlset>')
else:
    warnings.append('content/site.json "url" is empty: canonical links and sitemap.xml were skipped.')

# ---------------------------------------------------------------- checks
class Bal(HTMLParser):
    VOID = {'meta', 'link', 'img', 'br', 'hr', 'input', 'source', 'area', 'base', 'col', 'embed', 'wbr', 'path',
            'circle', 'rect', 'polygon', 'image', 'use', 'stop', 'text', 'ellipse', 'line', 'title'}
    def __init__(self):
        super().__init__(convert_charrefs=True); self.st = []; self.bad = []; self.ids = set()
    def handle_starttag(self, t, a):
        if t not in self.VOID: self.st.append(t)
        d = dict(a)
        if 'id' in d: self.ids.add(d['id'])
    def handle_startendtag(self, t, a):
        d = dict(a)
        if 'id' in d: self.ids.add(d['id'])
    def handle_endtag(self, t):
        if t in self.VOID: return
        if self.st and self.st[-1] == t: self.st.pop()
        else: self.bad.append(t)


block = [l.strip().lower() for l in open(C + '/blocklist.txt', encoding='utf-8')
         if l.strip() and not l.startswith('#')]
allids = {}; htmls = {}
for p in pages:
    s = open(f'{DIST}/{p}', encoding='utf-8').read()
    htmls[p] = s
    b = Bal(); b.feed(s); allids[p] = b.ids
    if b.bad or b.st:
        errors.append(f'{p}: unbalanced HTML tags {b.bad[:3] or b.st[-3:]}')

ALLOW = ('https://wa.me/',)
for p, s in htmls.items():
    # canonical and og:url are the only absolute URLs inside head metadata; wa.me links are plain navigation
    check = re.sub(r'<link rel="canonical"[^>]*>|<meta property="og:url"[^>]*>|<meta property="og:image"[^>]*>'
                   r'|<meta name="twitter:image"[^>]*>|<meta property="og:image:alt"[^>]*>'
                   r'|<link rel="manifest"[^>]*>', '', s)
    if re.search(r'\sstyle\s*=', s): errors.append(f'{p}: inline style attribute (blocked by security policy)')
    for m in re.finditer(r'<script([^>]*)>', s):
        if 'src=' not in m.group(1) and 'application/ld+json' not in m.group(1):
            errors.append(f'{p}: inline script (blocked by security policy)')
    if re.search(r'\son[a-z]+\s*=', s): errors.append(f'{p}: inline event handler')
    if re.search(r'(?:href|src|action)="https?://(?!wa\.me/)', check):
        errors.append(f'{p}: external link or resource (only wa.me links are allowed)')
    for m in re.finditer(r'<img\b[^>]*>', s):
        if ' alt=' not in m.group(0): errors.append(f'{p}: image without alt text')
    low = re.sub(r'<[^>]+>', ' ', s).lower() + s.lower()
    for w in block:
        if w in low: errors.append(f'{p}: contains blocked text "{w}" (content/blocklist.txt)')

for p, s in htmls.items():
    for m in re.finditer(r'(?:href|src)="([^"]+)"', s):
        u = m.group(1)
        if u.startswith(('mailto:', 'tel:', 'data:', 'https://wa.me/')): continue
        path, _, frag = u.partition('#')
        path = path.split('?')[0]
        if path.startswith(BASE): path = path[len(BASE):]
        if path.startswith('http'): continue
        tgt = p if path == '' else os.path.normpath(os.path.join(os.path.dirname(p), path)).replace('\\', '/')
        if tgt == '.': tgt = 'index.html'
        if not os.path.exists(f'{DIST}/{tgt}'): errors.append(f'{p}: broken link {u}'); continue
        if frag and tgt in allids and frag not in allids[tgt]:
            errors.append(f'{p}: missing anchor #{frag} on {tgt}')

for root, _, fs in os.walk(DIST):
    for f in fs:
        if f.lower().endswith(('.jpg', '.jpeg')) and b'Exif' in open(os.path.join(root, f), 'rb').read(4096):
            errors.append(f'{f}: contains EXIF metadata (may include location)')

js = sum(len(gzip.compress(open(f'{DIST}/assets/js/{f}', 'rb').read(), 9)) for f in os.listdir(f'{DIST}/assets/js'))
if js > 60 * 1024:
    errors.append(f'JavaScript is {js // 1024} KB gzipped, over the 60 KB budget')

# 3D engine and chapter posters must be present, and the home page must carry all six chapters
VENDOR = f'{S}/assets/vendor/three.module.min.js'
if not os.path.exists(VENDOR):
    errors.append('assets/vendor/three.module.min.js is missing (self-hosted three.js r160 is required)')
else:
    _v = open(VENDOR, encoding='utf-8', errors='ignore').read(400)
    if '"160"' not in _v:
        errors.append('three.js vendor file is not the pinned r160 build')
for _n in range(1, 7):
    if not os.path.exists(f'{S}/assets/images/posters/ch-{_n}.jpg'):
        errors.append(f'chapter poster ch-{_n}.jpg is missing (run python3 tools/make_posters.py)')
_home = htmls.get('index.html', '')
if _home.count('data-chapter=') != 6:
    errors.append('index.html: the home experience must have 6 chapters (data-chapter)')
for _id in ('ch-hero', 'ch-since', 'ch-work', 'ch-climate', 'ch-services', 'ch-contact', 'cineCanvas'):
    if f'id="{_id}"' not in _home:
        errors.append(f'index.html: missing {_id}')
if 'assets/js/scene.js' not in _home:
    errors.append('index.html: scene.js module is not loaded')
if 'lang="tpi"' not in _home:
    errors.append('index.html: the Tok Pisin line must carry lang="tpi"')

# shared blocks, one canonical, one share image, no placeholders
PLACEHOLDERS = ('to be confirmed', 'tbd', 'lorem ipsum', 'xxx', 'todo')
for p, s in htmls.items():
    for marker, name in (('<a class="skip"', 'skip link'), ('<header class="top">', 'shared header'),
                         ('<footer>', 'shared footer'), ('data-book', 'scoping-call trigger'),
                         ('id="themeBtn"', 'display settings')):
        if marker not in s: errors.append(f'{p}: missing {name} (use core.py, not a hand-written page)')
    if URL:
        if s.count('rel="canonical"') != 1: errors.append(f'{p}: needs exactly one canonical link')
        if s.count('property="og:image"') != 1: errors.append(f'{p}: needs exactly one og:image')
    for w in PLACEHOLDERS:
        if w in s.lower(): errors.append(f'{p}: placeholder text "{w}"')

# the name rule also covers data and drawn assets, not only built pages
for root, _, fs in os.walk(DIST):
    for f in fs:
        if f.lower().endswith(('.svg', '.json', '.webmanifest')):
            t = open(os.path.join(root, f), encoding='utf-8', errors='ignore').read()
            if re.search(r'\bOTI\b', t):
                errors.append(f'{os.path.relpath(os.path.join(root, f), DIST)}: company name must read "Oti", never "OTI"')

LEGAL_PAGES = {'legal.html', 'privacy.html', 'capability.html'}
for p, s in htmls.items():
    if re.search(r'\bOTI\b', s):
        errors.append(f'{p}: company name must read "Oti", never "OTI"')
    if p not in LEGAL_PAGES and 'Oti Architects Ltd' in s:
        errors.append(f'{p}: "Oti Architects Ltd" is a legal name; keep it on legal, privacy and capability only')
    for t in re.findall(r'href="tel:([^"]+)"', s):
        if not t.startswith('+675'):
            errors.append(f'{p}: phone link {t} is not in +675 format')
    if 'accessibility.html' not in s:
        errors.append(f'{p}: footer is missing the Accessibility link')

# contrast pairs used for text or controls; fail the build if one drops below its threshold
def _lum(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def _cr(a, b):
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + .05) / (y + .05)


for fg, bg, need, label in [
        ('#8F5A1C', '#FFFFFF', 4.5, 'ochre on white'),
        ('#8F5A1C', '#F4F5F8', 4.5, 'ochre on mist'),
        ('#4A5266', '#FFFFFF', 4.5, 'slate on white'),
        ('#0A1560', '#FFFFFF', 4.5, 'navy on white'),
        ('#A9C6FF', '#070C22', 4.5, 'pale blue on night'),
        ('#E0A458', '#070C22', 4.5, 'ochre light on night'),
        ('#FFFFFF', '#0B6B3A', 4.5, 'white on WhatsApp green'),
        ('#E7EDFF', '#0A1560', 3.0, 'focus ring'),
        ('#0A1560', '#E2E5EC', 3.0, 'control border')]:
    if _cr(fg, bg) < need:
        errors.append(f'contrast: {label} is {_cr(fg, bg):.2f}:1, needs {need}:1')

for w in warnings: print('WARNING', w)
if errors:
    print('\n'.join('ERROR ' + e for e in errors)); sys.exit(1)
print(f'OK: {len(pages)} pages built in dist/, all safety checks passed ({js // 1024} KB JS gzipped)')
