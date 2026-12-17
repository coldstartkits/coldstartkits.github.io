#!/usr/bin/env python3
"""Build index.html from sites.json.

One file of data, one renderer. Adding something means one entry in
sites.json; nothing in the markup has to be touched, and nothing has to be
remembered. Standard library only.
"""

import html
import json
import os
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))

# The one sentence that describes the page. It is printed on the preview card
# and used for og:description and twitter:description, and the two have to be
# the same string: the card is what people see first, and a card that says one
# thing above a link that says another is worse than no card.
DESCRIPTION = ("Free tools and games for people who make things. "
               "No accounts, no signup, nothing to install.")

SITE_URL = "https://coldstartkits.github.io/"
CARD_URL = SITE_URL + "front-door.png"
DATA = os.path.join(HERE, "sites.json")
OUT = os.path.join(HERE, "index.html")


class BadEntry(Exception):
    """The data file says something the page cannot honestly show."""


def load(path=DATA):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if not data.get("groups"):
        raise BadEntry("sites.json has no groups")
    seen = set()
    for group in data["groups"]:
        if not group.get("name"):
            raise BadEntry("a group has no name")
        if not group.get("items"):
            raise BadEntry("group %r has no items" % group["name"])
        for item in group["items"]:
            for field in ("name", "what", "url", "added"):
                if not item.get(field):
                    raise BadEntry("%r is missing %s" % (item.get("name"), field))
            if not item["url"].startswith("https://"):
                raise BadEntry("%r is not an https URL" % item["name"])
            if item["url"] in seen:
                raise BadEntry("%r is listed twice" % item["url"])
            seen.add(item["url"])
            try:
                date.fromisoformat(item["added"])
            except ValueError:
                raise BadEntry("%r has an added date that is not a date: %r"
                               % (item["name"], item["added"]))
    return data


def pretty_day(value):
    day = date.fromisoformat(value)
    return "%d %s %d" % (day.day, day.strftime("%B"), day.year)


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cold Start</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{site}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cold Start">
<meta property="og:title" content="Cold Start">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{site}">
<meta property="og:image" content="{card}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="The Cold Start page: free tools and games, no accounts.">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Cold Start">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{card}">
<script data-goatcounter="https://coldstartkits.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
<style>
  :root {
    color-scheme: light dark;
    --ink: #14161a;
    --quiet: #5d6470;
    --line: #e2e5ea;
    --paper: #ffffff;
    --wash: #f6f7f9;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --ink: #eceef2;
      --quiet: #9aa2ae;
      --line: #2a2e35;
      --paper: #14161a;
      --wash: #1b1e24;
    }
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    background: var(--paper);
    color: var(--ink);
    font: 17px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    -webkit-text-size-adjust: 100%;
  }
  main { max-width: 34rem; margin: 0 auto; padding: 2.5rem 1.25rem 4rem; }
  header p { color: var(--quiet); margin: .5rem 0 0; }
  h1 { font-size: 1.75rem; line-height: 1.15; margin: 0; letter-spacing: -.02em; }
  h2 { font-size: .8rem; text-transform: uppercase; letter-spacing: .08em;
       color: var(--quiet); margin: 2.5rem 0 .25rem; }
  .blurb { color: var(--quiet); margin: 0 0 1rem; font-size: .95rem; }
  ul { list-style: none; margin: 0; padding: 0; }
  li { border-top: 1px solid var(--line); }
  li:last-child { border-bottom: 1px solid var(--line); }
  a.item { display: block; padding: 1rem .25rem; color: inherit; text-decoration: none; }
  a.item:active { background: var(--wash); }
  @media (hover: hover) { a.item:hover { background: var(--wash); } }
  .name { font-weight: 600; }
  .what { display: block; color: var(--quiet); font-size: .95rem; margin-top: .15rem; }
  .since { display: block; color: var(--quiet); font-size: .8rem; margin-top: .35rem; }
  footer { color: var(--quiet); font-size: .85rem; margin-top: 3rem;
           border-top: 1px solid var(--line); padding-top: 1rem; }
  footer a { color: inherit; }
</style>
</head>
<body>
<main>
  <header>
    <h1>Cold Start</h1>
    <p>Small things you can use right now. No accounts, nothing to install.</p>
  </header>
{groups}
  <footer>
    <p>Everything here is free and made with AI. Built from <a href="https://github.com/coldstartkits/coldstartkits.github.io/blob/main/sites.json">one list</a>.</p>
  </footer>
</main>
</body>
</html>
"""

GROUP = """  <h2>{name}</h2>
{blurb}  <ul>
{items}  </ul>"""

BLURB = """  <p class="blurb">{text}</p>
"""

ITEM = """    <li><a class="item" href="{url}">
      <span class="name">{name}</span>
      <span class="what">{what}</span>
      <span class="since">Live since {added}</span>
    </a></li>
"""


def render(data):
    groups = []
    for group in data["groups"]:
        items = "".join(
            ITEM.format(url=html.escape(item["url"]),
                        name=html.escape(item["name"]),
                        what=html.escape(item["what"]),
                        added=pretty_day(item["added"]))
            for item in group["items"])
        blurb = BLURB.format(text=html.escape(group["blurb"])) if group.get("blurb") else ""
        groups.append(GROUP.format(name=html.escape(group["name"]), blurb=blurb, items=items))
    # The stylesheet is full of braces, so the page is assembled by
    # substitution rather than by str.format.
    return (PAGE.replace("{groups}", "\n".join(groups))
                .replace("{description}", html.escape(DESCRIPTION))
                .replace("{site}", SITE_URL)
                .replace("{card}", CARD_URL))


def main(argv):
    try:
        data = load()
    except BadEntry as err:
        print("build: %s" % err, file=sys.stderr)
        return 2
    page = render(data)
    with open(OUT, "w", encoding="utf-8") as handle:
        handle.write(page)
    print("wrote %s, %d things listed" % (os.path.basename(OUT),
                                          sum(len(g["items"]) for g in data["groups"])))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
