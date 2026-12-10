#!/usr/bin/env python3
"""Builds the OTI Architects site from content/*.json into dist/.

Usage: python3 build.py     build, then run every safety check (exit code 1 on any failure)
Pure standard library. Images come from tools/make_images.py and are committed.
"""
import os, re, sys, shutil, json, datetime
from html.parser import HTMLParser
from core import *  # noqa: F401,F403  (shared components and data)
import core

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
    if ins < datetime.date.today() + datetime.timedelta(days=90):
        warnings.append(f'CONTENT REVIEW: insurance certificates expire {ins:%B %Y}. '
                        'Ask OTI Architects for current certificates and update content/site.json.')
except ValueError:
    warnings.append('content/site.json: set "insuranceReview" to the insurance expiry date (YYYY-MM-DD).')
if site.get('showValues', True):
    warnings.append('Built values are published. Confirm each client consents to publishing the value.')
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
            '<button type="button" id="galPrev" aria-label="Previous project">&larr;</button>'
            '<button type="button" id="galNext" aria-label="Next project">&rarr;</button></div>'
            '<div class="gal-prog" aria-hidden="true"><span id="galBar"></span></div>'
            f'<p class="gal-count" id="galCount">01 / {len(fp):02d}</p></div></div></section>')


def marquee():
    items = list(site['sectors']) + list(dict.fromkeys(placeof(p['location']) for p in projects))
    one = ''.join(f'<span>{E(t)}</span><i></i>' for t in items)
    return f'<div class="marq" aria-hidden="true"><div class="trk"><div class="set">{one}</div><div class="set">{one}</div></div></div>'


def home(R):
    h = site['hero']
    svcs = ''.join(f'<div class="svc"><span class="n">{n + 1:02d}</span><h3>{E(s["title"])}</h3>'
                   f'<p>{E(s["text"])}</p></div>' for n, s in enumerate(services))
    fig = (f'<figure class="fig">{img("lae-central.jpg", "Lae Central Complex, designed by Alama Oti in 1987", R)}'
           f'{img("atrium.jpg", "Glazed barrel-vault atrium in an OTI project", R, "ins")}'
           '<figcaption>Lae Central Complex, 1987. Design architect Alama Oti.</figcaption></figure>')
    return (seo_ld() + '<div class="hero"><div class="wrap hero-grid"><div>'
            f'<p class="kicker">Architects in {E(CITY)}, Papua New Guinea</p><h1>{E(h["title"])}</h1>'
            f'<p class="sub">{E(h["sub"])}</p><div class="actions">'
            f'<a class="btn" href="{R}contact.html#enquire"{ENQ}>Start a project</a>'
            f'<a class="btn line" href="{R}projects.html">View projects</a></div>'
            f'<p class="tok">Kam toktok wantaim mipela. <span>Come and talk with us.</span></p></div>'
            '<figure class="mark"><svg viewBox="0 0 640 400" role="img" aria-labelledby="mkt">'
            '<title id="mkt">The OTI Architects mark: a blue roof triangle and a navy disc in a white ring, '
            'on a base line</title><defs><clipPath id="tc"><polygon points="320,40 96,286 544,286"/></clipPath>'
            '<pattern id="stripe" width="16" height="12" patternUnits="userSpaceOnUse">'
            '<rect width="2" height="12" fill="#fff" opacity=".1"/></pattern></defs>'
            '<g clip-path="url(#tc)"><rect class="tri-fill" x="0" y="0" width="640" height="300" fill="#0459F1"/>'
            '<rect class="tri-fill" x="0" y="0" width="640" height="300" fill="url(#stripe)"/></g>'
            '<path class="dr a3" pathLength="1" d="M250 286H96L320 40 544 286H390"/>'
            '<path class="dr a4" pathLength="1" d="M20 286H244M396 286H620"/>'
            '<circle class="halo" cx="320" cy="286" r="72"/>'
            '<circle class="dr a5" pathLength="1" cx="320" cy="286" r="72"/>'
            '<circle class="disc" cx="320" cy="286" r="50"/></svg>'
            '<figcaption>OTI Architects &middot; Port Moresby</figcaption></figure></div></div>'
            f'<div class="facts"><div class="wrap">{facts_html()}</div></div>'
            f'<section class="sec"><div class="wrap split"><div><h2>Working together is how we build.</h2>'
            f'{"".join(LEAD(t) for t in site["aboutShort"])}'
            f'<p><a class="link" href="{R}about.html">About OTI Architects</a></p></div>{fig}</div></section>'
            f'<section id="services" class="sec tint"><div class="wrap"><h2>Our services.</h2>'
            '<p class="lead">Residential, industrial, commercial and institutional projects, in one or more of the '
            f'following services.</p><div class="svcs">{svcs}</div>'
            f'<p><a class="link" href="{R}services.html">How the seven stages run</a></p></div></section>'
            f'{gallery(R)}{places(R)}{map_section(R)}'
            f'<section class="sec"><div class="wrap"><p class="kicker">Clients</p>'
            f'<h2>Clients we have worked for.</h2>{clients_html(R)}</div></section>'
            + faq_section(R, limit=5) + locations_html(R)
            + cta(R))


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


def design_section():
    cells = ''.join(f'<div class="dfp"><h3>{E(t)}</h3><p>{E(p)}</p></div>' for t, p in DESIGN)
    return ('<section class="sec tint" id="design"><div class="wrap"><p class="kicker">Design for PNG</p>'
            '<h2>Building for this climate and this country.</h2>'
            '<p class="lead">General practice, not a promise about any one site. Every project gets its own survey, '
            f'engineers and approvals.</p><div class="dfps">{cells}</div></div></section>')


def about(R):
    tl = ''.join(f'<li><b>{E(t["y"])}</b>{E(t["t"])}</li>' for t in site['timeline'])
    cr = ''.join(f'<div><b>{E(c["b"])}</b>{E(c["t"])}</div>' for c in site['credentials'])
    fig = (f'<figure class="fig">{img("atrium.jpg", "Glazed barrel-vault atrium in an OTI project", R)}'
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
            f'<cite>{E(LEGAL)}</cite></div></div>'
            '<section class="sec"><div class="wrap"><h2>Registered and insured.</h2>'
            f'<div class="creds">{cr}</div>'
            f'<p class="note">Registration numbers are printed above. Current certificates are supplied with each '
            f'tender response. <a class="link" href="{R}capability.html">Capability statement</a></p></div></section>'
            + design_section() + cta(R))

page('about.html', f'About | {NAME}',
     f'{LEGAL} is a nationally owned architecture and project management firm founded in {CITY} in {FOUNDED}.',
     about, og='workers-mutual', ogalt='Workers Mutual Centre, Gordons, Port Moresby')


# ---------------------------------------------------------------- services
def services_page(R):
    svcs = ''.join(f'<div class="svc"><span class="n">{n + 1:02d}</span><h3>{E(s["title"])}</h3>'
                   f'<p>{E(s["text"])}</p></div>' for n, s in enumerate(services))
    return (seo_ld() + crumb_ld(R, [('Services', 'services.html')])
            + PH(R, 'Services', 'Services and stages.',
                 'Seven stages, from first brief to handover. You choose which stages you need.',
                 trail=[('Services', None)])
            + f'<section class="sec"><div class="wrap"><h2 class="sr">All services</h2><div class="svcs">{svcs}</div></div></section>'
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
              '<button class="link" type="button" id="fReset">Show all projects</button></p></div></section>'
            + map_section(R) + cta(R))

page('projects.html', f'Projects | {NAME}',
     f'Completed and current projects by {LEGAL} across Port Moresby, Lae and Western Province.',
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
                 "creator": {"@type": "Organization", "name": LEGAL, "url": URL + '/'},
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
                f'<b>{E(nxt["title"])}</b><span class="arr" aria-hidden="true">&rarr;</span></a></nav>'
                + '</div></section>'
                + '<section class="sec tint"><div class="wrap"><h2>Related projects.</h2>'
                + f'<div class="grid">{"".join(card(q, projects.index(q), R) for q in related(p))}</div>'
                + '</div></section>' + cta(R))
    return body


for i, p in enumerate(projects):
    page(f'projects/{p["slug"]}.html', f'{p["title"]} | {NAME}',
         f'{p["title"]}, {p["type"].lower()} project in {p["location"]} by {LEGAL}.',
         project_body(p, i), cur='projects.html', og=os.path.splitext(p['image'])[0], ogalt=p['alt'])


# ---------------------------------------------------------------- team
def tpage(R):
    def person(t):
        if t.get('img'):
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
            '<p class="note">Years of experience are shown only where OTI Architects confirmed them.</p>'
            '</div></section>' + cta(R))

page('team.html', f'Team | {NAME}', f'Meet the architects of {LEGAL}, {CITY}.', tpage, og='site')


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
     f'Contact {LEGAL} in {CITY}: phone, email, WhatsApp or the enquiry form.', cpage, og='site')

# ---------------------------------------------------------------- brief
def brief_page(R):
    return (crumb_ld(R, [('Brief builder', 'brief.html')])
            + PH(R, 'Brief builder', 'Build a short brief.',
                 'Five steps, one page. Send it on WhatsApp or by email, or print it and save it as a PDF.',
                 trail=[('Brief builder', None)])
            + '<section class="sec"><div class="wrap">' + brief_builder(R) + '</div></section>'
            + cta(R, h='Prefer to talk it through?',
                  t='Book a scoping call and we will fill the brief with you.'))

page('brief.html', f'Brief builder | {NAME}',
     'Build a one-page project brief for OTI Architects in five steps, then send it on WhatsApp or by email.',
     brief_page, og='site')


# ---------------------------------------------------------------- insights
INSIGHTS = [
    ('choosing-an-architect', 'Choosing an architect in Papua New Guinea',
     'What to ask, what to check, and how to compare two practices without comparing two guesses.',
     ['Start with the registration.', 'The title "architect" is used only by people registered with the PNG Board of '
      'Architects. Ask for the practice registration number and the architect\'s own number, then check them with the '
      'Board. A company name is not a registration.',
      'Ask what the fee covers.', 'Two practices can quote the same number and include different stages. Ask which of '
      'the seven stages are in the fee, how many site visits are included, and what is charged as an extra. The answer '
      'matters more than the total.',
      'Look at drawings, not only photographs.', 'A finished building photograph shows what was built. Construction '
      'drawings show what the practice can document, and documentation is where most site problems begin. Ask to see a '
      'set of drawings for a project like yours.',
      'Ask who will do the work.', 'In a small practice the principal may design the building and a graduate may draw '
      'it. Ask who is on your project, how often they will visit the site, and who answers the phone when a builder has '
      'a question.',
      'Check how approvals are handled.', 'Approvals sit with authorities, not with architects. Ask how the practice '
      'lodges drawings, who answers comments, and what happens when an approval is delayed. A clear answer now saves an '
      'argument later.']),
    ('approvals-in-ncd', 'Approvals in the National Capital District',
     'The general path for planning and building approval in Port Moresby, and what usually holds a file up.',
     ['Two approvals, not one.', 'Planning permission and building approval are separate decisions, often handled by '
      'different desks. Planning looks at use, height, setbacks and access. Building approval looks at structure, fire '
      'and services. One can be granted before the other is ready.',
      'The drawings have to match the site.', 'Most comments come from a mismatch between the drawing and the site: a '
      'boundary that moves, a drain that does not exist, or a setback measured from the wrong line. A measured survey '
      'before design removes most of these comments.',
      'Fees and forms change.', 'Application forms, fees and the list of supporting documents are set by the authority '
      'and change from time to time. Confirm the current list with the authority before lodging. We check it for each '
      'application rather than relying on an old list.',
      'Answer comments in writing.', 'When comments come back, each one needs a written answer and, where relevant, a '
      'revised drawing. Keeping that record makes the next approval on the same site easier and shows the client what '
      'was agreed.']),
    ('building-in-the-provinces', 'Building in the provinces',
     'What changes when the site is a day\'s travel from Port Moresby, and how to plan for it.',
     ['Travel is part of the programme.', 'A site visit to a provincial centre takes at least a day each way, and '
      'sometimes a charter. Grouping visits around stages, and using photographs and video between visits, keeps the '
      'number of trips and the cost down.',
      'Materials arrive late.', 'Anything imported through Lae or Port Moresby has a lead time. Ordering early, and '
      'designing with materials that are stocked locally, matters more than a clever detail that needs a specialist '
      'part.',
      'The wet season changes access.', 'Roads to remote sites can close for days. Programme the heavy work in the dry '
      'months where you can, and keep an allowance in the contract for weather days. Do not treat the wet season as a '
      'surprise.',
      'Approvals run through different offices.', 'In the provinces, planning goes through the provincial physical '
      'planning office and building approval through the local authority. Ask which office handles your site, and '
      'confirm the current process with them before you lodge.',
      'Supervision needs a local eye.', 'Distant supervision works when the builder sends a regular photographic record '
      'and the practice visits at agreed hold points: footing, slab, frame and roof. Agree those hold points in the '
      'contract, before work starts.']),
]


def insights_page(R):
    cards = ''.join(f'<article class="ins"><p class="kicker">{i + 1:02d}</p>'
                    f'<h3><a href="{R}insights.html#{a}">{E(t)}</a></h3><p>{E(s)}</p>'
                    f'<p><a class="link" href="{R}insights.html#{a}">Read the note</a></p></article>'
                    for i, (a, t, s, _) in enumerate(INSIGHTS))
    arts = ''
    for a, t, s, paras in INSIGHTS:
        body = ''
        for k in range(0, len(paras), 2):
            body += f'<h3>{E(paras[k])}</h3><p>{E(paras[k + 1])}</p>'
        arts += (f'<article class="art" id="{a}"><h2>{E(t)}</h2><p class="lead">{E(s)}</p>{body}'
                 '<p class="note">General practice for Papua New Guinea. It is not advice about a particular site. '
                 'Ask us about your project.</p></article>')
    return (seo_ld() + crumb_ld(R, [('Insights', 'insights.html')])
            + PH(R, 'Insights', 'Notes on building in PNG.',
                 'Three short notes from current practice: choosing an architect, approvals in the capital, and '
                 'building in the provinces.', trail=[('Insights', None)])
            + f'<section class="sec"><div class="wrap"><div class="insg">{cards}</div></div></section>'
            + f'<section class="sec tint"><div class="wrap prose arts">{arts}</div></section>' + cta(R))

page('insights.html', f'Insights | {NAME}',
     'Short notes from OTI Architects on choosing an architect, approvals in the National Capital District, and '
     'building in the provinces.', insights_page, og='workers-mutual')


# ---------------------------------------------------------------- capability
def capability(R):
    creds = ''.join(f'<li><strong>{E(c["b"])}</strong> {E(c["t"])}</li>' for c in site['credentials'])
    people = ''.join(f'<li><strong>{E(t["name"])}</strong>, {E(t["role"])}.'
                     + (f' {E(t["quals"])}.' if t.get('quals') else '') + '</li>' for t in team)
    showv = SHOWV
    head_cells = ('<th scope="col">Project</th><th scope="col">Type</th><th scope="col">Location</th>'
                  '<th scope="col">Client</th><th scope="col">Status</th>' + ('<th scope="col">Value</th>' if showv else ''))
    rows = ''.join('<tr>' + f'<td>{E(p["title"])}</td><td>{E(p["type"])}</td><td>{E(p["location"])}</td>'
                   f'<td>{E(p.get("client", ""))}</td><td>{E(p["statusLabel"])}</td>'
                   + (f'<td>{E(p["value"])}</td>' if showv else '') + '</tr>' for p in projects)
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
              '<p class="note">These are our confirmed registrations. Current certificates and insurance schedules are '
              'supplied with each tender response.</p>'
            + f'<h2>Key personnel</h2><ul>{people}</ul>'
            + f'<h2>Sectors</h2><p>{", ".join(E(s) for s in site["sectors"])}.</p>'
            + f'<h2>Areas served</h2><p>{", ".join(E(a) for a in AREAS)}.</p>'
            + '<h2>Selected projects</h2><div class="cap-tbl"><table>'
              '<caption class="sr">Projects by OTI Architects</caption><thead><tr>' + head_cells + '</tr></thead><tbody>'
            + rows + '</tbody></table></div>'
            + (f'<p class="note">Built values are published with the client\'s consent. '
               'Confirm consent before each tender.</p>' if showv else
               '<p class="note">Built values are not published on this page.</p>')
            + f'<h2>Contact</h2><p>{E(LEGAL)}, {E(site["postal"])}, {E(CITY)}, Papua New Guinea.<br>'
              f'Phone <a href="tel:{PH_TEL}">{PH_DISP}</a>. Email <a href="mailto:{EM}">{EM}</a>.</p>'
              '<p class="note">Fee proposals, insurance certificates and referee contacts are supplied with each '
              'tender response. To save this page as a PDF, use your browser\'s Print command and choose Save as PDF.</p>'
              '</div></section>')

page('capability.html', f'Capability statement | {NAME}',
     f'Capability statement of {LEGAL}: registrations, key personnel, sectors and projects for PNG tenders.',
     capability, og='site')


# ---------------------------------------------------------------- brand
def swatch(name, hexv, note):
    return (f'<li class="sw"><span class="chipc" data-c="{hexv}" aria-hidden="true"></span>'
            f'<b>{E(name)}</b><code>{hexv}</code><em>{E(note)}</em></li>')


def brand(R):
    palette = [
        ('Navy', '#0A1560', 'Primary. Body text and backgrounds. 14.5:1 on white.'),
        ('Ochre', '#B4762A', 'Accent. Rules, marks and small labels. 4.7:1 on white, so it passes for small text.'),
        ('Signal blue', '#0459F1', 'Graphic only. Marks and drawing lines. 5.1:1 on white; not for small text on navy.'),
        ('Pale blue', '#A9C6FF', 'Drawing lines and secondary text on navy. 7.9:1 on navy.'),
        ('Paper', '#FFFFFF', 'Page background in light theme.'),
        ('Mist', '#F4F5F8', 'Section tint.'),
        ('Rule', '#E2E5EC', 'Hairlines and table borders.'),
        ('Slate', '#4A5266', 'Secondary text. 8.4:1 on white.'),
        ('Night', '#070C22', 'Page background in dark theme. Text on it is Paper or Pale blue.'),
    ]
    sw = ''.join(swatch(*p) for p in palette)
    lock = (f'<div class="bk"><div class="bkbox on-light">{lockup()}</div>'
            f'<div class="bkbox on-navy">{lockup(light=True)}</div>'
            f'<div class="bkbox on-light">{lockup(stacked=True)}</div>'
            f'<div class="bkbox on-navy">{lockup(light=True, stacked=True)}</div></div>')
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
     'The OTI Architects mark, lockups, palette, type and usage rules, with contrast ratios.', brand, og='site')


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
<h2>How the site is protected</h2><ul><li>A strict content security policy allows content and connections from this site
only{(" and our form service, " + EPH) if EP else ""}.</li>
<li>Pages are checked automatically on every update for scripts, tracking, broken links and private details before they
are published.</li><li>Photographs have hidden location and camera data removed.</li></ul>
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
<h2>Copyright</h2><p>Drawings, photographs, text and the OTI Architects logo belong to {E(LEGAL)} or to the client or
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


# ---------------------------------------------------------------- 404
def nf(R):
    links = ''.join(f'<a href="{R}{h}">{l}</a>' for h, l in NAV if h != 'index.html')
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
    "name": LEGAL, "short_name": NAME, "description": f'Architects and project managers in {CITY}, Papua New Guinea.',
    "start_url": BASE, "scope": BASE, "display": "standalone", "background_color": "#F4F5F8",
    "theme_color": "#0A1560", "lang": "en", "dir": "ltr",
    "icons": [{"src": "assets/images/icon-192.png", "sizes": "192x192", "type": "image/png"},
              {"src": "assets/images/icon-512.png", "sizes": "512x512", "type": "image/png"},
              {"src": "assets/images/icon-512-maskable.png", "sizes": "512x512", "type": "image/png",
               "purpose": "maskable"}]}, indent=1))

open(DIST + '/robots.txt', 'w').write('User-agent: *\nAllow: /\n' + (f'Sitemap: {URL}/sitemap.xml\n' if URL else ''))
if URL:
    open(DIST + '/sitemap.xml', 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + ''.join(f'<url><loc>{URL}/{p}</loc></url>' for p in pages if p != '404.html') + '</urlset>')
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

js = sum(os.path.getsize(f'{DIST}/assets/js/{f}') for f in os.listdir(f'{DIST}/assets/js'))
if js > 60 * 1024:
    errors.append(f'JavaScript is {js // 1024} KB, over the 60 KB budget')

for w in warnings: print('WARNING', w)
if errors:
    print('\n'.join('ERROR ' + e for e in errors)); sys.exit(1)
print(f'OK: {len(pages)} pages built in dist/, all safety checks passed ({js // 1024} KB JS)')
