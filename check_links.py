#!/usr/bin/env python3
"""Every URL in sites.json has to answer. Run in CI on every push.

The page is the only place that lists everything, so a link that dies there is
a dead end for a stranger who arrived from a game. This turns that into a
failing build instead of something nobody notices.
"""

import json
import os
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TIMEOUT = 20
AGENT = "coldstartkits-landing-check"


def urls(path=os.path.join(HERE, "sites.json")):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    return [(item["name"], item["url"])
            for group in data["groups"] for item in group["items"]]


def status(url):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            return response.status
    except urllib.error.HTTPError as err:
        return err.code
    except Exception as err:  # noqa: BLE001 - any failure is a failure to answer
        return str(err)


def main(argv):
    bad = []
    for name, url in urls():
        code = status(url)
        print("%-4s %s  %s" % (code, name, url))
        if code != 200:
            bad.append((name, url, code))
    if bad:
        print("\n%d of the listed pages did not answer:" % len(bad), file=sys.stderr)
        for name, url, code in bad:
            print("  %s (%s) -> %s" % (name, url, code), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
