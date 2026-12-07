#!/usr/bin/env python3
"""Fetch the primary members' publications since FIRST_YEAR from their Google Scholar profiles into scholar.json.

Run: python3 fetch_scholar.py && python3 build.py
Reads one public profile page per member, slowly, and stops without changing scholar.json if Scholar refuses.
Titles, authors and dates of arXiv papers come from arXiv. An optional argument names a directory of saved
profile pages (<id>.html) to read instead of Scholar.
"""
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from html import unescape
from pathlib import Path

from fetch_publications import FIRST_YEAR

ROOT = Path(__file__).resolve().parent
SAVED = Path(sys.argv[1]) if len(sys.argv) > 1 else None
PROFILES = {
    "Dr Jeroen Berrevoets": "Bq1dFNQAAAAJ",
    "Dr Oana Cocarascu": "TrgGMO0AAAAJ",
    "Dr Luis C. Garcia-Peraza Herrera": "R-sjuV4AAAAJ",
    "Dr Lin Gui": "1b3Eyx4AAAAJ",
    "Dr Daniel Hauke": "EabiodcAAAAJ",
    "Professor Yulan He": "SP9r32UAAAAJ",
    "Dr Eric Orenstein": "JlqDXrUAAAAJ",
    "Dr Sophia Tsoka": "LUU0EFgAAAAJ",
    "Dr Hanqi Yan": "YmWi1lgAAAAJ",
    "Dr Helen Yannakoudakis": "B3WGvRsAAAAJ",
}
PAUSE = 9  # seconds between profile pages


def curl(url):
    out = subprocess.run(["curl", "-sfL", "-m", "60", "-A", "rss-reader/1.0", url], capture_output=True)
    if out.returncode:
        sys.exit(f"Could not fetch {url}; scholar.json not changed. Try again later.")
    return out.stdout.decode("utf-8", "replace")


def clean(html):
    s = unescape(re.sub(r"<[^>]+>", "", html))
    return re.sub(r"\s+", " ", re.sub(r"[‪-‮⁦-⁩]", "", s)).strip()


def scholar_author(name):
    """"DJ Hauke" -> "Hauke, D. J." """
    first, _, rest = name.strip().partition(" ")
    if rest and first.isupper():
        return f"{rest}, " + " ".join(f"{c}." for c in first)
    return name.strip()


def full_author(name):
    """"Yulan He" -> "He, Y."; lower-case particles belong to the surname."""
    words = name.split()
    i = len(words) - 1
    while i > 1 and words[i - 1].islower():
        i -= 1
    return f"{' '.join(words[i:])}, " + " ".join(f"{w[0].upper()}." for w in words[:i]) if i else name


def main():
    found = {}
    for member, pid in PROFILES.items():
        if SAVED:
            page = (SAVED / f"{pid}.html").read_text(encoding="utf-8")
        else:
            page = curl(f"https://scholar.google.com/citations?user={pid}&hl=en&oe=utf8&sortby=pubdate&pagesize=100")
            time.sleep(PAUSE)
        if "gsc_prf_in" not in page:
            sys.exit(f"Scholar did not return the profile of {member}; scholar.json not changed.")
        for row in re.findall(r'<tr class="gsc_a_tr">(.*?)</tr>', page, re.S):
            year = re.search(r"gsc_a_h[^>]*>(\d{4})", row)
            if not year or int(year[1]) < FIRST_YEAR:
                continue
            title = clean(re.search(r'class="gsc_a_at"[^>]*>(.*?)</a>', row, re.S)[1])
            authors, venue = re.findall(r'<div class="gs_gray">(.*?)</div>', row, re.S)[:2]
            venue = clean(re.sub(r'<span class="gs_oph">.*?</span>', "", venue))
            arxiv = re.search(r"arxiv.*?(\d{4}\.\d{5})", venue, re.I)
            names = [a for a in clean(authors).split(", ") if a]
            key = arxiv[1] if arxiv else re.sub(r"\W", "", title.lower())
            p = found.setdefault(key, {
                "title": title, "year": year[1], "date": "", "venue": venue, "arxiv": arxiv[1] if arxiv else "",
                "url": "https://scholar.google.com/citations?view_op=view_citation&hl=en&citation_for_view="
                       + re.search(r'citation_for_view=([^"&]+)', row)[1],
                "authors": [scholar_author(a) for a in names if a != "..."], "truncated": "..." in names, "members": []})
            if member not in p["members"]:
                p["members"].append(member)
    ids = [p["arxiv"] for p in found.values() if p["arxiv"]]
    atom = "{http://www.w3.org/2005/Atom}"
    for i in range(0, len(ids), 40):
        feed = curl("https://export.arxiv.org/api/query?max_results=50&id_list=" + ",".join(ids[i:i + 40]))
        for entry in ET.fromstring(feed).findall(atom + "entry"):
            p = found.get(re.search(r"abs/(\d{4}\.\d{5})", entry.findtext(atom + "id"))[1])
            if p:
                p.update(title=clean(entry.findtext(atom + "title")), date=entry.findtext(atom + "published")[:10],
                         url=f"https://arxiv.org/abs/{p['arxiv']}", truncated=False,
                         authors=[full_author(a.findtext(atom + "name")) for a in entry.findall(atom + "author")])
        time.sleep(4)
    (ROOT / "scholar.json").write_text(json.dumps(list(found.values()), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(found), "publications on Scholar since", FIRST_YEAR)


if __name__ == "__main__":
    main()
