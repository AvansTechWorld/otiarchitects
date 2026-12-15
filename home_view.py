"""Home film: eight scroll chapters, the climate lens, the braced view and the sources panel.

The film is driven by src/data/timeline.json (look, camera path, callouts) and
content/climate.json (place and season copy, indicative figures with sources).
Everything shown in 3D also exists here as plain HTML.
"""
import html as _h
import json

E = _h.escape

PLACES = [('pom', 'Port Moresby'), ('lae', 'Lae'), ('daru', 'Daru')]
NAV = [('ch-hero', 'Hero'), ('ch-since', 'Since 1996'), ('ch-pom', 'Port Moresby'), ('ch-lae', 'Lae'),
       ('ch-daru', 'Daru'), ('ch-brace', 'Built to stand'), ('ch-services', 'Services'), ('ch-contact', 'Contact')]
ALT = {
    1: 'Illustrative model, not a specific project: wireframe building on a drawing grid before dawn',
    2: 'Illustrative model, not a specific project: dimension lines drawn along the plan at first light',
    3: 'Illustrative model, not a specific project: building on dry golden hills under a high sun',
    4: 'Illustrative model, not a specific project: building among rainforest canopy in steady rain',
    5: 'Illustrative model, not a specific project: raised building over tidal flats',
    6: 'Illustrative model, not a specific project: braced frame with cross bracing and roof ties',
    7: 'Illustrative model, not a specific project: seven lit bars showing the stages of a project',
    8: 'Illustrative model, not a specific project: building at dusk in a wide view',
}


def resp_html(cl, place, season):
    pl = cl['places'][place]
    s = pl['seasons'][season]
    lis = ''.join(f'<li>{E(x)}</li>' for x in s['response'])
    return (f'<h3>{E(s["title"])}</h3><p>{E(s["lead"])}</p><ul>{lis}</ul>'
            f'<p class="lens-promise">{E(cl["promise"])}</p>')


def build_home(R, g):
    E = g['E']
    site, projects, services = g['site'], g['projects'], g['services']
    cl, tl = g['CLIMATE'], g['TIMELINE']
    WA, PH_TEL, PH_DISP, EM = g['WA'], g['PH_TEL'], g['PH_DISP'], g['EM']
    date_label, faq_section, clients_html = g['date_label'], g['faq_section'], g['clients_html']
    h = site['hero']
    done = sum(1 for p in projects if p['status'] == 'completed')
    live = sum(1 for p in projects if p['status'] == 'current')

    by_place = {k: [(i, p) for i, p in enumerate(projects) if g['pplace'](p) == k] for k, _ in PLACES}

    def poster(n, place='pom', eager=False):
        return (f'<img class="cine-poster" src="{R}assets/images/posters/ch-{n}-{place}.webp" '
                f'alt="{E(ALT[n])}" width="1200" height="630" '
                f'loading="{"eager" if eager else "lazy"}" decoding="async">')

    def ch(i, id_, cls=''):
        return (f'<section class="cine-ch{(" " + cls) if cls else ""}" id="{id_}" data-chapter="{i}" '
                f'aria-labelledby="{id_}-t">')

    def proj_list(k):
        out = ''
        for i, p in by_place[k]:
            out += (f'<li><a href="{R}projects/{p["slug"]}.html" data-p="{i}"><b>{E(p["title"])}</b>'
                    f'<span>{E(p["location"])} &middot; {E(p["statusLabel"])} &middot; {E(date_label(p))}</span></a></li>')
        return out

    def proj_labels(k):
        return ''.join(
            f'<span class="cine-callout cine-proj" data-pt="p{i}" aria-hidden="true"><b>{E(p["title"])}</b>'
            f'<i>{E(p["location"])}</i><em>{E(p["statusLabel"])} &middot; {E(date_label(p))}</em></span>'
            for i, p in by_place[k])

    nav_html = ''.join(f'<button type="button" class="cbtn" data-go="{i}">{E(l)}</button>' for i, l in NAV)
    facts = [('Founded 1996', 'Independent and PNG-run'), ('40 years of practice', 'Managing Director'),
             (f'{done} completed projects', 'In the portfolio'), (f'{live} projects in progress', 'On site now'),
             ('100% nationally owned', 'Independent and PNG-run')]
    facts_html = ''.join(f'<div class="fact"><b>{E(b)}</b><span>{E(s)}</span></div>' for b, s in facts)
    wa_link = (f'<a href="{WA}" target="_blank" rel="noopener" data-wa="{E(WA)}">WhatsApp</a>' if WA else '')

    # lens controls (they drive the 3D look and every response panel on the page)
    def lbtn(kind, val, label, on=False):
        return (f'<button type="button" class="lbtn" data-lens-{kind}="{val}" '
                f'aria-pressed="{"true" if on else "false"}">{E(label)}</button>')

    lens = ('<div class="lens" id="lens">'
            '<p class="lens-h">Change the place or the season. The film, the light and the response below change with it.</p>'
            '<fieldset class="lens-set"><legend>Place</legend><div class="lens-btns">'
            + ''.join(lbtn('place', k, n, k == 'pom') for k, n in PLACES) + '</div></fieldset>'
            '<fieldset class="lens-set"><legend>Season</legend><div class="lens-btns">'
            + lbtn('season', 'dry', 'Show dry season', True) + lbtn('season', 'wet', 'Show wet season') +
            '</div></fieldset>'
            '<div class="lens-row"><label for="lensHour">Time of day <output id="lensHourOut" for="lensHour">12:00 pm</output></label>'
            '<input type="range" id="lensHour" min="6" max="18" step="0.5" value="12"></div>'
            '<div class="lens-row"><label for="lensTide">Tide at Daru <output id="lensTideOut" for="lensTide">Mid tide</output></label>'
            '<input type="range" id="lensTide" min="0" max="100" step="5" value="45"></div>'
            '<div class="lens-row lens-cmpctl"><label class="lens-chk"><input type="checkbox" id="lensCompare"> '
            'Compare two places side by side</label>'
            '<label class="sr" for="lensPlace2">Second place</label><select id="lensPlace2">'
            '<option value="lae">Lae</option><option value="daru">Daru</option><option value="pom">Port Moresby</option>'
            '</select></div>'
            '</div>')

    # chapter 3: Port Moresby, the climate lens
    pom = cl['places']['pom']
    lae = cl['places']['lae']
    daru = cl['places']['daru']
    ground = cl['ground']

    articles = []

    # 1 hero
    s0 = (f'<section class="cine-ch" id="ch-hero" data-chapter="0" data-name="Hero" data-place="pom" data-season="dry" aria-labelledby="ch-hero-t">'
          + poster(1, 'pom', True) +
          '<div class="cine-panel">'
          f'<p class="kicker">Architects in {E(g["CITY"])}, Papua New Guinea</p>'
          '<h1 id="ch-hero-t">Oti Architects</h1>'
          '<p class="cine-tag">Architects &amp; Project Managers</p>'
          f'<p class="lead">{E(h["sub"])}</p><div class="actions">'
          f'<a class="btn" href="{R}contact.html#enquire" data-enqopen>Start a project</a>'
          f'<a class="btn line" href="tel:{PH_TEL}">Call {PH_DISP}</a></div>'
          '<p class="cine-load"><button class="btn line" type="button" id="load3d" hidden>Load the 3D tour (about 0.9 MB)</button></p>'
          '<p class="note" id="cineMode">Illustrative model, not a specific project. The 3D tour loads only when your connection and device allow it, or when you ask.</p>'
          '</div>'
          '<span class="cine-callout" data-pt="mark" aria-hidden="true">Since 1996</span></section>')

    # 2 since 1996
    s1 = (f'<section class="cine-ch" id="ch-since" data-chapter="1" data-name="Since 1996" data-place="pom" aria-labelledby="ch-since-t">'
          + poster(2, 'pom') +
          '<div class="cine-panel wide"><h2 id="ch-since-t">Since 1996.</h2>'
          '<p class="lead">Founded on 8 February 1996. Nationally owned and based in Port Moresby, with work across '
          'the country.</p>'
          f'<div class="facts cine-facts"><div class="wrap">{facts_html}</div></div></div>'
          '<span class="cine-callout" data-pt="dim" aria-hidden="true">Founded 1996</span></section>')

    # 3 Port Moresby
    s2 = (f'<section class="cine-ch" id="ch-pom" data-chapter="2" data-name="Port Moresby" data-place="pom" data-season="dry" aria-labelledby="ch-pom-t">'
          + poster(3, 'pom') +
          '<div class="cine-panel wide climate"><h2 id="ch-pom-t">Port Moresby. Dry season, then the monsoon.</h2>'
          f'<p class="lead">{E(pom["summary"])}</p>'
          '<p class="note">Indicative figures. Sources and notes are listed below the film.</p>'
          + lens +
          f'<div class="lens-resps"><div class="lens-resp" data-cmp="a" aria-live="polite">{resp_html(cl, "pom", "dry")}</div>'
          f'<div class="lens-resp" data-cmp="b" hidden>{resp_html(cl, "lae", "wet")}</div></div>'
          '<h3 class="cine-sub">Projects in Port Moresby</h3>'
          f'<ul class="cine-work">{proj_list("pom")}</ul>'
          '<p class="note">Massing in the film is illustrative block massing, not the design of any project.</p>'
          f'<p><a class="link" href="{R}projects.html">View all projects</a></p></div>'
          + proj_labels('pom') +
          '<span class="cine-callout" data-pt="rain" aria-hidden="true">Pitched roofs and deep overhangs</span>'
          '<span class="cine-callout" data-pt="vent" aria-hidden="true">Cross-ventilation</span>'
          '<span class="cine-callout" data-pt="floor" aria-hidden="true">Raised floor level</span></section>')

    # 4 Lae
    s3 = (f'<section class="cine-ch" id="ch-lae" data-chapter="3" data-name="Lae" data-place="lae" data-season="wet" aria-labelledby="ch-lae-t">'
          + poster(4, 'lae') +
          '<div class="cine-panel wide"><h2 id="ch-lae-t">Lae. Rain in every month.</h2>'
          f'<p class="lead">{E(lae["summary"])}</p>'
          '<p class="note">Indicative figures. Sources and notes are listed below the film.</p>'
          f'<div class="lens-resp" data-cmp="a" aria-live="polite">{resp_html(cl, "lae", "wet")}</div>'
          '<h3 class="cine-sub">Projects in Lae</h3>'
          f'<ul class="cine-work">{proj_list("lae")}</ul>'
          '<p class="note">Massing in the film is illustrative block massing, not the design of any project.</p>'
          f'<p><a class="link" href="{R}projects.html">View all projects</a></p></div>'
          + proj_labels('lae') +
          '<span class="cine-callout" data-pt="rain" aria-hidden="true">Water managed all year</span>'
          '<span class="cine-callout" data-pt="vent" aria-hidden="true">Raised, ventilated floors</span></section>')

    # 5 Daru
    s4 = (f'<section class="cine-ch" id="ch-daru" data-chapter="4" data-name="Daru" data-place="daru" data-season="wet" aria-labelledby="ch-daru-t">'
          + poster(5, 'daru') +
          '<div class="cine-panel wide"><h2 id="ch-daru-t">Daru. Water decides the level.</h2>'
          f'<p class="lead">{E(daru["summary"])}</p>'
          '<p class="note">Indicative figures. Sources and notes are listed below the film.</p>'
          f'<div class="lens-resp" data-cmp="a" aria-live="polite">{resp_html(cl, "daru", "wet")}</div>'
          '<h3 class="cine-sub">Projects in Daru and Western Province</h3>'
          f'<ul class="cine-work">{proj_list("daru")}</ul>'
          '<p class="note">Massing in the film is illustrative block massing, not the design of any project.</p>'
          f'<p><a class="link" href="{R}projects.html">View all projects</a></p></div>'
          + proj_labels('daru') +
          '<span class="cine-callout" data-pt="floor" aria-hidden="true">Floor level above checked flood and tide levels</span>'
          '<span class="cine-callout" data-pt="tide" aria-hidden="true">Tide and storm surge</span></section>')

    # 6 built to stand
    brace_pts = ''.join(f'<li>{E(x)}</li>' for x in ground['points'])
    s5 = (f'<section class="cine-ch" id="ch-brace" data-chapter="5" data-name="Built to stand" aria-labelledby="ch-brace-t">'
          + poster(6, 'pom') +
          '<div class="cine-panel wide"><h2 id="ch-brace-t">Built to stand.</h2>'
          f'<p class="lead">{E(ground["text"])}</p>'
          f'<ul class="cine-list" id="braceList">{brace_pts}</ul>'
          '<div class="actions">'
          '<button class="btn" type="button" id="braceBtn" aria-pressed="false">Show how it is braced</button>'
          '<button class="btn line" type="button" id="shakeBtn" aria-pressed="false">Show gentle ground shake</button>'
          '<button class="btn line" type="button" id="shakeStop" hidden>Stop the shake</button></div>'
          '<p class="note" id="braceNote">The braced view highlights bracing, roof ties and load paths in the film. '
          'The ground shake is gentle and plays only after you press the button. '
          f'{E(ground["promise"])}</p>'
          '<span class="cine-callout" data-pt="brace" aria-hidden="true">Bracing, ties and load paths</span></div></section>')

    # 7 services
    stages = ''
    for i, sv in enumerate(services):
        stages += (f'<li><span class="n">{i + 1:02d}</span><div><h3>{E(sv["title"])}</h3><p>{E(sv["text"])}</p>'
                   f'<p class="cine-role"><b>You provide:</b> {E(sv.get("you", ""))} '
                   f'<b>We deliver:</b> {E(sv.get("deliver", sv["text"]))} '
                   f'<b>Decision point:</b> {E(sv.get("decision", ""))}</p></div></li>')
    s6 = (f'<section class="cine-ch" id="ch-services" data-chapter="6" data-name="Services" aria-labelledby="ch-services-t">'
          + poster(7, 'pom') +
          '<div class="cine-panel wide"><h2 id="ch-services-t">From first sketch to handover.</h2>'
          '<p class="lead">Seven stages. Each stage lights part of the building in the film. One fixed fee, quoted after '
          'scoping.</p>'
          f'<ol class="cine-stages">{stages}</ol>'
          f'<p><a class="link" href="{R}services.html">How the seven stages run</a></p>'
          '<span class="cine-callout" data-pt="stage" aria-hidden="true">One fixed fee, quoted after scoping</span>'
          '</div></section>')

    # 8 contact
    s7 = (f'<section class="cine-ch" id="ch-contact" data-chapter="7" data-name="Contact" aria-labelledby="ch-contact-t">'
          + poster(8, 'pom') +
          '<div class="cine-panel wide contact"><h2 id="ch-contact-t">Have a project in mind?</h2>'
          '<p class="lead">Tell us what you want to build, where, and when. We reply by phone or email.</p>'
          '<div class="cine-form" id="enquire">' + g['enquiry_form']('h', R, inline=True) + '</div>'
          f'<p class="cine-contact"><a href="tel:{PH_TEL}">Call {PH_DISP}</a> &middot; '
          f'<a href="mailto:{EM}">{EM}</a> &middot; {wa_link}</p>'
          f'<p class="note">{E(site["postal"])} &middot; {E(g["HOURS"])}</p>'
          '<span class="cine-callout" data-pt="contact" aria-hidden="true">Port Moresby</span></div></section>')

    # sources and notes
    src_by = {s['id']: s for s in cl['sources']}

    def fig_rows(figs):
        out = ''
        for f in figs:
            s = src_by.get(f['source'], {})
            cav = f' <span class="src-cav">{E(f["caveat"])}</span>' if f.get('caveat') else ''
            out += (f'<li><b>{E(f["label"])}:</b> {E(f["value"])}. <em>Indicative.</em>{cav} '
                    f'<span class="src-ref">Source: {E(s.get("publisher", f["source"]))}, '
                    f'{E(s.get("title", ""))} ({E(f["date"])}).</span></li>')
        return out

    src_list = ''.join(
        f'<li><b>{E(s["publisher"])}</b>. {E(s["title"])}. {E(s["date"])}. {E(s.get("note", ""))}</li>'
        for s in cl['sources'])
    sources = ('<section class="sec" id="climate-sources"><div class="wrap">'
               '<p class="kicker">Sources and notes</p><h2>Climate figures, sources and dates.</h2>'
               f'<p class="lead">{E(cl["label"])}</p>'
               f'<h3>National</h3><ul class="src-list">{fig_rows(cl["national"])}</ul>'
               + ''.join(f'<h3>{E(cl["places"][k]["name"])}</h3><ul class="src-list">'
                         f'{fig_rows(cl["places"][k]["figures"])}</ul>'
                         f'<p class="src-note">{E(cl["places"][k]["note"])}</p>' for k, _ in PLACES) +
               f'<h3>{E(ground["title"])}</h3><p>{E(ground["text"])} {E(ground["promise"])}</p>'
               f'<h3>Sources</h3><ol class="src-list src-all">{src_list}</ol>'
               '<p class="note">Figures are indicative and rounded. Station records differ. Check the linked sources '
               'and confirm site-specific levels, wind and seismic design with a survey and a structural engineer for '
               'each project.</p>'
               f'<p><a class="link" href="{R}insights.html">Notes on building for these climates</a></p>'
               '</div></section>')

    # data for the scene and the lens: the same files the build read
    def jdata(o):
        return json.dumps(o, separators=(',', ':')).replace('<', '\\u003c')

    tpi = '<p class="sr" lang="tpi">Kam toktok wantaim mipela. Come and talk with us.</p>'
    return ('<div class="cine" id="cine" data-cine>'
            '<div class="cine-pin" aria-hidden="true"><canvas id="cineCanvas" aria-hidden="true"></canvas>'
            '<div class="cine-fx" aria-hidden="true"><i class="cine-vig"></i><i class="cine-grain"></i></div></div>'
            f'<nav class="cine-nav" aria-label="Chapters"><div class="cine-btns">{nav_html}</div>'
            f'<p class="cine-pos" id="cinePos" role="status" aria-live="polite">Chapter 1 of {len(NAV)}: Hero</p></nav>'
            + s0 + s1 + s2 + s3 + s4 + s5 + s6 + s7 +
            f'<script type="application/json" id="cineTimeline">{jdata(tl)}</script>'
            f'<script type="application/json" id="climateData">{jdata(cl)}</script>'
            '</div>'
            '<audio id="sndAudio" loop preload="none" data-src="' + R + 'assets/audio/" hidden></audio>'
            + sources
            + f'<section class="sec tint"><div class="wrap"><p class="kicker">Clients</p>'
            f'<h2>Clients we have worked for.</h2>{clients_html(R)}</div></section>'
            + faq_section(R, limit=5))
