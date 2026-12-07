#!/usr/bin/env python3
"""Fetch the primary members' publications since FIRST_YEAR from King's Pure (RSS) into publications.json.

Run: python3 fetch_publications.py && python3 build.py
Titles listed in EXCLUDE are left out. If any member's feed fails, publications.json is left unchanged.
"""
import difflib
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from datetime import date
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FEED = "https://kclpure.kcl.ac.uk/portal/en/persons/{}/publications/?format=rss"
BY_YEAR = "&ordering=publicationYearThenTitle&descending=true"
FIRST_YEAR = 2025
PAUSE = 4  # seconds between requests: the King's sites block bursts
EXCLUDE = set()

CUTOFF = f"{FIRST_YEAR}-01-01"


def fetch(url):
    out = subprocess.run(["curl", "-sfL", "-m", "60", "-A", "rss-reader/1.0", url], capture_output=True)
    if out.returncode:
        sys.exit(f"Could not fetch {url}; publications.json not changed. Try again later.")
    time.sleep(PAUSE)
    return ET.fromstring(out.stdout).findall("channel/item")


def text(html):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", html))).strip()


def find(pattern, html):
    m = re.search(pattern, html, re.S)
    return text(m[1]) if m else ""


def parse(item):
    desc = item.findtext("description")
    head, _, rest = desc.partition('<span class="date">')
    raw = head.partition("</h3>")[2]
    raw = re.sub(r'<a onclick=.*?</a>', "", raw, flags=re.S)  # the "& 7 others" toggle
    parts = [p.strip() for p in re.split(r", | & |,(?=\s*$)", text(raw)) if p.strip(" ,")]
    if len(parts) % 2:  # not plain "Surname, Initials" pairs: keep as it is
        authors = [text(raw).strip(" ,")]
    else:
        authors = [f"{s}, {i}" for s, i in zip(parts[::2], parts[1::2])]
    body, _, kind = rest.partition('<p class="type">')
    venue = find(r'<span class="journal">(.*?</span>)</span>', body) or find(r"<em>(.*?)</em>", body)
    if not venue and "Preprint" in text(kind):
        venue = "Preprint"
    return {
        "title": re.sub(r"\s+", " ", item.findtext("title")).strip(),
        "url": item.findtext("link"),
        "date": item.findtext("{http://purl.org/dc/elements/1.1/}date")[:10],
        "when": find(r"^(.*?)</span>", rest),
        "authors": authors,
        "venue": re.sub(r"^In: ", "", venue).rstrip(". "),
        "in_press": "Accepted/In press" in body,
        "members": [],
    }


def same(a, b):
    """Records of one paper entered twice: equal titles, or near-equal up to a subtitle, with the same first author."""
    x, y = (re.sub(r"[^a-z0-9]", "", p["title"].lower()) for p in (a, b))
    if x == y:
        return True
    n = min(len(x), len(y))
    return n > 40 and a["authors"][0] == b["authors"][0] and difflib.SequenceMatcher(None, x[:n], y[:n], False).ratio() > 0.93


def main():
    pubs = {}
    for member in json.loads((ROOT / "people.json").read_text(encoding="utf-8"))["primary"]:
        feed = FEED.format(member["url"].rstrip("/").split("/")[-1])
        items = fetch(feed)
        if len(items) >= 50:  # a feed stops at 50, most recently added first: also take the 50 latest by year
            items += fetch(feed + BY_YEAR)
        recent = 0
        for item in {i.findtext("link"): i for i in items}.values():
            p = parse(item)
            if p["date"] >= CUTOFF and p["title"] not in EXCLUDE:
                recent += 1
                pubs.setdefault(p["url"], p)["members"].append(member["name"])
        print(f"{member['name']}: {recent}")

    # Best record first: published, then with a venue, then with a full date
    ranked = sorted(pubs.values(), key=lambda p: (p["in_press"], not p["venue"], p["date"].endswith("-01-01"), p["url"]))
    kept = []
    for p in ranked:
        twin = next((k for k in kept if same(k, p)), None)
        if twin:
            twin["members"] = sorted(set(twin["members"]) | set(p["members"]))
            print("duplicate left out:", p["title"])
        else:
            kept.append(p)
    kept.sort(key=lambda p: p["title"])
    kept.sort(key=lambda p: p["date"], reverse=True)
    (ROOT / "publications.json").write_text(
        json.dumps({"updated": date.today().isoformat(), "publications": kept}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(kept), "publications since", CUTOFF)


if __name__ == "__main__":
    main()
