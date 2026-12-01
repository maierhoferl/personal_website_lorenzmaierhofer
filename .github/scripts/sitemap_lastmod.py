"""Set every <lastmod> in sitemap.xml to the last git commit date of the page's file.

News pages render pg_ai_news.json / linkedin_posts.json, so their date is the newest
of the page and those feeds. Run from the repo root; static.yml runs it on every deploy.
Fails loudly if a <loc> has no file behind it.
"""
import os
import re
import subprocess
import xml.etree.ElementTree as ET

SITE = "https://lorenzmaierhofer.com/"
FEEDS = ["pg_ai_news.json", "linkedin_posts.json"]


def git_date(*paths):
    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", *paths],
                         capture_output=True, text=True, check=True).stdout.strip()
    assert out, f"no git history for {paths}"
    return out


def file_for(url):
    path = url[len(SITE):]
    if path == "" or path.endswith("/"):
        path += "index.html"
    elif not os.path.isfile(path):
        path += "/index.html"
    assert os.path.isfile(path), f"sitemap URL has no file: {url}"
    return path


def stamp(block):
    url = re.search(r"<loc>(.*?)</loc>", block).group(1)
    f = file_for(url)
    date = git_date(f, *FEEDS) if f.endswith("news.html") else git_date(f)
    return re.sub(r"<lastmod>.*?</lastmod>", f"<lastmod>{date}</lastmod>", block)


if __name__ == "__main__":
    xml = open("sitemap.xml", encoding="utf-8").read()
    new = re.sub(r"<url>.*?</url>", lambda m: stamp(m.group(0)), xml, flags=re.S)
    ET.fromstring(new.encode())  # self-check: still well-formed
    assert new.count("<lastmod>") == xml.count("<lastmod>")
    open("sitemap.xml", "w", encoding="utf-8").write(new)
    print("sitemap lastmod updated:", new.count("<url>"), "URLs")
