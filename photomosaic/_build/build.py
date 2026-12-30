#!/usr/bin/env python3
"""Writes photomosaic/{,de/,fr/,zh/}{,guide/}index.html. Run from anywhere: python3 build.py
Needs node and the app repo next to this one (../PhotoMosaic), whose lang files supply the shared terms."""
import html, json, re, subprocess
from pathlib import Path
from strings import L

OUT = Path(__file__).resolve().parent.parent
APPREPO = OUT.parent.parent / "PhotoMosaic"
SITE, APP = "https://lorenzmaierhofer.com/", "https://mosaic.lorenzmaierhofer.com/"
BASE, PERSON = SITE + "photomosaic/", {"@id": SITE + "#person"}
TAG = {"en": "en", "de": "de", "fr": "fr", "zh": "zh-Hans"}
STYLES = ["klimt", "byzantine", "roman", "cubist", "gaudi", "islamic", "pool"]
APPLANGS = {"en": "English", "zh": "中文", "hi": "हिन्दी", "es": "Español", "fr": "Français", "ar": "العربية", "bn": "বাংলা", "pt": "Português", "ru": "Русский", "ur": "اردو", "de": "Deutsch"}
PRINTS = [("40 × 30 cm", 40, 30), ("A2 (59.4 × 42 cm)", 59.4, 42), ("A1 (84.1 × 59.4 cm)", 84.1, 59.4), ("A0 (118.9 × 84.1 cm)", 118.9, 84.1)]
e = html.escape
path = lambda l: "" if l == "en" else l + "/"


def app_texts(l):
    js = f"import({json.dumps((APPREPO / 'lang' / f'{l}.js').as_uri())}).then(m=>console.log(JSON.stringify(m.default)))"
    d = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    fill = lambda s: re.sub(r"\{(\w+)\}", lambda m: d.get(m[1], m[0]), s)
    return {k: fill(v).replace("您", "你") for k, v in d.items()}


def crafts():
    """The six crafts with their difficulty and steps, from the app."""
    js = f"import({json.dumps((APPREPO / 'craft.js').as_uri())}).then(m=>console.log(JSON.stringify(m.CRAFTS)))"
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


level = lambda a, c: re.split("[,，]", a["craftLevels"])[c["level"]].strip()


def rich(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(s, quote=False))
    return re.sub(r"\[(.+?)\]", r'<a href="https://\1" rel="noopener">\1</a>', s)


def split(s):
    """'**Head.** Rest' -> (Head, Rest)"""
    m = re.match(r"\*\*(.+?)[.。]?\*\*\s*(.*)", s)
    return m[1], m[2]


def page(l, t, sub, title, desc, body, graph, img):
    url, up = BASE + path(l) + sub, "../" * ((l != "en") + (sub != ""))  or "./"
    alts = "\n".join(f'<link rel="alternate" hreflang="{h}" href="{BASE}{path(x)}{sub}">' for x, h in [*TAG.items(), ("en", "x-default")])
    crumbs = [(t["crumb"], SITE + (path(l) if l != "fr" else "")), ("PhotoMosaic", BASE + path(l))] + ([(t["nav_guide"], url)] if sub else [])
    graph = graph + [{"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]}]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1).replace("<", "\\u003c")
    home = "" if sub == "" else "../"
    langs = "".join(f'<a href="{up}{path(x)}{sub}" lang="{TAG[x]}" hreflang="{TAG[x]}"{" aria-current=true" if x == l else ""}>{n}</a>' for x, n in [("en", "EN"), ("de", "DE"), ("fr", "FR"), ("zh", "中文")])
    proj = SITE + {"de": "de/", "zh": "zh/"}.get(l, "") + "projects.html"
    return f"""<!DOCTYPE html>
<html lang="{TAG[l]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="author" content="Lorenz Maierhofer">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
{alts}
<link rel="alternate" type="text/plain" href="/photomosaic/llms.txt" title="llms.txt">
<meta property="og:type" content="{'article' if sub else 'website'}">
<meta property="og:site_name" content="PhotoMosaic">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#16245c">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
{img}<link rel="stylesheet" href="{up}photomosaic.css">
<script type="application/ld+json">
{ld}
</script>
<script defer data-domain="lorenzmaierhofer.com" src="https://plausible.io/js/script.js"></script>
</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
<header class="bar">
  <a class="logo" href="{home or './'}"><img src="{up}logo.svg" alt="PhotoMosaic" width="153" height="56"></a>
  <nav>
    <a href="{'./' if sub else 'guide/'}"{' aria-current="page"' if sub else ''}>{t['nav_guide']}</a>
    <a href="{home}#ratings">{t['nav_talk']}</a>
  </nav>
  <nav class="langs" aria-label="{t['lang']}">{langs}</nav>
  <a class="go" href="{APP}{path(l)}">{t['open']}</a>
</header>
<main id="main">
{body}
<section class="end">
  <h2>{t['h_end']}</h2>
  <p>{t['p_end']}</p>
  <a class="go" href="{APP}{path(l)}">{t['open']}</a>
  <h3>{t['h_langs']}</h3>
  <p class="applangs">{' '.join(f'<a href="{APP}{path(x)}" lang="{x}" hreflang="{x}">{n}</a>' for x, n in APPLANGS.items())}</p>
</section>
</main>
<footer>
  <p>{t['foot']} <a href="{SITE}{path(l) if l != 'fr' else ''}">{t['crumb']}</a>. <a href="{proj}">{t['more_proj']}</a></p>
  <p>{t['credit']}</p>
  <p>{t['stats']}</p>
</footer>
</body>
</html>
"""


def landing(l, t, a):
    up = "../" if l != "en" else "./"
    steps = [split(a[f"how{i}"]) for i in range(1, 5)]
    feats = [a[f"why{i}"].replace("**", "") for i in range(1, 13)] + [t["h_craft"] + t["colon"] + ", ".join(a[c["name"]] for c in CRAFTS.values())]
    kinds = "".join(f"""
    <figure class="{m}"><img src="{up}img/mode-{m}.webp" alt="{e(t['a_' + m])}" width="800" height="600" loading="lazy">
      <figcaption><h3>{a['mosaic' + m.title()]}</h3><p>{a['mode' + m.title()]}</p></figcaption></figure>""" for m in ["photo", "stone", "word"])
    picks = "".join(f'<label><input type="radio" name="style" value="{s}"{" checked" if s == "klimt" else ""}><span>{a["style_" + s]}</span></label>' for s in STYLES)
    styles = "".join(f"""
    <figure><img src="{up}img/{s}{"" if s == "klimt" else "-s"}.webp" alt="{e(t['a_style'].format(s=a['style_' + s]))}" width="420" height="560" loading="lazy">
      <figcaption><h3>{split(a['d_' + s])[0]}</h3><p>{split(a['d_' + s])[1]}</p></figcaption></figure>""" for s in STYLES)
    made = "".join(f"""
    <figure><img src="{up}img/craft-{i}.webp" alt="{e(t['a_' + k])}" width="800" height="600" loading="lazy"><figcaption><h3>{t['c_' + k]}</h3></figcaption></figure>""" for k, i in [("beads", "beads"), ("plan", "beads-plan"), ("stitch", "stitch")])
    kits = "".join(f"<div><dt>{a[c['name']]}</dt><dd>{a['craftLevel']}{t['colon']}{level(a, c)}</dd></div>" for c in CRAFTS.values())
    topics = "".join(f'<li><a href="{APP}{u}">{n}</a></li>' for n, u in t["topics"])
    faq = "\n".join(f"  <details><summary>{e(q)}</summary><p>{e(x)}</p></details>" for q, x in t["faq"])
    body = f"""<section class="hero">
  <div class="say">
    <h1>{t['h1']}</h1>
    <p class="lede">{t['lede']}</p>
    <p class="acts"><a class="go" href="{APP}{path(l)}">{t['open']}</a> <a class="quiet" href="guide/">{t['see']}</a></p>
    <p class="free">{t['free']}</p>
  </div>
  <div class="demo">
    <div class="compare" id="compare">
      <img src="{up}img/orig.webp" alt="" width="840" height="1120">
      <img id="mosaic" src="{up}img/klimt.webp" alt="{e(t['a_style'].format(s=a['style_klimt']))}" width="840" height="1120" fetchpriority="high">
      <input type="range" id="cut" min="0" max="100" value="38" aria-label="{t['slider']}">
    </div>
    <fieldset class="picks" id="picks"><legend>{t['pick']}</legend>{picks}</fieldset>
    <p class="cap">{t['cap']}</p>
  </div>
</section>
<section class="kinds">
  <h2>{t['h_kinds']}</h2>
  <div class="three">{kinds}
  </div>
</section>
<section class="how">
  <h2>{t['h_how']}</h2>
  <div class="two">
    <a href="{APP}{path(l)}"><img src="{up}img/app-{l}.webp" alt="{e(t['a_app'])}" width="1280" height="860" loading="lazy"></a>
    <div><ol>{''.join(f'<li><b>{n}</b> {x}</li>' for n, x in steps)}</ol>
    <p><a href="guide/">{t['more_how']}</a></p></div>
  </div>
</section>
<section class="styles">
  <h2>{t['h_styles']}</h2>
  <p>{t['p_styles']}</p>
  <div class="seven">{styles}
  </div>
</section>
<section class="craft">
  <h2>{t['h_craft']}</h2>
  <p>{t['p_craft']}</p>
  <div class="made">{made}
  </div>
  <dl class="kits">{kits}</dl>
  <p><a href="guide/#craft">{t['more_craft']}</a></p>
  <h3>{t['h_topics']}</h3>
  <ul class="topics">{topics}</ul>
</section>
<section class="priv">
  <h2>{t['h_priv']}</h2>
  <div><p>{t['p_priv']}</p>
  <p><a href="https://github.com/maierhoferl/PhotoMosaic">{t['src']}</a></p></div>
</section>
<section class="talk" id="ratings">
  <h2>{t['h_talk']}</h2>
  <p>{t['p_talk']} <a href="{APP}comments/?lang={l}" target="_blank" rel="noopener">{t['talk_open']}</a></p>
  <!-- comments --><!-- /comments -->
  <details class="write" open><summary>{a['tell']}</summary>
  <iframe src="{APP}comments/?lang={l}" title="{e(t['talk_title'])}" loading="lazy"></iframe></details>
</section>
<section class="faq">
  <h2>{t['h_faq']}</h2>
{faq}
</section>
<script>
const compare = document.getElementById('compare'), mosaic = document.getElementById('mosaic'), cut = document.getElementById('cut');
cut.oninput = () => compare.style.setProperty('--cut', cut.value + '%');
document.getElementById('picks').onchange = e => {{
  mosaic.src = '{up}img/' + e.target.value + '.webp';
  mosaic.alt = {json.dumps(t['a_style'], ensure_ascii=False)}.replace('{{s}}', e.target.nextElementSibling.textContent);
}};
cut.oninput(); // the browser may restore an earlier position on reload
const picked = document.querySelector('#picks :checked'); if (picked.value !== 'klimt') picked.dispatchEvent(new Event('change', {{ bubbles: true }}));
</script>"""
    url = BASE + path(l)
    app = {"@type": "WebApplication", "@id": APP + "#app", "name": "PhotoMosaic", "url": APP + path(l), "mainEntityOfPage": url, "description": t["desc"],
           "applicationCategory": "MultimediaApplication", "operatingSystem": "Any", "browserRequirements": "Requires JavaScript",
           "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "inLanguage": list(APPLANGS),
           "image": BASE + "og.png", "screenshot": f"{BASE}img/app-{l}.webp", "featureList": feats, "author": PERSON, "sameAs": "https://github.com/maierhoferl/PhotoMosaic",
           "discussionUrl": APP + "comments/"}
    graph = [{"@type": "WebPage", "@id": url, "url": url, "name": t["title"], "description": t["desc"], "inLanguage": TAG[l], "isPartOf": {"@id": SITE + "#website"},
              "author": PERSON, "mainEntity": {"@id": APP + "#app"}, "primaryImageOfPage": BASE + "img/klimt.webp"}, app,
             {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": TAG[l], "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": x}} for q, x in t["faq"]]}]
    return page(l, t, "", t["title"], t["desc"], body, graph, f'<link rel="preload" as="image" href="{up}img/klimt.webp" fetchpriority="high">\n')


def guide(l, t, a):
    up = "../" * (1 + (l != "en"))
    dec = lambda s: s if l in ("en", "zh") else s.replace(".", ",")
    cm = lambda s: s.replace(" cm", " 厘米") if l == "zh" else s
    row = lambda n, w, h: f"<tr><th scope=row>{cm(dec(n))}</th>" + "".join(f"<td>{t['g_cell'].format(c=dec(f'{w / c:.1f}'), t=c * round(h / (w / c)))}</td>" for c in (20, 40, 80)) + "</tr>"
    li = lambda *k: "<ol>" + "".join(f"<li>{rich(a[x])}</li>" for x in k) + "</ol>"
    sets = [("cols", "dCols"), ("mix", "dMix"), ("focus", "dFocus"), ("repeats", "dRepeats"), ("bright", "dBright"), ("through", "dThrough"), ("tilt", "dTilt")]
    steps = [split(a[f"how{i}"]) for i in range(1, 5)]
    kits = "".join(f"<h3>{a[c['name']]}</h3><p>{a['craftLevel']}{t['colon']}{level(a, c)}<br>{a['craftNeed']}{t['colon']}{a['need_' + k]}</p>{li(*(f'step_{s}' for s in [*c['steps'], 'done']))}<p>{a['tip_' + k]}</p>" for k, c in CRAFTS.items())
    body = f"""<article class="guide">
  <h1>{t['g_h1']}</h1>
  <p class="lede">{t['g_lede']}</p>
  <h2>{t['h_how']}</h2>
  {li('how1', 'how2', 'how3', 'how4')}
  <h2>{t['g_tiles']}</h2>
  <p>{t['g_tiles_p']}</p>
  <div class="wide"><table>
    <thead><tr><th scope="col">{t['g_size']}</th>{''.join(f'<th scope=col>{t["g_per"].format(n=n)}</th>' for n in (20, 40, 80))}</tr></thead>
    <tbody>{''.join(row(*p) for p in PRINTS)}</tbody>
  </table></div>
  <p>{t['g_tiles_n']}</p>
  <h2>{a['hSet']}</h2>
  <dl>{''.join(f'<dt>{a[k]}</dt><dd>{rich(a[d])}</dd>' for k, d in sets)}</dl>
  <h2>{a['hPrint']}</h2>
  <p>{a['dFormat']}</p>
  <p>{a['print']}</p>
  <h3>{t['g_files']}</h3>
  <div class="wide"><table>
    <thead><tr><th scope="col">{t['g_file']}</th><th scope="col">{t['g_use']}</th></tr></thead>
    <tbody>{''.join(f'<tr><th scope=row>{x}</th><td>{y}</td></tr>' for x, y in t['files'])}</tbody>
  </table></div>
  <p>{a['sheetsHint']}</p>
  <h2 id="craft">{a['craft']}</h2>
  <p>{a['dCraft']}</p>
  {kits}
  <p>{a['craftRough']}</p>
  <h3>{a['planTitle']}</h3>
  <p>{a['planHint']}</p>
  <h2>{a['hArchive']}</h2>
  <p>{t['g_archive_p']}</p>
  <h3>{a['google']}</h3>
  <p>{t['g_album']}</p>{li('gAlbum1', 'gAlbum2')}
  <p>{t['g_all']}</p>{li('gAll1', 'gAll2', 'gAll3')}
  <h3>{a['apple']}</h3>
  <p>{a['aMac']}</p>{li('aMac1', 'aMac2')}
  <p>{a['aWeb']}</p>{li('aWeb1', 'aWeb2')}
  <p>{t['g_all']}</p>{li('aAll1', 'aAll2')}
  <p>{t['g_phone']}</p>
  <p>{a['heic']}</p>
  <h2>{a['hGood']}</h2>
  <p>{a['good']}</p>
</article>"""
    url = BASE + path(l) + "guide/"
    graph = [{"@type": "TechArticle", "@id": url, "url": url, "headline": t["g_h1"], "description": t["g_desc"], "inLanguage": TAG[l], "image": BASE + "og.png",
              "author": PERSON, "about": {"@type": "WebApplication", "@id": APP + "#app", "name": "PhotoMosaic", "url": APP}, "isPartOf": {"@id": SITE + "#website"}},
             {"@type": "HowTo", "name": t["g_h1"], "inLanguage": TAG[l], "tool": {"@type": "HowToTool", "name": "PhotoMosaic"},
              "step": [{"@type": "HowToStep", "position": i, "name": n, "text": x} for i, (n, x) in enumerate(steps, 1)]}]
    return page(l, t, "guide/", t["g_title"], t["g_desc"], body, graph, "")


def sitemap():
    f = OUT.parent / "sitemap.xml"
    s = re.sub(r"\n    <!-- PhotoMosaic -->.*?<!-- /PhotoMosaic -->", "", f.read_text(encoding="utf-8"), flags=re.S)
    urls = "".join(f"\n    <url>\n        <loc>{BASE}{path(l)}{sub}</loc>\n" + "".join(f'        <xhtml:link rel="alternate" hreflang="{h}" href="{BASE}{path(x)}{sub}"/>\n' for x, h in [*TAG.items(), ("en", "x-default")])
                   + f"        <lastmod>2026-12-28</lastmod>\n        <changefreq>monthly</changefreq>\n        <priority>{'0.7' if sub else '0.9'}</priority>\n    </url>" for sub in ("", "guide/") for l in L)
    f.write_text(s.replace("\n</urlset>", f"\n    <!-- PhotoMosaic -->{urls}\n    <!-- /PhotoMosaic -->\n</urlset>"), encoding="utf-8")


if __name__ == "__main__":
    CRAFTS = crafts()
    assert all(L[l].keys() == L["en"].keys() and len(L[l]["faq"]) == len(L["en"]["faq"]) for l in L), "a language misses a text"
    for l, t in L.items():
        a = app_texts(l)
        for sub, make in (("", landing), ("guide/", guide)):
            f = OUT / path(l) / sub / "index.html"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(make(l, t, a), encoding="utf-8")
            print(f.relative_to(OUT.parent))
    sitemap()
