#!/usr/bin/env python3
"""Generate the LDI website. Edit people.json (or the text below), then run: python3 build.py"""
import hashlib
import json
import unicodedata
from itertools import groupby
from html import escape as e
from pathlib import Path

import publications

ROOT = Path(__file__).resolve().parent
PEOPLE = json.loads((ROOT / "people.json").read_text(encoding="utf-8"))


def by_surname(p):
    """Sort key: surname (the last word unless "surname" is set in people.json), then full name; accents ignored."""
    def fold(s):
        return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).casefold()
    return fold(p.get("surname") or p["name"].split()[-1]), fold(p["name"])


for members in PEOPLE.values():
    members.sort(key=by_surname)

GROUP = "Language and Data Intelligence"
CSS_VERSION = hashlib.sha256((ROOT / "style.css").read_bytes()).hexdigest()[:8]  # so browsers never use an old copy

ICONS = {
    "home": "M12 3 2 11.5h3V21h5.5v-6h3v6H19v-9.5h3z",
    "people": "M8.5 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm8 0a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM1 20c0-4 3.4-6.5 7.5-6.5S16 16 16 20zm17 0h5c0-3.6-2.8-6-6.5-6l-1 .1C17.200 15.500 18 17.500 18 20z",
    "publications": "M3 4c3.500-1 6.500-.5 8.200 1v15C9.500 18.500 6.500 18 3 19zm18 0c-3.500-1-6.500-.5-8.200 1v15c1.700-1.500 4.700-2 8.200-1z",
    "contact": "M2 5h20v1.500l-10 6.500L2 6.500zm0 4 10 6.500L22 9v10H2z",
}
NAV = [("index.html", "home", "Home"), ("people.html", "people", "People"), ("publications.html", "publications", "Publications"), ("contact.html", "contact", "Contact")]
# (keyword, icon path: 24x24 outline)
KEYWORDS = [
    ("Machine Learning", "M4 20 20 4M6 7h.01M10 5h.01M6 12h.01M13 18h.01M18 12h.01M18 18h.01"),
    ("Foundation Models", "m12 3 9 5-9 5-9-5zM3 12l9 5 9-5M3 16l9 5 9-5"),
    ("Generative AI", "M11 4c.6 5 2 6.500 7 7-5 .6-6.400 2-7 7-.6-5-2-6.400-7-7 5-.5 6.400-2 7-7zM19 16v5M16.500 18.500h5"),
    ("Large Language Models", "M3 4h18v13h-9l-5 4v-4H3zM7 8.500h10M7 12.500h6"),
    ("Natural Language Processing", "M3 18 8 5l5 13M5 13.500h6M16 8h5M16 13h5M16 18h5"),
    ("Language Technologies", "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3 12h18M12 3c-5 5-5 13 0 18M12 3c5 5 5 13 0 18"),
    ("Multimodal AI", "M9 3a6 6 0 1 0 0 12A6 6 0 0 0 9 3zM10 10h11v11H10z"),
    ("Data Science", "M4 6c0-4 16-4 16 0s-16 4-16 0v12c0 4 16 4 16 0V6M4 12c0 4 16 4 16 0"),
    ("Data Analytics", "M3 21h18M6 21v-7M11 21V9M16 21v-5M20 21V4"),
    ("Speech and Dialogue Systems", "M12 3a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM5 11a7 7 0 0 0 14 0M12 18v3M8 21h8"),
    ("Statistical Learning", "M3 3v18h18M6 17c5 0 6-10 14-11M8 11h.01M12 15h.01M14 6h.01M18 11h.01"),
    ("Mathematical Statistics", "M18 7V4H6l7 8-7 8h12v-3"),
]


def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{ICONS[name]}"/></svg>'


def page(filename, title, body):
    nav = "\n".join(
        f'<li><a href="{href}"{" aria-current=" + chr(34) + "page" + chr(34) if href == filename else ""}>'
        f'<span class="icon">{icon(i)}</span><span>{label}</span></a></li>' for href, i, label in NAV)
    full = f"{GROUP} @ King's College London" if title == "Home" else f"{title} | {GROUP} @ King's College London"
    (ROOT / filename).write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full}</title>
<meta name="description" content="The Language and Data Intelligence group in the Department of Informatics at King's College London.">
<link rel="icon" href="img/logo.svg" type="image/svg+xml">
<link rel="preload" href="fonts/lato-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/lato-300.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/lato-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css?v={CSS_VERSION}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="sidebar">
<a class="logo" href="index.html"><img src="img/logo.svg" width="64" height="64" alt=""><span><b>{GROUP}</b><small>Department of Informatics</small></span></a>
<nav aria-label="Main"><ul>
{nav}
</ul></nav>
<div class="kcl"><a href="https://www.kcl.ac.uk/"><img src="img/kcl-logo.svg" width="64" height="49" alt="King's College London"></a>
<p><a href="https://www.kcl.ac.uk/informatics">Department of Informatics</a><br><a href="https://www.kcl.ac.uk/nmes">Faculty of Natural,<br>Mathematical &amp;<br>Engineering Sciences</a></p></div>
</header>
<main id="main">
{body}
</main>
</body>
</html>
""", encoding="utf-8")


def name_html(p):
    return f'<a href="{e(p["url"])}">{e(p["name"])}</a>' if p.get("url") else e(p["name"])


def portrait(p):
    slug = p.get("photo", "")
    if slug and (ROOT / f"img/people/{slug}.jpg").exists():
        return f'<img class="portrait" src="img/people/{slug}.jpg" width="84" height="84" alt="" loading="lazy">'
    parts = [w for w in p["name"].split() if w not in ("Dr", "Professor")]
    return f'<span class="portrait initials" aria-hidden="true">{e(parts[0][0] + parts[-1][0])}</span>'


def cards(group, brief=False):
    out = []
    for p in group:
        extra = f'<p>{e(p["interests"])}</p>' if p.get("interests") and not brief else ""
        role = f'<p class="role">{e(p["title"])}</p>' if p.get("title") else ""
        out.append(f'<li class="card">{portrait(p)}<div><h3>{name_html(p)}</h3>{role}{extra}</div></li>')
    return '<ul class="cards">' + "\n".join(out) + "</ul>"


def section(title, content, shade=""):
    return f'<section class="{shade}"><div class="wrap"><h2>{title}</h2>{content}</div></section>'


page("index.html", "Home", f"""<div class="pagehead"><div class="wrap intro">
<div class="hero"><img src="img/hero.svg" width="600" height="600" alt="Abstract motifs for language, attention, sound, data, generative AI, multimodality, causality, statistics and information retrieval"></div>
<div><p class="eyebrow">King's College London &middot; Department of Informatics</p><h1>{GROUP}</h1>
<p>The Language and Data Intelligence group develops large language models, foundation models, and data-driven methods for extracting knowledge and insight from data, i.e., language, audio, structured data, and multimodal data.</p>
<p>Its research spans data science, machine learning, natural language processing, foundation models, generative AI, speech and dialogue, recommender systems, information retrieval, causality, and responsible analytics.</p>
<p>The group is currently led by Professor Yulan He and Dr. Lin Gui.</p>
<p>We are based in the <a href="https://www.kcl.ac.uk/informatics">Department of Informatics</a> at King's College London. On this website you can find <a href="people.html">a list of our group members</a> and <a href="contact.html">how to contact us</a>.</p>
</div></div></div>
""" + section("Research Keywords", '<ul class="keywords">' + "".join(f'<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>{e(k)}</li>' for k, d in KEYWORDS) + "</ul>")
    + section("Primary Members", cards(PEOPLE["primary"], brief=True) + '<p class="more"><a href="people.html">Meet the whole group &rarr;</a></p>', "shade"))

page("people.html", "People", """<div class="pagehead"><div class="wrap"><p class="eyebrow">King's College London &middot; Department of Informatics</p><h1>People</h1>
<p>Our group brings together primary and affiliate academic staff, research staff, PhD students, visiting researchers and collaborators. For more information and contact details, follow the links to individual profiles or search <a href="https://www.kcl.ac.uk/informatics/about/people">the King's directory</a>.</p>
</div></div>
""" + section("Primary Members", cards(PEOPLE["primary"]))
    + section("Affiliate Members", cards(PEOPLE["affiliate"]), "shade")
    + section("Postdocs and Research Staff", cards(PEOPLE["researchers"]))
    + section("PhD Students", cards(PEOPLE["phd"]), "shade")
    + section("Visiting Researchers", cards(PEOPLE["visiting"]))
    + section("Collaborators", cards(PEOPLE["collaborators"]), "shade"))


def letters(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s).casefold() if c.isalpha())


def authors_html(pub, limit=12):
    """Authors as "Y. He", primary members in bold; long lists keep the first few authors and the members."""
    keys = set()
    for m in PEOPLE["primary"]:
        if m["name"] in pub["members"]:
            words = [w for w in m["name"].split() if w not in ("Dr", "Professor")]
            keys.add((letters(m.get("surname") or words[-1]), words[0][0]))
    out, skipped, seen = [], False, set()
    for n, author in enumerate(pub["authors"]):
        surname, _, initials = author.partition(", ")
        seen.add((letters(surname), initials[:1]))
        ours = (letters(surname), initials[:1]) in keys
        if len(pub["authors"]) > limit and n >= 6 and not ours:
            skipped = True
            continue
        name = e(f"{initials} {surname}".strip()).replace(" ", "&nbsp;")
        out.append(("… " if skipped else "") + (f"<b>{name}</b>" if ours else name))
        skipped = False
    if pub["truncated"]:  # Scholar's list stops early: make sure our members are named
        for m in PEOPLE["primary"]:
            words = [w for w in m["name"].split() if w not in ("Dr", "Professor")]
            name = f"{words[0][0]}.&nbsp;{e(m.get('surname') or words[-1])}".replace(" ", "&nbsp;")
            if m["name"] in pub["members"] and (letters(m.get("surname") or words[-1]), words[0][0]) not in seen:
                out.append(f"… <b>{name}</b>")
    return ", ".join(out) + (" et&nbsp;al." if skipped or pub["truncated"] else "")


def pub_html(p):
    return (f'<li><h3><a href="{e(p["url"])}">{e(p["title"])}</a></h3><p>{authors_html(p)}</p>'
            f'<p class="meta">{e(p["venue"])}</p></li>')


PUBS, no_venue = publications.load()
for title in no_venue:
    print("Not listed, no venue known:", title)
years = groupby(PUBS, key=lambda p: p["year"])
page("publications.html", "Publications", """<div class="pagehead"><div class="wrap"><p class="eyebrow">King's College London &middot; Department of Informatics</p><h1>Publications</h1>
<p>Publications by our primary members from 2025 and 2026, collected from <a href="https://kclpure.kcl.ac.uk/portal/">King's research portal</a> and Google Scholar. Names of primary members are in bold.</p>
</div></div>
""" + "".join(section(y, '<ul class="pubs">' + "\n".join(map(pub_html, group)) + "</ul>", "shade" if i % 2 else "") for i, (y, group) in enumerate(years)))

page("contact.html", "Contact", """<div class="pagehead"><div class="wrap"><p class="eyebrow">King's College London &middot; Department of Informatics</p><h1>Contact</h1>
<p>To get in touch about research, collaboration or PhD opportunities, please contact the relevant academic directly: their email addresses are on the profiles linked from our <a href="people.html">People</a> page.</p>
</div></div>
""" + section("Find Us", """<address>Language and Data Intelligence<br>Department of Informatics<br>King's College London<br>Bush House, 30 Aldwych<br>London WC2B 4BG<br>United Kingdom</address>
<iframe class="map" src="https://www.google.com/maps?q=Bush+House,+30+Aldwych,+London+WC2B+4BG&amp;z=16&amp;hl=en&amp;output=embed" title="Map showing Bush House, 30 Aldwych, London" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
<p class="more"><a href="https://www.google.com/maps/search/?api=1&amp;query=Bush+House%2C+30+Aldwych%2C+London+WC2B+4BG">Open in Google Maps &rarr;</a></p>"""))
print("Built", ", ".join(n for n, _, _ in NAV))
