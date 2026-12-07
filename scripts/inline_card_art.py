#!/usr/bin/env python3
"""Inline the painted card art into the page.

The card paintings for the leather and robe armour families ship as separate
images and are fetched once here, then written into index.html as data URIs so
the published page stays a single file. After the first run the page already
holds the images and this script does nothing.
"""
import base64
import os
import time
import urllib.request

SOURCE = "https://tarnished-card-art-ji35uv-preview.freebuff.site"
FAMILIES = ("leather", "robe")
KINDS = ("heavy", "blade", "staff", "seal", "bow", "fist")
NAMES = ["card-%s-%s" % (family, kind) for family in FAMILIES for kind in KINDS]

PAGE = "index.html"


def fetch(name):
    url = "%s/%s.webp" % (SOURCE, name)
    last = None
    for attempt in range(3):
        try:
            request = urllib.request.Request(
                url, headers={"User-Agent": "tarnished-edition-publish/1.0"}
            )
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
            if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
                return data
            last = RuntimeError("%s did not return a webp" % url)
        except Exception as exc:  # network hiccup, retry once before failing
            last = exc
        time.sleep(2)
    raise SystemExit("could not download %s: %s" % (url, last))


def main():
    if not os.path.exists(PAGE):
        raise SystemExit("%s is missing" % PAGE)
    with open(PAGE, encoding="utf-8") as handle:
        page = handle.read()

    pending = [
        name for name in NAMES if 'url("assets/%s.webp")' % name in page
    ]
    if not pending:
        print("card art already inlined")
        return

    for name in pending:
        reference = 'url("assets/%s.webp")' % name
        encoded = base64.b64encode(fetch(name)).decode("ascii")
        page = page.replace(reference, 'url("data:image/webp;base64,%s")' % encoded)
        print("inlined %s.webp" % name)

    with open(PAGE, "w", encoding="utf-8") as handle:
        handle.write(page)

    for name in NAMES:
        if 'url("assets/%s.webp")' % name in page:
            raise SystemExit("%s was not inlined" % name)
    print("card art inlined into %s" % PAGE)


if __name__ == "__main__":
    main()
