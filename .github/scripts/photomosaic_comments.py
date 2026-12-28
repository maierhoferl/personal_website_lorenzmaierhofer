"""Write the approved PhotoMosaic comments into the subsite's landing pages, so search engines see them.

Runs on every deploy and once a day (static.yml), only on the checked-out copy: the repo keeps the pages
without comments. Fills the <!-- comments --> block, adds aggregateRating and reviews to the JSON-LD and
moves the sitemap date to the newest comment. Comments are strangers' text: everything is escaped.
"""
import json
import re
import time
import urllib.request
from html import escape

API = "https://photomosaic-comments.maierhofer-l.workers.dev/comments"
APP_ID = "https://maierhoferl.github.io/PhotoMosaic/#app"
SHOWN = 100  # ponytail: newest 100 on the page, the rating still counts all; paginate if it ever gets there
# path: (average, one rating)
PAGES = {
    "": ("{avg} of 5 stars, number of ratings: {n}", "{n} of 5 stars"),
    "de/": ("{avg} von 5 Sternen, Anzahl der Bewertungen: {n}", "{n} von 5 Sternen"),
    "fr/": ("{avg} étoiles sur 5, nombre de notes : {n}", "{n} étoiles sur 5"),
    "zh/": ("平均 {avg} 星（满分 5 星），评分数：{n}", "{n} 星（满分 5 星）"),
}


def get(url):
    for wait in (2, 5, None):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "photomosaic-site-build"})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except OSError:
            if wait is None:
                raise
            time.sleep(wait)


def fetch():
    data = get(API)
    while data["more"] and len(data["comments"]) < SHOWN:
        part = get(f"{API}?before={data['comments'][-1]['id']}")
        data["comments"] += part["comments"]
        data["more"] = part["more"] and bool(part["comments"])
    return data


def render(page, data, texts):
    """The landing page with the comments in it. Without comments it stays as it is."""
    if not data["count"]:
        return page
    avg, star = texts
    average = f"{data['average']:.1f}"
    shown = average.replace(".", ",") if texts in (PAGES["de/"], PAGES["fr/"]) else average
    cards = "".join(
        f'\n  <article><span class="stars" role="img" aria-label="{star.format(n=c["stars"])}">{"★" * c["stars"]}{"☆" * (5 - c["stars"])}</span>'
        f'<p lang="{escape(c["lang"])}" dir="auto">{escape(c["text"])}</p>'
        f'<footer><b dir="auto">{escape(c["name"])}</b> <time datetime="{escape(c["created"])}">{escape(c["created"][:10])}</time></footer></article>'
        for c in data["comments"][:SHOWN])
    block = f'<!-- comments --><p class="average">{avg.format(avg=shown, n=data["count"])}</p>\n<div class="said">{cards}\n</div><!-- /comments -->'
    page, n = re.subn(r"<!-- comments -->.*?<!-- /comments -->", lambda _: block, page, flags=re.S)
    assert n == 1, "no place for comments"
    page = page.replace('<details class="write" open>', '<details class="write">')

    def rate(m):
        ld = json.loads(m[2])
        app = next(x for x in ld["@graph"] if x.get("@id") == APP_ID)
        app["aggregateRating"] = {"@type": "AggregateRating", "ratingValue": average, "ratingCount": data["count"], "bestRating": 5, "worstRating": 1}
        app["review"] = [{"@type": "Review", "author": {"@type": "Person", "name": c["name"]}, "datePublished": c["created"][:10], "reviewBody": c["text"], "inLanguage": c["lang"],
                          "reviewRating": {"@type": "Rating", "ratingValue": c["stars"], "bestRating": 5, "worstRating": 1}} for c in data["comments"][:SHOWN]]
        return m[1] + json.dumps(ld, ensure_ascii=False, indent=1).replace("<", "\\u003c") + m[3]
    page, n = re.subn(r'(<script type="application/ld\+json">\n)(.*?)(\n</script>)', rate, page, flags=re.S)
    assert n == 1, "no JSON-LD"
    return page


def bump(xml, day):
    """Sitemap with the landing pages dated no earlier than the newest comment."""
    for path in PAGES:
        loc = re.escape(f"<loc>https://lorenzmaierhofer.com/photomosaic/{path}</loc>")
        xml, n = re.subn(rf"({loc}.*?<lastmod>)(.*?)(</lastmod>)", lambda m: m[1] + max(m[2], day) + m[3], xml, count=1, flags=re.S)
        assert n == 1, path
    return xml


def edit(file, change):
    with open(file, encoding="utf-8") as f:
        old = f.read()
    new = change(old)
    with open(file, "w", encoding="utf-8") as f:
        f.write(new)


if __name__ == "__main__":
    data = fetch()
    for path, texts in PAGES.items():
        edit(f"photomosaic/{path}index.html", lambda s: render(s, data, texts))
    if data["count"]:
        edit("sitemap.xml", lambda s: bump(s, data["comments"][0]["created"][:10]))
    print("PhotoMosaic comments:", data["count"])
