#!/usr/bin/env python3
"""Build ariforme.org: writes docs/*.html from the page content below.

Every page shares one header, footer and stylesheet. Edit the content here, run
`python3 build.py`, check the pages in a browser, then commit and push (GitHub Pages
serves the docs/ folder). Copy follows the ARI communications guide; run its copy
check (section 9) on any change.

PREVIEW = True adds a "preview" banner and keeps search engines out. It has been False
since launch (Dec 28, 2026).
"""
import base64
import hashlib
import math
import json
from html import escape
from pathlib import Path

PREVIEW = False
OUT = Path(__file__).parent / "docs"

GOFUNDME = "https://www.gofundme.com/f/fund-cmp-corridor-intervenors"
CAMPAIGN = "https://stopthecmpline.com"
EMAIL = "contact@ariforme.org"

SITE = "https://ariforme.org"
# Search titles and descriptions (approved Dec 29, 2026). Pages not listed use their own.
SEO = {
    "index.html": ('Alliance for Responsible Infrastructure | Maine',
        'A volunteer coalition working toward real progress for all of Maine: energy infrastructure that meets the real need, does the least harm and gives people a say.'),
    "about.html": ('About ARI | Alliance for Responsible Infrastructure, Maine',
        'Meet the volunteer coalition of Maine neighbors, guided by industry and policy experts, working to improve how Maine plans for its future.'),
    "principles.html": ('Our Principles for Responsible Infrastructure in Maine',
        'Five principles: meet the real need, do the least harm, protect what makes Maine, Maine, give people a real say, and reward better solutions.'),
    "what-we-do.html": ('Energy Advocacy and Education in Maine | ARI',
        "How ARI works on Maine's energy infrastructure: advocacy at the Public Utilities Commission and in Augusta, public education and thought leadership."),
    "campaigns.html": ("Campaigns: CMP's Greater Portland Transmission Line | ARI",
        "ARI's current campaign calls for an independent review of CMP's proposed 115 kV transmission line in Greater Portland."),
    "resources.html": ('Maine Energy and Transmission Resources | ARI',
        'How to comment at the Maine PUC, plus key utility cases, agencies, groups and news on transmission and grid planning in Maine.'),
    "work-with-us.html": ('Volunteer or Partner With ARI in Maine',
        'Volunteer, partner with us, or tell us about an infrastructure project in Maine that concerns you.'),
    "contact.html": ('Contact ARI | Press and General Inquiries',
        'Contact the Alliance for Responsible Infrastructure in Maine for press inquiries and general questions.'),
    "donate.html": ('Donate to the Alliance for Responsible Infrastructure',
        'Help make sure Maine gets the right solutions and its communities are protected. ARI is run entirely by volunteers.'),
}
JSONLD = json.dumps({
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "Organization", "@id": SITE + "/#organization", "name": "Alliance for Responsible Infrastructure",
         "alternateName": "ARI", "url": SITE + "/", "logo": SITE + "/assets/ari-logo.png", "email": EMAIL,
         "description": SEO["index.html"][1], "areaServed": {"@type": "State", "name": "Maine"}},
        {"@type": "WebSite", "name": "Alliance for Responsible Infrastructure", "alternateName": "ARI", "url": SITE + "/",
         "publisher": {"@id": SITE + "/#organization"}},
        {"@type": "WebSite", "name": "Stop the CMP Line", "url": "https://www.stopthecmpline.com/",
         "publisher": {"@id": SITE + "/#organization"}},
    ],
})
SLUGS = []

NAV = [("about.html", "About"), ("what-we-do.html", "What We Do"),
       ("campaigns.html", "Campaigns"), ("resources.html", "Resources"),
       ("work-with-us.html", "Work With Us"),
       ("contact.html", "Contact")]


def asset_version(name):
    """Changes whenever the file changes, so browsers never pair a new page with an old saved copy."""
    return hashlib.sha256((OUT / "assets" / name).read_bytes()).hexdigest()[:8]


def signup(dark=False):
    return f"""<form class="signup" novalidate>
  <input type="email" name="email" aria-label="Your email address" placeholder="Your email address" autocomplete="email" required>
  <button type="submit">Stay in the loop</button>
</form>
<p class="signup-msg" hidden></p>"""


def page(slug, title, body, desc, pills=None):
    cur = ' aria-current="page"'
    nav = "\n".join(
        f'<a href="{h}"{cur if h == slug else ""}>{t}</a>' for h, t in NAV)
    pill_html = ""
    if pills:
        links = "".join(f'<a href="#{a}">{t}</a>' for a, t in pills)
        pill_html = f'<nav class="pills" aria-label="On this page"><div class="wrap">{links}</div></nav>'
    robots = '<meta name="robots" content="noindex, nofollow">\n' if PREVIEW else ""
    banner = ('<div class="preview">Preview of the new ariforme.org: not launched yet. '
              'Links are still being checked.</div>\n') if PREVIEW else ""
    full_title, desc = SEO.get(slug, (f"{title} | Alliance for Responsible Infrastructure", desc))
    full_title, desc = escape(full_title), escape(desc)
    address = f"{SITE}/" if slug == "index.html" else f"{SITE}/{slug}"
    SLUGS.append(address)
    jsonld = f'<script type="application/ld+json">{JSONLD}</script>\n' if slug == "index.html" else ""
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
{robots}<link rel="canonical" href="{address}">
<meta property="og:site_name" content="Alliance for Responsible Infrastructure">
<meta property="og:type" content="website">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{address}">
<meta property="og:image" content="{SITE}/assets/share.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{jsonld}<link rel="icon" href="assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..800&family=Source+Sans+3:wght@400;600;700&display=swap">
<link rel="stylesheet" href="assets/site.css?v={asset_version("site.css")}">
</head>
<body>
{banner}<header class="site-header">
  <div class="wrap">
    <a class="logo" href="index.html"><img src="assets/ari-logo.png" alt="ARI: Alliance for Responsible Infrastructure" width="287" height="44"></a>
    <button class="menu-toggle" aria-controls="site-nav" aria-expanded="false">Menu</button>
    <nav class="nav" id="site-nav" aria-label="Main">
{nav}
<a class="btn btn-donate" href="donate.html">Donate</a>
    </nav>
  </div>
</header>
{pill_html}
<main>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="cols">
      <div>
        <img src="assets/ari-logo-white.png" alt="Alliance for Responsible Infrastructure" width="260" height="40">
        <p>Working toward real progress for all of Maine.</p>
      </div>
      <div>
        <h3>Explore</h3>
        <ul>
          <li><a href="about.html">About</a></li>
          <li><a href="principles.html">What We Stand For</a></li>
          <li><a href="what-we-do.html">What We Do</a></li>
          <li><a href="campaigns.html">Campaigns</a></li>
          <li><a href="resources.html">Resources</a></li>
          <li><a href="work-with-us.html">Work With Us</a></li>
          <li><a href="contact.html">Contact</a></li>
          <li><a href="donate.html">Donate</a></li>
        </ul>
      </div>
      <div>
        <h3>Get in touch</h3>
        <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p>Current campaign: <a href="{CAMPAIGN}">stopthecmpline.com</a></p>
      </div>
      <div>
        <h3>Stay in the loop</h3>
        {signup(dark=True)}
      </div>
    </div>
    <p class="fine">&copy; <span id="year">2026</span> Alliance for Responsible Infrastructure &middot; Greater Portland, Maine &middot; <a href="photo-credits.html">Photo credits</a></p>
  </div>
</footer>
<script src="assets/site.js?v={asset_version("site.js")}"></script>
</body>
</html>
"""
    (OUT / slug).write_text(html, encoding="utf-8")


# ---------------------------------------------------------------- shared copy
PRINCIPLES = [
    ("Meet the real need with the right solution",
     "Maine needs reliable power at a price people can afford. Every project should start with an independently checked need, then a fair comparison of the ways to meet it."),
    ("Do the least harm",
     "Co-locate utility assets with transportation corridors to avoid homes, schools and public spaces. Where lines must pass close to them, bury those stretches to protect people, property values and the environment. Independently assess alternative solutions first."),
    ("Protect what makes Maine, Maine",
     "Infrastructure should fit the places and close-knit communities people live here for, not run over them."),
    ("People deserve a real say",
     "Engage communities early, so they have a meaningful say in decisions that shape their future and projects work alongside the values we're working to protect."),
    ("Reward better solutions",
     "The current system isn't working. Affordability and sustainability call for a different approach: rules that foster innovation, and incentives that reward saving customers money, not just building more."),
]
PROGRAMS = [
    ("advocacy", "Advocacy",
     "We work through the public process: before the Maine Public Utilities Commission, with town councils, and in Augusta."),
    ("education", "Education",
     "We help neighbors understand what's proposed and how to take part, with maps, plain-language guides and kitchen-table talks."),
    ("thought-leadership", "Thought leadership",
     "We write and brief on how Maine plans its grid, so the next project starts from the right question."),
]

# Principles wheel. One entry per principle, same order as PRINCIPLES: (id, color, short label lines).
# Used on the home page slide (links to principles.html) and on principles.html (opens the matching text).
WHEEL_PARTS = [
    ("real-need", "#F2C263", ["Need drives", "the solution"]),
    ("least-harm", "#8FCDA8", ["Do the", "least harm"]),
    ("protect-maine", "#8ABEDD", ["Protect", "Maine"]),
    ("real-say", "#F09A78", ["Engage", "communities"]),
    ("better-solutions", "#C6B3E3", ["Reward", "better", "solutions"]),
]


MARK_W, MARK_H = 243, 89
# The "ARI" from the logo, inlined so it also shows inside the small card image.
ARI_MARK = "data:image/png;base64," + base64.b64encode((OUT / "assets/ari-mark.png").read_bytes()).decode()


def wheel_art(uid, gap, line):
    """Five arrows: a colored outline (class o) and a white inside (class i), with even gaps. Returns (defs, [svg per arrow])."""
    c, ro, ri, tip = 260, 250, 116, 11
    rm = (ro + ri) / 2

    def pt(r, a):
        a = math.radians(a)
        return f"{c + r * math.sin(a):.1f},{c - r * math.cos(a):.1f}"
    defs, arrows = "", []
    for i, (_, color, _) in enumerate(WHEEL_PARTS):
        a0, a1 = i * 72 - 36 - tip / 2, i * 72 + 36 - tip / 2
        d = (f"M{pt(ro, a0)}A{ro},{ro} 0 0 1 {pt(ro, a1)}L{pt(rm, a1 + tip)}L{pt(ri, a1)}"
             f"A{ri},{ri} 0 0 0 {pt(ri, a0)}L{pt(rm, a0 + tip)}Z")
        for k, w in (("o", gap), ("i", gap + 2 * line)):
            defs += (f'<mask id="{uid}{k}{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="520" height="520">'
                     f'<path d="{d}" fill="#fff" stroke="#000" stroke-width="{w}"/></mask>')
        arrows.append(f'<path class="o" d="{d}" fill="{color}" mask="url(#{uid}o{i})"/>'
                      f'<path class="i" d="{d}" fill="#fff" mask="url(#{uid}i{i})"/>')
    return f"<defs>{defs}</defs>", arrows


def hub(w):
    h = w * MARK_H / MARK_W
    return f'<image href="{ARI_MARK}" x="{260 - w / 2}" y="{260 - h / 2:.1f}" width="{w}" height="{h:.1f}"/>'


def wheel(uid, prefix=""):
    defs, arrows = wheel_art(uid, 8, 7)
    nudge = [(0, 0), (2, -3), (2, 0), (11, -5), (0, 0)]
    parts = ""
    for i, ((pid, color, lines), art, (title, _)) in enumerate(zip(WHEEL_PARTS, arrows, PRINCIPLES)):
        a = math.radians(i * 72 + 3)
        x, y = 260 + 185 * math.sin(a) + nudge[i][0], 260 - 185 * math.cos(a) + nudge[i][1] - (len(lines) - 1) * 12 + 7
        text = "".join(f'<text x="{x:.1f}" y="{y + k * 24:.1f}">{s}</text>' for k, s in enumerate(lines))
        parts += f'<a href="{prefix}#{pid}" data-principle="{pid}" aria-label="{title}">{art}{text}</a>'
    return (f'<svg class="wheel" viewBox="0 0 520 520" role="group" aria-label="ARI\'s five principles, each leading to the next">'
            f"{defs}{parts}{hub(138)}</svg>")


def wheel_icon():
    defs, arrows = wheel_art("w", 18, 22)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 520">'
            + defs + "".join(arrows) + hub(160) + "</svg>")


principles_short = "\n".join(
    f'<li style="--c:{color}"><a href="principles.html#{pid}">{t}</a></li>' for (pid, color, _), (t, _) in zip(WHEEL_PARTS, PRINCIPLES))
(OUT / "assets/photos/principles-wheel-small.svg").write_text(wheel_icon(), encoding="utf-8")

# ---------------------------------------------------------------- home
principles_list = "\n".join(
    f'<details class="pdetail" name="principle" id="{pid}" style="--c:{color}"{" open" if n == 0 else ""}><summary><h2>{t}</h2></summary><p>{d}</p></details>'
    for n, ((pid, color, _), (t, d)) in enumerate(zip(WHEEL_PARTS, PRINCIPLES)))
program_cards = "\n".join(
    f'<div class="card"><h3>{t}</h3><p>{d}</p><a class="more" href="what-we-do.html#{a}">More on {t.lower()} &rarr;</a></div>'
    for a, t, d in PROGRAMS)

TILES = [
    ("who-we-are", "Who we are", "Mainers with the expertise to help build it right",
     "Neighbors from many backgrounds, giving our time to improve how Maine plans for its future.",
     "Meet ARI", "about.html", "mackworth.jpg", "Mackworth Island and the Falmouth shore from the air"),
    ("what-we-stand-for", "What we stand for", "The right solution, at a price people can afford",
     "Five principles guide our work, from meeting the real need to rewarding better solutions.",
     "Read our principles", "principles.html", "principles-wheel.svg", ""),
    ("what-we-do", "What we do", "Advocacy, education and thought leadership",
     "We work at the Public Utilities Commission, in town halls and in Augusta, and we help neighbors take part.",
     "See our work", "what-we-do.html", "house-chamber.jpg", "The House chamber in the Maine State House, Augusta"),
    ("current-campaign", "Current campaign", "CMP's Greater Portland Transmission Upgrades",
     "We're asking for an independent check on what Greater Portland really needs before any new high-voltage line is approved.",
     "See the campaign", "campaigns.html", "route.jpg", "Aerial map of Greater Portland showing CMP's proposed route: the new line in orange, rebuilt lines in yellow"),
    ("work-with-us", "Work with us", "Let's build it right, together",
     "Volunteer, partner with us, or tell us about a project you're concerned about.",
     "Get involved", "work-with-us.html", "hands.jpg", "A group of people stacking their hands together"),
]
page_links = "\n".join(f'<a href="{t[5]}">{t[1]}</a>' for t in TILES)
# On phones the campaign slide uses a closer crop of the route map.
PHONE_PHOTO = '<source media="(max-width:600px)" srcset="assets/photos/route-phone.jpg">'
MAP_NOTE = '\n  <p class="photo-note">CMP\'s proposed route, illustrative. Imagery &copy; Esri, Maxar, Earthstar Geographics</p>'
slides = "\n".join(f"""<article class="slide{" slide-wheel" if a == "what-we-stand-for" else ""}" role="group" aria-roledescription="slide" aria-label="{n} of {len(TILES) + 1}" aria-hidden="true" inert>
  {wheel("wh", "principles.html") if a == "what-we-stand-for" else f'<picture>{PHONE_PHOTO if a == "current-campaign" else ""}<img class="bg bg-{a}" src="assets/photos/{img}" alt="{alt}"></picture>'}
  <div class="wrap">
    <p class="kicker">{k}</p>
    <h2>{h}</h2>
    <p class="sub">{t}</p>
    <p><a class="btn btn-primary" href="{url}">{b} &rarr;</a></p>
  </div>{MAP_NOTE if a == "current-campaign" else ""}
</article>""" for n, (a, k, h, t, b, url, img, alt) in enumerate(TILES, 2))
cards = "\n".join(f"""<a class="mini" href="{url}">
  <img src="assets/photos/{img.replace('.jpg', '-small.jpg').replace('.svg', '-small.svg')}" alt="" loading="lazy">
  <span><b>{k}</b>{h}</span>
</a>""" for a, k, h, t, b, url, img, alt in TILES)
dots = "".join(f'<button type="button" class="dot" aria-label="Show slide {n}: {k}"></button>'
               for n, k in enumerate(["Welcome"] + [t[1] for t in TILES], 1))

home = f"""
<section class="slider" id="slider" aria-roledescription="carousel" aria-label="Highlights">
<article class="slide on" role="group" aria-roledescription="slide" aria-label="1 of {len(TILES) + 1}">
  <img class="bg bg-welcome" src="assets/photos/casco-bay.jpg" alt="Portland, its harbor and the islands of Casco Bay from the air">
  <div class="wrap">
    <h1>Working toward real progress for all of Maine</h1>
    <p class="sub">The way we plan and pay for infrastructure isn't working. We're helping build a better one.</p>
    <nav class="hero-links" aria-label="Learn more">
{page_links}
    </nav>
  </div>
</article>
{slides}
<div class="slider-ctl"><div class="wrap">
  <div class="dots">{dots}</div>
  <div class="ctl-btns"><button type="button" class="prev" aria-label="Previous slide">&larr;</button><button type="button" class="pause">Pause</button><button type="button" class="next" aria-label="Next slide">&rarr;</button></div>
</div></div>
</section>

<section class="minis" aria-label="Sections"><div class="wrap">
{cards}
</div></section>

<section class="block home-feature" id="featured">
  <div class="wrap featured">
    <a class="feature" href="files/better-way-maine-grid.pdf" target="_blank" rel="noopener">
      <img src="assets/photos/deck-better-way.jpg" alt="Cover slide: A better way to plan and pay for Maine's grid" loading="lazy">
    </a>
    <div>
      <p class="kicker">Featured thought leadership</p>
      <h2>A better way to plan and pay for Maine's grid</h2>
      <p>How Maine can meet real needs, protect communities and reward savings.</p>
      <p><a class="btn btn-primary" href="files/better-way-maine-grid.pdf" aria-label="Read more: A better way to plan and pay for Maine's grid (PDF, opens in a new tab)" target="_blank" rel="noopener">Read more &rarr;</a></p>
    </div>
  </div>
</section>

<section class="block" id="stay-informed">
  <div class="wrap narrow">
    <p class="kicker">Stay informed</p>
    <h2>Get our updates</h2>
    <p>Short updates when something happens, and what you can do about it.</p>
    {signup()}
  </div>
</section>

<section class="block band" id="support">
  <div class="wrap narrow">
    <h2>Support the work</h2>
    <p>ARI is run entirely by volunteers. Donations go toward the independent experts and legal counsel who support active cases, and toward our mission.</p>
    <p><a class="btn btn-primary" href="donate.html">Donate</a> &nbsp; <a class="btn btn-ghost" href="work-with-us.html#volunteer">Volunteer</a></p>
  </div>
</section>
"""
page("index.html", "Home", home,
     "The Alliance for Responsible Infrastructure: working toward real progress for all of Maine. The way we plan and pay for infrastructure isn't working. We're helping build a better one.")

# ---------------------------------------------------------------- about
about = f"""
<section class="page-hero"><div class="wrap">
  <h1>About ARI</h1>
  <p>A volunteer coalition of neighbors from many backgrounds, working to improve how Maine plans for its future.</p>
</div></section>

<section class="block" id="who-we-are">
  <div class="wrap narrow">
    <h2>Who we are</h2>
    <p>The Alliance for Responsible Infrastructure (ARI) is a volunteer coalition of neighbors from many backgrounds. Guided by industry and policy experts, our team includes engineers, data scientists, technologists, biologists, epidemiologists, economists, lawyers, community organizers and concerned residents. Together, we're working with communities and with state and local officials to improve how Maine plans for its future.</p>
    <p>We support the investment Maine needs to grow. We bring independent analysis and local knowledge to the decisions that shape it, so the communities that live with Maine's infrastructure have a real voice in how it's planned.</p>
  </div>
</section>

<section class="block alt" id="mission">
  <div class="wrap narrow">
    <h2>What ARI stands for</h2>
    <p>ARI stands for responsible, sustainable investment in the infrastructure Maine needs to grow, balanced with protecting and preserving the communities, landscapes and quality of life that make Maine, Maine.</p>
    <p>We are for building what Maine needs. We are for getting it right: the real need, independently checked, met in the way that does the least harm. We support electrification and sustainability, and we believe Maine can meet those goals responsibly.</p>
    <p id="principles">Five principles guide our work:</p>
    <ul class="plist">
{principles_short}
    </ul>
    <p><a class="btn btn-primary" href="principles.html">Read our principles &rarr;</a></p>
  </div>
</section>

<section class="block" id="how-we-work">
  <div class="wrap narrow">
    <h2>How we work</h2>
    <p><strong>Facts from the public record.</strong> Our figures come from public sources, usually the utility's own filings, or from our own analysis of public data. We cite our sources and label our estimates.</p>
    <p><strong>Through the public process.</strong> In the CMP case before the Maine Public Utilities Commission, the parties are the Landowner Intervenors, residents whose property and neighborhoods the line would affect. ARI coordinates their work.</p>
    <p><strong>In Augusta.</strong> We work with lawmakers to explore solutions for community protections, stronger review, and market incentives that reward savings.</p>
    <p><strong>In our communities.</strong> We work with residents, municipal leadership, community groups, and other nonprofits to explain what's proposed and help residents take part in decisions.</p>
    <p><strong>Volunteers first.</strong> ARI is run by neighbors pitching in whatever volunteer hours they can. If you'd like to help, <a href="work-with-us.html#volunteer">get in touch</a>.</p>
  </div>
</section>
"""
page("about.html", "About", about,
     "About the Alliance for Responsible Infrastructure, a volunteer coalition of neighbors from many backgrounds.",
     pills=[("who-we-are", "Who we are"), ("mission", "What ARI stands for"), ("how-we-work", "How we work")])

# ---------------------------------------------------------------- what we do
wwd = f"""
<section class="page-hero"><div class="wrap">
  <h1>What We Do</h1>
  <p>Three kinds of work, all aimed at infrastructure that meets the real need and does the least harm.</p>
</div></section>

<section class="block" id="advocacy">
  <div class="wrap narrow">
    <p class="kicker">Advocacy</p>
    <h2>Making the case where decisions are made</h2>
    <p>We work through the public process: before the Maine Public Utilities Commission, with town councils, and in Augusta. In the CMP case, ARI coordinates the Landowner Intervenors, who are parties to the case.</p>
    <p>Outside the case, we work with lawmakers to explore solutions for community protections, such as setbacks near homes, stronger review, and market incentives that reward savings. We also work with residents, municipal leadership, community groups, and other nonprofits to explain what's proposed and help people take part in decisions.</p>
    <p><a class="more" href="campaigns.html">See our campaigns &rarr;</a></p>
  </div>
</section>

<section class="block alt" id="education">
  <div class="wrap narrow">
    <p class="kicker">Education</p>
    <h2>Helping neighbors understand and take part</h2>
    <p>We help neighbors understand what's proposed and how to take part: maps and impact analysis built from public data, plain-language handouts, a guide to filing a public comment, and kitchen-table talks. Our figures come from the public record or our own analysis of public data, with sources.</p>
    <p><a class="more" href="resources.html#have-your-say">How to have your say &rarr;</a></p>
  </div>
</section>

<section class="block" id="thought-leadership">
  <div class="wrap featured">
    <div>
    <p class="kicker">Thought leadership</p>
    <h2>Better ways to plan Maine's grid</h2>
    <p>We write and brief on how Maine plans its grid: independent review of need, fuller use of existing lines before building new ones, co-location along transportation corridors, and utility incentives that reward saving customers money. Op-eds in our series are written by members, in their own voices.</p>
    <p><a class="more" href="resources.html#reform-voices">Others working on reform &rarr;</a></p>
    </div>
    <a class="feature" href="files/better-way-maine-grid.pdf" target="_blank" rel="noopener">
      <img src="assets/photos/deck-better-way.jpg" alt="Cover slide: A better way to plan and pay for Maine's grid" loading="lazy">
      <span><b>Featured</b><strong>A better way to plan and pay for Maine's grid</strong>Read more &rarr;</span>
    </a>
  </div>
</section>
<section class="block band" id="work-with-us">
  <div class="wrap narrow">
    <h2>Work with us</h2>
    <p>Volunteer, partner with us, or tell us about a project you're concerned about.</p>
    <p><a class="btn btn-primary" href="work-with-us.html">Get involved &rarr;</a></p>
  </div>
</section>
"""
page("what-we-do.html", "What We Do", wwd,
     "ARI's advocacy, education and thought leadership on responsible infrastructure in Maine.",
     pills=[("advocacy", "Advocacy"), ("education", "Education"), ("thought-leadership", "Thought leadership")])

# ---------------------------------------------------------------- campaigns
camp = f"""
<section class="page-hero"><div class="wrap">
  <h1>Campaigns</h1>
  <p>Where we're working now.</p>
</div></section>

<section class="block" id="current">
  <div class="wrap">
    <div class="campaign">
      <p class="kicker">Current campaign &middot; Maine PUC Docket 2025-00276</p>
      <h2>CMP's Greater Portland Transmission Upgrades</h2>
      <p>CMP proposes a new 115 kV line whose route would do lasting damage to neighborhoods, the Falmouth school campus and conserved land. We're asking for an independent check on what Greater Portland really needs. If a need is established, we want the right solution worked out together, along existing highway and rail corridors rather than through neighborhoods.</p>
      <p>Everything about the case, the impacts, the dates and what you can do is on the campaign site.</p>
      <p><a class="btn btn-primary" href="{CAMPAIGN}">Visit stopthecmpline.com &rarr;</a></p>
    </div>
  </div>
</section>

<section class="block alt" id="past">
  <div class="wrap narrow">
    <h2>Past campaigns</h2>
    <p>The CMP case is our first. Campaigns will be listed here when they finish, with what came of them.</p>
  </div>
</section>
"""
page("campaigns.html", "Campaigns", camp, "ARI's campaigns, starting with CMP's proposed Greater Portland transmission line.")

# ---------------------------------------------------------------- resources


def res(items):
    out = []
    for it in items:
        title, url, meta, desc = it[:4]
        stance = it[4] if len(it) > 4 else ""
        s = f'<p class="stance">{stance}</p>' if stance else ""
        m = f' <span class="meta">&middot; {meta}</span>' if meta else ""
        out.append(f'<li><a class="title" href="{url}">{title}</a>{m}<p>{desc}</p>{s}</li>')
    return '<ul class="res-list">\n' + "\n".join(out) + "\n</ul>"


have_your_say = res([
    ("How to file a public comment (PDF)", "https://www.maine.gov/meopa/sites/maine.gov.meopa/files/inline-files/Filing%20a%20public%20comment.pdf",
     "Office of the Public Advocate", "Step-by-step guide to commenting in a PUC case."),
    ("Filing comments in a case docket (PDF)", "https://www.maine.gov/meopa/sites/maine.gov.meopa/files/inline-files/Filing%20Comments%20in%20a%20Case%20Docket.pdf",
     "Office of the Public Advocate", "How to attach your comments to a specific case."),
    ("Commenting vs. taking part as a party (PDF)", "https://www.maine.gov/meopa/sites/maine.gov.meopa/files/inline-files/Case%20participation.pdf",
     "Office of the Public Advocate", "The difference between filing a comment and intervening in a case."),
    ("How to participate", "https://www.maine.gov/mpuc/about/how-to-participate",
     "Maine Public Utilities Commission", "The Commission's own guide to taking part in its cases."),
    ("PUC case search", "https://mpuc-cms.maine.gov/CQM.Public.WebUI/",
     "Maine Public Utilities Commission", "Look up any case by its docket number, for example 2025-00276. Comments filed there are public."),
])

key_cases = res([
    ("CMP Greater Portland Transmission Upgrades", "https://mpuc-cms.maine.gov/CQM.Public.WebUI/",
     "Docket 2025-00276", "CMP's request for approval of a new 115 kV line and substation work from Cumberland to Portland. The PUC is reviewing it now. ARI coordinates the Landowner Intervenors in the case. Search the docket number in the PUC's case system; more on <a href=\"" + CAMPAIGN + "\">stopthecmpline.com</a>."),
    ("Falmouth Town Council resolution", "https://www.falmouthme.org/m/newsflash/home/detail/126",
     "Town of Falmouth, Oct 2026", "The Council's resolution opposing CMP's application as submitted."),
    ("CMP's 2026 rate case", "https://themainemonitor.org/regulator-considering-cmp-whistleblower-complaint-rate-case/",
     "The Maine Monitor, Nov 20, 2026", "The PUC denied part of CMP's temporary rate increase in October and is weighing a whistleblower complaint in the case. A decision is expected in 2027."),
    ("CMP's five-year rate plan, dismissed", "https://www.maine.gov/meopa/about/news/public-advocate-applauds-puc-decision-dismiss-cmps-five-year-rate-proposal",
     "Office of the Public Advocate, Nov 2025", "The PUC dismissed CMP's five-year rate proposal in November 2025."),
    ("Non-wires alternatives assessment (PDF)", "https://www.maine.gov/mpuc/sites/maine.gov.mpuc/files/inline-files/NWA%20Report-Final.pdf",
     "Maine Public Utilities Commission, 2026", "The PUC's look at alternatives to building new wires."),
    ("New England Clean Energy Connect (NECEC)", "https://www.courts.maine.gov/news/necec/2022me48.pdf",
     "History &middot; Docket 2017-00232", "CMP's line from Québec to Lewiston. Voters rejected it in 2021; the courts let it be finished, and it was energized in January 2026. Link: the Maine Supreme Judicial Court's 2022 opinion."),
    ("New federal permitting law (BAAJA)", "https://bipartisanpolicy.org/explainer/explaining-the-bipartisan-american-affordability-and-jobs-act/",
     "Signed Dec 3, 2026 &middot; explainer from the Bipartisan Policy Center", "Lets federal regulators permit interstate lines of 230 kV and up when a state denies them or doesn't act within a year. For lines under 230 kV, like CMP's proposed 115 kV line, the PUC remains the last full review."),
    ("Northern Pass (New Hampshire)", "https://www.nhpr.org/nh-news/2018-02-01/site-evaluation-committee-casts-unanimous-vote-against-northern-pass-project",
     "NHPR, Feb 1, 2018", "New Hampshire's siting committee unanimously denied this line in 2018, citing effects on the region, tourism and property values. The project was abandoned in 2019. A regional comparison; New Hampshire's law differs from Maine's."),
])

reform = res([
    ("Delivering Maine's Energy Future", "https://runtefor146.org/#energy",
     "Rep. Gerry Runte (D-York), Energy, Utilities and Technology Committee", "A framework and three draft bills: define each grid need first, compare new wires with demand flexibility, storage and local generation on equal terms, tie utility earnings to customer outcomes, and lower the cost of financing transmission. Includes a one-page summary and the bill drafts."),
    ("LD 2113 (2026): long-range grid strategy", "https://legislature.maine.gov/legis/bills/display_ps.asp?ld=2113&snum=132",
     "Maine Legislature", "Rep. Runte's 2026 bill to tie utility planning to a 10-year state grid strategy. It did not pass."),
    ("Bolstering utility accountability and performance", "https://www.canarymedia.com/articles/enn/after-referendum-maine-advocates-and-lawmakers-look-to-bolster-utility-accountability-and-performance",
     "Canary Media / Maine Morning Star, Jan 9, 2024", "A plain-language account of performance-based ratemaking, which ties what utilities earn to how well they serve customers."),
    ("Energy, Utilities and Technology Committee", "https://legislature.maine.gov/doc/5061",
     "Maine Legislature", "The committee that writes Maine's utility laws."),
])

agencies = res([
    ("Office of the Public Advocate", "https://www.maine.gov/meopa/puc-information",
     "State of Maine", "The state office that represents residential ratepayers before the PUC."),
    ("What's driving CMP bills, 2020–2026 (PDF)", "https://www.maine.gov/meopa/sites/maine.gov.meopa/files/inline-files/2026-10-7%20CMP%20bill%20cost%20drivers%20(2020-2026).pdf",
     "Office of the Public Advocate, Oct 7, 2026", "The ratepayer advocate's breakdown of what has pushed CMP bills up."),
    ("Maine Public Utilities Commission", "https://www.maine.gov/mpuc/",
     "State of Maine", "The three-member commission that decides whether lines like CMP's get built."),
    ("Maine Transmission Infrastructure Study", "https://www.maine.gov/energy/current-studies/transmission-infrastructure-study",
     "Department of Energy Resources, Sept 2026", "The state's transmission study for the Legislature, including findings on co-locating lines with transportation corridors and on undergrounding.",
     "Note: the study concludes the region will need new transmission."),
    ("Factors driving electricity prices in Maine (PDF)", "https://www.maine.gov/energy/sites/maine.gov.energy/files/2026-02/Factors%20Driving%20Electricity%20Prices%20in%20Maine%20Feb%202026%20Brattle%20for%20DOER.pdf",
     "Department of Energy Resources, Feb 2026", "An independent consultant's breakdown of why Maine's prices are what they are."),
    ("Regional Electricity Outlook", "https://www.iso-ne.com/about/regional-electricity-outlook/",
     "ISO New England", "The regional grid operator's view of demand and supply."),
    ("Maine law: approval for new transmission lines", "https://legislature.maine.gov/statutes/35-A/title35-Asec3132.html",
     "35-A M.R.S. &sect; 3132", "The statute behind every transmission line case at the PUC."),
    ("Maine law: non-wires alternatives", "https://legislature.maine.gov/legis/statutes/35-a/title35-Asec3132-C.html",
     "35-A M.R.S. &sect; 3132-C", "Requires a look at alternatives to building new wires."),
])

groups = res([
    ("Natural Resources Council of Maine", "https://www.nrcm.org/blog/holding-maine-utilities-accountable/",
     "Holding Maine utilities accountable", "Maine's largest environmental group on utility accountability.", "Opposed NECEC."),
    ("Sierra Club Maine", "https://www.sierraclub.org/maine/necec-cmp-transmission-line",
     "The NECEC fight", "History of the fight over CMP's last major line.", "Opposed NECEC."),
    ("Conservation Law Foundation", "https://www.maine.gov/energy/sites/maine.gov.energy/files/inline-files/20260910%20CLF_CTM_DER_.pdf",
     "Comments to the Department of Energy Resources, Sept 2026 (PDF)", "Argues that local energy resources can defer grid spending.", "Signed the 2019 NECEC settlement."),
    ("Acadia Center", "https://acadiacenter.org/resource/grid-modernization-and-utility-reform-policy-options/",
     "Grid modernization and utility reform options", "A regional think tank's menu of utility-reform tools.", "Signed the 2019 NECEC settlement."),
])

better = res([
    ("Big wires, small wires, and non-wires", "https://rmi.org/resources/big-wires-small-wires-and-non-wires-solutions-to-electrify-everything/",
     "RMI", "The case for using grid-enhancing technologies and better conductors alongside new lines."),
    ("When grid technology and local resources can stand in for new wires", "https://www.rff.org/publications/reports/expanding-the-possibilities-when-and-where-can-grid-enhancing-technologies-distributed-energy-resources-and-microgrids-support-the-grid-of-the-future/",
     "Resources for the Future", "A research report on when the alternatives work, and when they don't."),
    ("Software won't expand the grid", "https://thebreakthrough.org/issues/energy/software-wont-expand-the-grid",
     "Breakthrough Institute", "A skeptical view of grid-enhancing technologies, for balance."),
    ("Transmission along highways", "https://pv-magazine-usa.com/2026/11/04/federal-and-state-governments-pursue-transmission-along-highways/",
     "pv magazine, Nov 4, 2026", "How federal and state governments are putting new lines in highway corridors."),
    ("Transmission in existing rights-of-way: case studies (PDF)", "https://www.pnnl.gov/sites/default/files/media/file/Appendix%20F%20-%20Transmission%20in%20ROW%20Case%20Studies.pdf",
     "Pacific Northwest National Laboratory", "National lab case studies, including buried lines."),
    ("LD 1726 (2025) summary (PDF)", "https://lldc.mainelegislature.org/Open/Sums/132/sum132-LD-1726.pdf",
     "Maine Legislature", "A 2025 Maine law that adds advanced conductors and grid-enhancing technologies to utility grid plans."),
])

NEWS = [
    ("Dec 10, 2026", "A CMP transmission line project is getting pushback in Greater Portland. Here's what you need to know.", "Portland Press Herald",
     "https://www.pressherald.com/2026/12/10/a-cmp-transmission-line-project-is-getting-pushback-in-greater-portland-heres-what-you-need-to-know/"),
    ("Nov 24, 2026", "Communities impacted by CMP transmission upgrades proposal are speaking out", "WMTW",
     "https://www.wmtw.com/article/communities-impacted-by-cmp-transmission-upgrades-proposal-are-speaking-out/74524262"),
    ("Nov 20, 2026", "Regulator considering CMP whistleblower complaint in rate case", "The Maine Monitor",
     "https://themainemonitor.org/regulator-considering-cmp-whistleblower-complaint-rate-case/"),
    ("Nov 9, 2026", "Westbrook residents discuss Central Maine Power's Greater Portland Transmission Project", "WGME",
     "https://wgme.com/news/local/westbrook-residents-discuss-central-maine-powers-greater-portland-transmission-project-maine-utility"),
    ("Oct 19, 2026", "Portland officials urged to advocate for residents affected by CMP transmission project", "Portland Press Herald",
     "https://www.pressherald.com/2026/10/19/portland-officials-urged-to-stand-against-cmp-transmission-project/"),
    ("Oct 19, 2026", "Portland residents push back against CMP infrastructure plans", "WGME",
     "https://wgme.com/newsletter-daily/portland-residents-push-back-against-cmp-infrastructure-plans-maine-central-maine-power-substation"),
    ("Oct 16, 2026", "Falmouth passes resolution opposing CMP transmission project", "Portland Press Herald",
     "https://www.pressherald.com/2026/10/16/falmouth-passes-resolution-opposing-cmp-transmission-project/"),
    ("Oct 9, 2026", "Falmouth residents rally against proposed CMP transmission line upgrade", "Portland Press Herald",
     "https://www.pressherald.com/2026/10/09/falmouth-residents-rally-against-proposed-cmp-transmission-line-upgrade/"),
    ("Oct 6, 2026", "Maine regulators reject part of CMP's temporary rate increase", "WMTW",
     "https://www.wmtw.com/article/central-maine-power-rate-hike-request-denied-puc/74049374"),
    ("Nov 18, 2025", "Central Maine Power's 5-year rate hike proposal has been denied", "Bangor Daily News",
     "https://www.bangordailynews.com/2025/11/18/business/cmp-5-year-rate-hike-denied/"),
]
news = '<ul class="res-list">\n' + "\n".join(
    f'<li><a class="title" href="{u}">{h}</a><p class="meta">{o} &middot; {d}</p></li>' for d, h, o, u in NEWS) + "\n</ul>"

resources = f"""
<section class="page-hero"><div class="wrap">
  <h1>Resources</h1>
  <p>Where to learn more about utilities, transmission and grid planning in Maine.</p>
</div></section>

<section class="block" id="have-your-say">
  <div class="wrap narrow">
    <p class="res-intro">We link to these sources for information. Listing a group, agency, official or article doesn't mean they endorse ARI, and we don't speak for them.</p>
    <h2>Have your say at the PUC</h2>
    <p>Anyone can file a public comment in a PUC case. Comments become part of the public case file.</p>
    {have_your_say}
  </div>
</section>

<section class="block alt" id="key-cases">
  <div class="wrap narrow">
    <h2>Key cases</h2>
    <p>Cases and decisions that shape how lines get built in Maine.</p>
    {key_cases}
  </div>
</section>

<section class="block" id="reform-voices">
  <div class="wrap narrow">
    <h2>Reform voices</h2>
    <p>Legislators and writers working on how Maine plans and pays for its grid.</p>
    {reform}
  </div>
</section>

<section class="block alt" id="agencies">
  <div class="wrap narrow">
    <h2>Public agencies and official data</h2>
    {agencies}
  </div>
</section>

<section class="block" id="groups">
  <div class="wrap narrow">
    <h2>Groups working on utility accountability</h2>
    <p class="note">ARI is not affiliated with these groups and doesn't speak for them. Maine's environmental groups split over NECEC, CMP's last major line, so we note where each stood.</p>
    {groups}
  </div>
</section>

<section class="block alt" id="better-ways">
  <div class="wrap narrow">
    <h2>Better ways to build</h2>
    <p>Plain explainers on alternatives to new lines through neighborhoods, including one skeptical view.</p>
    {better}
  </div>
</section>

<section class="block" id="in-the-news">
  <div class="wrap narrow">
    <h2>In the news</h2>
    <p>Recent coverage, newest first.</p>
    {news}
  </div>
</section>
"""
page("resources.html", "Resources", resources,
     "Where to learn more about utilities, transmission and grid planning in Maine: how to comment at the PUC, key cases, reform voices, agencies, groups and news.",
     pills=[("have-your-say", "Have your say"), ("key-cases", "Key cases"), ("reform-voices", "Reform voices"),
            ("agencies", "Public agencies"), ("groups", "Groups"), ("better-ways", "Better ways to build"),
            ("in-the-news", "In the news")])

# ---------------------------------------------------------------- contact
def mail(subject):
    return f"mailto:{EMAIL}?subject={subject.replace(' ', '%20')}"


work = f"""
<section class="page-hero"><div class="wrap">
  <h1>Work with us</h1>
  <p>Whether you have an hour to give, an organization behind you or a project you're worried about, we'd like to hear from you.</p>
</div></section>

<section class="block alt" id="ways">
  <div class="wrap">
    <div class="grid grid-3">
      <div class="card way" id="volunteer">
        <h2>Volunteer</h2>
        <p>Help with research, writing, outreach or events, or speak up at a town council meeting. Every background is useful.</p>
        <p><a class="btn btn-primary" href="{mail('Volunteering')}">Offer to help</a></p>
      </div>
      <div class="card way" id="partner">
        <h2>Partner with us</h2>
        <p>For nonprofits, towns, universities, businesses and funders who want Maine to plan its infrastructure better. Share research, co-host an event or support the work.</p>
        <p><a class="btn btn-primary" href="{mail('Partnership')}">Start a conversation</a></p>
      </div>
      <div class="card way" id="project">
        <h2>Concerned about a project?</h2>
        <p>Tell us what's planned, where, and any dates you know. We'll share what we've learned about how the process works and where to look next.</p>
        <p class="small">We're volunteers, so we can't take on every project or give legal advice.</p>
        <p><a class="btn btn-primary" href="{mail('A project in my community')}">Tell us about it</a></p>
      </div>
    </div>
  </div>
</section>

<section class="block" id="something-else">
  <div class="wrap narrow">
    <h2>Something else?</h2>
    <p>For press inquiries, speaking requests or anything else, <a href="contact.html">contact us</a>.</p>
  </div>
</section>
"""
page("work-with-us.html", "Work with us", work,
     "Volunteer, partner with the Alliance for Responsible Infrastructure, or tell us about a project you're concerned about.")

contact = f"""
<section class="page-hero"><div class="wrap">
  <h1>Contact us</h1>
  <p>Email <a class="hero-mail" href="mailto:{EMAIL}">{EMAIL}</a> and we'll get you to the right person.</p>
</div></section>

<section class="block alt">
  <div class="wrap">
    <div class="grid grid-2x2">
      <div class="card way" id="press">
        <h2>Press</h2>
        <p>Interviews, background, maps and sources. Tell us your outlet and your deadline.</p>
        <p><a class="btn btn-primary" href="{mail('Press inquiry')}">Send a press inquiry</a></p>
      </div>
      <div class="card way" id="email">
        <h2>Everything else</h2>
        <p>Questions, speaking requests, corrections or feedback.</p>
        <p><a class="btn btn-primary" href="{mail('Question for ARI')}">Send us a note</a></p>
      </div>
    </div>
  </div>
</section>

<section class="block" id="volunteer">
  <div class="wrap narrow">
    <h2>Want to get involved?</h2>
    <p>Volunteer, partner with us, or tell us about a project you're concerned about.</p>
    <p><a class="btn btn-primary" href="work-with-us.html">Work with us &rarr;</a></p>
  </div>
</section>

<section class="block alt" id="follow">
  <div class="wrap narrow">
    <h2>Stay in the loop</h2>
    {signup()}
  </div>
</section>
"""
page("contact.html", "Contact", contact, "Contact the Alliance for Responsible Infrastructure: press inquiries and general questions.")

# ---------------------------------------------------------------- donate
donate = f"""
<section class="page-hero"><div class="wrap">
  <h1>Donate</h1>
  <p>Help make sure Maine gets the right solutions and its communities are protected.</p>
</div></section>

<section class="block" id="give">
  <div class="wrap narrow">
    <h2>Support the work</h2>
    <p>ARI is run entirely by volunteers. Donations go toward the independent experts and legal counsel who support active cases, and toward our mission.</p>
    <p><a class="btn btn-primary" href="{GOFUNDME}">Donate on GoFundMe &#8599;</a></p>
  </div>
</section>

<section class="block alt" id="other-ways">
  <div class="wrap narrow">
    <h2>Other ways to help</h2>
    <ul>
      <li>Share the GoFundMe with a personal note. A short message from someone they know works best.</li>
      <li>Host a kitchen-table talk with a few neighbors; ARI can join to answer questions.</li>
      <li><a href="work-with-us.html#volunteer">Volunteer</a> your time.</li>
      <li>Questions about giving: <a href="mailto:{EMAIL}?subject=Donations">{EMAIL}</a>.</li>
    </ul>
  </div>
</section>
"""
page("donate.html", "Donate", donate, "Support the Alliance for Responsible Infrastructure.",
     pills=[("give", "Give"), ("other-ways", "Other ways to help")])

page("principles.html", "What we stand for", f"""
<section class="page-hero"><div class="wrap">
  <h1>What we stand for</h1>
  <p>Five principles guide our work on Maine's infrastructure.</p>
</div></section>
<section class="block alt" id="principles"><div class="wrap">
  <div class="pwheel">
    <div class="pwheel-art">{wheel("wp")}</div>
    <div class="pwheel-list">
{principles_list}
    </div>
  </div>
</div></section>
<section class="block"><div class="wrap narrow">
  <h2>How we put them to work</h2>
  <p>These principles shape our advocacy, education and thought leadership, and what we're asking for in the current campaign.</p>
  <p><a class="btn btn-primary" href="what-we-do.html">See our work &rarr;</a></p>
</div></section>""", "The five principles that guide the Alliance for Responsible Infrastructure.")

PHOTOS = [
    ("Portland, Maine, aerial photograph", "acediscovery", "CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/", "Portland, Maine, aerial photograph.jpg"),
    ("Portland East End Aerial", "formulanone", "CC BY-SA 2.0", "https://creativecommons.org/licenses/by-sa/2.0/", "Portland East End Aerial (49244836638).jpg"),
    ("Martin Point, Mackworth Point and Mackworth Island", "Seasider53", "CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/", "Martin Point, Mackworth Point and Mackworth Island.jpg"),
    ("House of Representatives Chamber, Maine State House", "w_lemay", "CC BY-SA 2.0", "https://creativecommons.org/licenses/by-sa/2.0/", "House of Representatives Chamber, Maine State House, State Street and Capitol Street, Augusta, ME - 54366225842.jpg"),
]
from urllib.parse import quote
CC0 = '<li><a href="https://www.rawpixel.com/image/6031411/photo-image-desktop-wallpaper-public-domain-hand">Teamwork, hands close up</a> from rawpixel, <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a></li>'
MAP = '<li>Current campaign: illustrative map of CMP\'s proposed Phase 1 route, from <a href="https://www.stopthecmpline.com/the-case#map">stopthecmpline.com</a>. Imagery &copy; Esri, Maxar, Earthstar Geographics</li>'
credits = MAP + "\n" + CC0 + "\n" + "\n".join(f'<li><a href="https://commons.wikimedia.org/wiki/File:{quote(f.replace(" ", "_"))}">{t}</a> by {a}, <a href="{u}">{l}</a></li>' for t, a, l, u, f in PHOTOS)
page("photo-credits.html", "Photo credits", f"""
<section class="page-hero"><div class="wrap"><h1>Photo credits</h1></div></section>
<section class="block"><div class="wrap narrow">
  <p>Photos are from Wikimedia Commons and rawpixel, resized and cropped. The photographers don't endorse ARI.</p>
  <ul>{credits}</ul>
</div></section>""", "Credits and licenses for photos on ariforme.org.")

(OUT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{u}</loc></url>\n" for u in SLUGS if "photo-credits" not in u) + "</urlset>\n")
(OUT / "robots.txt").write_text("User-agent: *\n" + ("Disallow: /\n" if PREVIEW else f"Allow: /\nSitemap: {SITE}/sitemap.xml\n"))
(OUT / ".nojekyll").write_text("")
(OUT / "CNAME").write_text("ariforme.org\n")  # custom domain for GitHub Pages
print("built:", sorted(p.name for p in OUT.glob("*.html")))
