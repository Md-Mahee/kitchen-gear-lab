#!/usr/bin/env python3
"""Publish a post and rebuild every listing page.

  python tools/publish.py post.json     # create a post, then rebuild
  python tools/publish.py --rebuild     # rebuild listings only

post.json keys: category (folder name), slug, title, description, image (path to a
source picture), image_alt, date (YYYY-MM-DD), body_file (HTML: intro <p>, then
<h2 id="..."> sections). Optional: seo_title, faq ([["question","answer"], ...]).
Needs Pillow (pip install pillow) when creating a post.
"""
import json, re, sys, datetime as dt
from email.utils import format_datetime
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://kitchengadgetora.com"
BRAND = "KitchenGadgetora"
CATS = {
    "kitchen-appliances": "Kitchen Appliances",
    "food-prep-tools": "Food Prep Tools",
    "cooking-baking-tools": "Cooking & Baking Tools",
    "kitchen-storage-organization": "Kitchen Storage & Organization",
}
INDEX = ROOT / "search-index.json"

def read(p): return (ROOT / p).read_text(encoding="utf-8")
def write(p, s): (ROOT / p).write_text(s, encoding="utf-8")
def nice(d): return dt.date.fromisoformat(d).strftime("%b %-d, %Y") if sys.platform != "win32" else dt.date.fromisoformat(d).strftime("%b %d, %Y")

def fill(page, name, html):
    pattern = re.compile(rf"(<!--{name}-->).*?(<!--/{name}-->)", re.S)
    assert pattern.search(page), f"marker {name} missing"
    return pattern.sub(lambda m: m[1] + html + m[2], page)

def img(slug, alt, sizes, extra='loading="lazy"'):
    base = f"/images/posts/{slug}"
    return (f'<img src="{base}.webp" srcset="{base}-640.webp 640w, {base}-960.webp 960w, {base}.webp 1440w" '
            f'sizes="{sizes}" alt="{escape(alt)}" width="1440" height="810" {extra}>')

def card(p, featured=False):
    slug = p["u"].rsplit("/", 1)[1]
    sizes = "(max-width: 900px) 100vw, 640px" if featured else "(max-width: 700px) 100vw, 400px"
    return (f'<article class="card {"card-featured" if featured else ""}">'
            f'<a class="card-media" href="{p["u"]}" tabindex="-1" aria-hidden="true">{img(slug, p["a"], sizes)}</a>'
            f'<div class="card-body"><p class="card-meta"><time datetime="{p["d"]}">{nice(p["d"])}</time></p>'
            f'<h3 class="card-title"><a href="{p["u"]}">{escape(p["t"])}</a></h3>'
            f'<p class="card-excerpt">{escape(p["e"])}</p>'
            f'<a class="article-link" href="{p["u"]}" aria-label="Read the guide: {escape(p["t"])}">Read the guide</a></div></article>')

def rebuild():
    posts = sorted(json.loads(read("search-index.json")), key=lambda p: p["d"], reverse=True)
    home = read("index.html")
    home = fill(home, "featured", card(posts[0], True))
    home = fill(home, "latest", "".join(card(p) for p in posts[1:7]))
    write("index.html", home)
    for folder, name in CATS.items():
        mine = [p for p in posts if p["u"].startswith(f"/{folder}/")]
        page = read(f"{folder}/index.html")
        html = card(mine[0], True) if mine else "<p>New guides are coming soon.</p>"
        if len(mine) > 1:
            html += '<div class="home-articles">' + "".join(card(p) for p in mine[1:]) + "</div>"
        page = fill(page, "cards", html)
        items = [{"@type": "ListItem", "position": i, "url": SITE + p["u"], "name": p["t"]} for i, p in enumerate(mine, 1)]
        data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])
        for node in data["@graph"]:
            if node["@type"] == "ItemList": node["itemListElement"] = items
        page = re.sub(r'(<script type="application/ld\+json">).*?(</script>)',
                      lambda m: m[1] + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + m[2], page, flags=re.S)
        write(f"{folder}/index.html", page)
    team = "".join(f'<li><a href="{p["u"]}">{escape(p["t"])}</a></li>' for p in posts)
    write("author/editorial-team.html", fill(read("author/editorial-team.html"), "team", team))

    newest = posts[0]["d"]
    urls = [("/", newest)]
    for folder in CATS:
        urls.append((f"/{folder}", max([p["d"] for p in posts if p["u"].startswith(f"/{folder}/")] or [newest])))
    urls += [(p["u"], p.get("m", p["d"])) for p in posts]
    static = ["about-us", "author/editorial-team", "contact-us", "editorial-policy", "privacy-policy",
              "affiliate-disclosure", "terms-and-conditions"]
    urls += [("/" + s, "2026-12-24") for s in static]
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")

    items = ""
    for p in posts[:20]:
        when = format_datetime(dt.datetime.fromisoformat(p["d"]).replace(tzinfo=dt.timezone.utc), usegmt=True)
        items += (f'<item><title>{escape(p["t"])}</title><link>{SITE}{p["u"]}</link><guid isPermaLink="true">{SITE}{p["u"]}</guid>'
                  f'<description>{escape(p["e"])}</description><pubDate>{when}</pubDate></item>')
    write("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>{BRAND}</title>'
          f'<link>{SITE}/</link><atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>'
          f'<description>Kitchen gadget guides for home cooks.</description><language>en-us</language>{items}</channel></rss>\n')

    llms = f"# {BRAND}\n\n> Research-based buying guides to kitchen gadgets, tools, appliances and storage for home cooks. Guides do not claim hands-on testing unless stated.\n\n## Categories\n\n"
    llms += "".join(f"- [{n}]({SITE}/{f})\n" for f, n in CATS.items()) + "\n## Guides\n\n"
    llms += "".join(f'- [{p["t"]}]({SITE}{p["u"]}): {p["e"]}\n' for p in posts)
    llms += f"\n## About\n\n- [About]({SITE}/about-us)\n- [Editorial policy]({SITE}/editorial-policy)\n- [Contact]({SITE}/contact-us)\n"
    write("llms.txt", llms)

def create(spec_path):
    from PIL import Image, ImageOps
    spec_path = Path(spec_path).resolve()
    s = json.loads(spec_path.read_text(encoding="utf-8"))
    folder, slug, title, desc = s["category"], s["slug"], s["title"], s["description"]
    assert folder in CATS, "unknown category"
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug), "slug: lowercase words joined by hyphens"
    posts = json.loads(read("search-index.json"))
    url = f"/{folder}/{slug}"
    assert url not in [p["u"] for p in posts], "slug already exists"
    seo = s.get("seo_title") or (f"{title} | {BRAND}" if len(title) + len(BRAND) + 3 <= 60 else title)
    if len(seo) > 60: print(f"warning: title is {len(seo)} characters")
    if not 110 <= len(desc) <= 160: print(f"warning: description is {len(desc)} characters")
    body = (spec_path.parent / s["body_file"]).read_text(encoding="utf-8")
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)

    source = Image.open(spec_path.parent / s["image"]).convert("RGB")
    for w, h, suffix in [(1440, 810, ".webp"), (960, 540, "-960.webp"), (640, 360, "-640.webp"), (1200, 630, "-og.jpg")]:
        ImageOps.fit(source, (w, h)).save(ROOT / f"images/posts/{slug}{suffix}", quality=80)

    faq = s.get("faq", [])
    if faq:
        body += '<section class="faq" aria-labelledby="faq"><h2 id="faq">Frequently asked questions</h2>' + "".join(
            f'<details><summary>{escape(q)}</summary><div class="faq-a"><p>{escape(a)}</p></div></details>' for q, a in faq) + "</section>"
        heads.append(("faq", "Frequently asked questions"))
    related = sorted(posts, key=lambda p: (not p["u"].startswith(f"/{folder}/"), p["d"]))[:3]
    body += "<h2>Related kitchen guides</h2><ul>" + "".join(f'<li><a href="{p["u"]}">{escape(p["t"])}</a></li>' for p in related) + "</ul>"

    full = SITE + url
    og = f"{SITE}/images/posts/{slug}-og.jpg"
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "Organization", "@id": SITE + "/#organization", "name": BRAND, "url": SITE + "/",
         "logo": {"@type": "ImageObject", "url": SITE + "/icon-512.png", "width": 512, "height": 512}},
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": BRAND,
         "publisher": {"@id": SITE + "/#organization"}, "inLanguage": "en-US"},
        {"@type": "WebPage", "@id": full + "#webpage", "url": full, "name": title, "description": desc,
         "isPartOf": {"@id": SITE + "/#website"}, "inLanguage": "en-US", "breadcrumb": {"@id": full + "#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": full + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in
            enumerate([("Home", SITE + "/"), (CATS[folder], f"{SITE}/{folder}"), (title, full)], 1)]},
        {"@type": "BlogPosting", "@id": full + "#article", "headline": title, "description": desc,
         "image": [f"{SITE}/images/posts/{slug}.webp", og], "datePublished": s["date"], "dateModified": s["date"],
         "author": {"@type": "Organization", "name": BRAND + " Editors", "url": SITE + "/author/editorial-team"},
         "publisher": {"@id": SITE + "/#organization"}, "mainEntityOfPage": {"@id": full + "#webpage"},
         "inLanguage": "en-US", "articleSection": CATS[folder]}]}
    values = {
        "SEO_TITLE": escape(seo), "TITLE": escape(title), "DESC": escape(desc), "URL": full, "OG": og,
        "JSONLD": json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
        "CAT_URL": "/" + folder, "CAT_NAME": escape(CATS[folder]), "DATE": s["date"], "NICE_DATE": nice(s["date"]),
        "COVER": img(slug, s["image_alt"], "(max-width: 1240px) 100vw, 1180px", 'fetchpriority="high"'),
        "TOC": "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in heads), "BODY": body,
    }
    page = read("tools/post-template.html")
    page = page.replace(f'href="/{folder}">', f'href="/{folder}" aria-current="page">', 1)
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], page)
    write(f"{folder}/{slug}.html", page)
    posts.append({"t": title, "u": url, "c": CATS[folder], "e": desc, "d": s["date"], "a": s["image_alt"]})
    INDEX.write_text(json.dumps(posts, ensure_ascii=False), encoding="utf-8")
    print("created", url)

if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    if sys.argv[1] != "--rebuild": create(sys.argv[1])
    rebuild()
    print("listings, sitemap, feed and llms.txt updated")
