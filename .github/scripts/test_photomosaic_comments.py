"""Self-check with made-up comments, offline. Changes no files. Run from the repo root."""
import json
import re

from photomosaic_comments import APP_ID, PAGES, badge, bump, render

EVIL = '</script><script>alert(1)</script> <!-- /comments --> \\1 & "x"'
DATA = {"count": 2, "average": 4.5, "more": False, "comments": [
    {"id": 2, "name": "<b>Eve</b>", "stars": 4, "text": EVIL, "lang": "en", "created": "2099-01-02T10:00:00.000Z"},
    {"id": 1, "name": "Ada", "stars": 5, "text": "Schön", "lang": "de", "created": "2099-01-01T10:00:00.000Z"}]}

for path, texts in PAGES.items():
    page = open(f"photomosaic/{path}index.html", encoding="utf-8").read()
    assert render(page, {"count": 0, "average": None, "comments": [], "more": False}, texts) == page
    out = render(page, DATA, texts)
    assert "<script>alert" not in out and "<b>Eve" not in out
    assert out.count("<article>") == 2 and "Schön" in out and '<details class="write">' in out
    ld = json.loads(re.search(r'<script type="application/ld\+json">\n(.*?)\n</script>', out, re.S)[1])
    app = next(x for x in ld["@graph"] if x.get("@id") == APP_ID)
    assert app["aggregateRating"]["ratingValue"] == "4.5" and app["review"][0]["reviewBody"] == EVIL
    assert render(out, DATA, texts) == out  # running twice changes nothing
for path in ("", "de/", "zh/"):
    page = open(f"{path}projects.html", encoding="utf-8").read()
    for app in ("photomosaic", "fintracker"):
        assert badge(page, {"count": 0, "average": None}, PAGES[path], app) == page
        out = badge(page, DATA, PAGES[path], app)
        assert out.count("★★★★★</span> 4,5 (2)" if path == "de/" else "★★★★★</span> 4.5 (2)") == 1
        assert badge(out, DATA, PAGES[path], app) == out
xml = open("sitemap.xml", encoding="utf-8").read()
assert bump(xml, "2099-01-02").count("2099-01-02") == 4 and bump(xml, "2000-01-01") == xml
print("ok")
