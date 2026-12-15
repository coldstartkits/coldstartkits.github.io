"""Every page the front door lists must be able to be found properly.

A page needs a title, a description, a canonical URL that matches where it
lives, and an og:image that resolves, or a search engine and a chat client
both have to improvise. This is check_links.py one layer up: the same list,
the same idea, different question.
"""
import json
import re
import sys
import urllib.error
import urllib.request

ROOT = "https://coldstartkits.github.io/"
TIMEOUT = 20
UA = {"User-Agent": "cold-start-metadata-check"}


def get(url, method="GET"):
    req = urllib.request.Request(url, headers=UA, method=method)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.status, r.read().decode("utf-8", "replace") if method == "GET" else ""


def listed():
    with open("sites.json", encoding="utf-8") as f:
        data = json.load(f)
    urls = []
    for group in data["groups"]:
        for item in group["items"]:
            urls.append((item["name"], item["url"]))
    return urls


def meta(html, pattern):
    m = re.search(pattern, html, re.I | re.S)
    return m.group(1).strip() if m else None


def check(name, url):
    problems = []
    try:
        status, html = get(url)
    except urllib.error.HTTPError as e:
        return ["%s: %s answered %s" % (name, url, e.code)]
    except Exception as e:  # noqa: BLE001 - any failure is the finding
        return ["%s: %s did not answer (%s)" % (name, url, e)]

    title = meta(html, r"<title[^>]*>(.*?)</title>")
    if not title:
        problems.append("%s: no <title>" % name)

    desc = meta(html, r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']*)')
    if not desc:
        problems.append("%s: no meta description" % name)

    canonical = meta(html, r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']*)')
    if not canonical:
        problems.append("%s: no canonical" % name)
    elif canonical.rstrip("/") != url.rstrip("/"):
        problems.append("%s: canonical is %s but the page is %s" % (name, canonical, url))

    image = meta(html, r'<meta\s+property=["\']og:image["\']\s+content=["\']([^"\']*)')
    if not image:
        problems.append("%s: no og:image" % name)
    else:
        try:
            status, _ = get(image, method="HEAD")
            if status != 200:
                problems.append("%s: og:image answered %s (%s)" % (name, status, image))
        except Exception as e:  # noqa: BLE001
            problems.append("%s: og:image did not resolve (%s)" % (name, image))
    return problems


def main():
    pages = [("Cold Start", ROOT)] + listed()
    failures = []
    for name, url in pages:
        found = check(name, url)
        print(("FAIL  " if found else "ok    ") + name + "  " + url)
        for line in found:
            print("      " + line)
        failures.extend(found)
    if failures:
        print("\n%d problem(s) across %d pages" % (len(failures), len(pages)), file=sys.stderr)
        return 1
    print("\nall %d pages carry a title, a description, a canonical and a resolving og:image" % len(pages))
    return 0


if __name__ == "__main__":
    sys.exit(main())
