#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build The City Nest static site. Run from anywhere:  python3 _build/build.py

Writes (in the repo root): index.html (German, default), en/ fr/ es/ it/,
robots.txt, sitemap.xml, llms.txt, listing.json.
Photos live in img/ and are referenced by name; this script does not touch them.
"""
import json
import os
import sys
from html import escape
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from content import *  # noqa

from PIL import Image


def e(s):
    return escape(s, quote=False)


def a(s):
    return escape(s, quote=True)


def img_name(key, n):
    return f"the-city-nest-zurich-{SLUG[key]}-{n}.jpg"


def gallery_items():
    """[(key, n, filename, (w, h))] in display order."""
    seen, total, items = {}, {}, []
    for k in GALLERY:
        total[k] = total.get(k, 0) + 1
    for k in GALLERY:
        seen[k] = seen.get(k, 0) + 1
        fn = img_name(k, seen[k])
        with Image.open(os.path.join(ROOT, "img", fn)) as im:
            size = im.size
        items.append((k, seen[k], total[k], fn, size))
    return items


def alt_for(t, k, n, total):
    cap = t["cap"][k]
    num = f" ({n}/{total})" if total > 1 else ""
    return f"{cap}{num}, The City Nest, Zürich"


GA = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-YET4HYZLY6"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());

  gtag('config', 'G-YET4HYZLY6');
</script>"""

LANG_ENGLISH = {"de": "German", "en": "English", "fr": "French"}


def jsonld(lang, items):
    t = T[lang]
    url = SITE + URL_PATH[lang]
    org_id, apt_id, site_id = SITE + "/#organization", SITE + "/#apartment", SITE + "/#website"
    images = []
    for i, (k, n, tot, fn, (w, h)) in enumerate(items):
        images.append({
            "@type": "ImageObject",
            "@id": f"{SITE}/img/{fn}",
            "contentUrl": f"{SITE}/img/{fn}",
            "name": alt_for(t, k, n, tot),
            "caption": t["cap"][k],
            "width": w, "height": h,
            "encodingFormat": "image/jpeg",
        })
    plan_fn = "the-city-nest-zurich-floor-plan.png"
    with Image.open(os.path.join(ROOT, "img", plan_fn)) as im:
        pw, ph = im.size
    images.append({"@type": "ImageObject", "@id": f"{SITE}/img/{plan_fn}", "contentUrl": f"{SITE}/img/{plan_fn}",
                   "name": t["plan_alt"], "caption": t["plan_h"], "width": pw, "height": ph, "encodingFormat": "image/png"})
    feats = t["features"]
    amenity = [{"@type": "LocationFeatureSpecification", "name": feats[i], "value": True} for i in (3, 4, 5, 6)]
    graph = [
        {"@type": "Organization", "@id": org_id, "name": "The City Nest", "url": SITE + "/", "email": EMAIL,
         "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "email": EMAIL,
                          "availableLanguage": ["German", "English", "French"]}},
        {"@type": "WebSite", "@id": site_id, "url": SITE + "/", "name": "The City Nest", "publisher": {"@id": org_id},
         "inLanguage": LANGS},
        {"@type": "RealEstateListing", "@id": url + "#listing", "url": url, "name": t["title"],
         "description": t["meta"], "inLanguage": lang, "isPartOf": {"@id": site_id},
         "datePosted": UPDATED, "dateModified": UPDATED,
         "primaryImageOfPage": {"@id": f"{SITE}/img/{img_name(GALLERY[0], 1)}"},
         "about": {"@id": apt_id}, "mainEntity": {"@id": apt_id},
         "offers": {"@type": "Offer", "businessFunction": "http://purl.org/goodrelations/v1#Sell",
                    "availability": "https://schema.org/InStock", "priceCurrency": "CHF",
                    "description": f"{t['price_desc']}. {t['availability']}.",
                    "seller": {"@id": org_id}, "itemOffered": {"@id": apt_id}}},
        {"@type": "Apartment", "@id": apt_id, "name": t["listing_name"], "description": t["about_lede"] + " " + t["about_p1"],
         "floorSize": {"@type": "QuantitativeValue", "value": FACTS["living_area_m2"], "unitCode": "MTK", "name": t["f_area"]},
         "numberOfRooms": FACTS["rooms"], "numberOfBedrooms": FACTS["bedrooms"],
         "numberOfBathroomsTotal": FACTS["bathrooms"], "floorLevel": "3. OG",
         "amenityFeature": amenity,
         "address": {"@type": "PostalAddress", "streetAddress": "Rüdigerstrasse", "postalCode": "8045",
                     "addressLocality": "Zürich", "addressRegion": "ZH", "addressCountry": "CH"},
         "geo": {"@type": "GeoCoordinates", "latitude": GEO_PUBLIC[0], "longitude": GEO_PUBLIC[1]},
         "image": [{"@id": i["@id"]} for i in images]},
    ] + images
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def build_page(lang):
    t = T[lang]
    items = gallery_items()
    url = SITE + URL_PATH[lang]
    og_img = f"{SITE}/img/{items[0][3]}"
    mailto = f"mailto:{EMAIL}?subject={quote(t['mail_subject'], safe='')}&body={quote(t['mail_body'], safe='')}"

    alts = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{URL_PATH[l]}">' for l in LANGS)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{SITE}/">'
    og_alt = "\n".join(f'<meta property="og:locale:alternate" content="{LANG_LOCALE[l]}">' for l in LANGS if l != lang)

    nav = "\n      ".join(
        f'<a href="{URL_PATH[l]}" hreflang="{l}" lang="{l}" title="{LANG_NAME[l]}"'
        + (' class="active" aria-current="page"' if l == lang else "") + f'>{LANG_LABEL[l]}</a>'
        for l in LANGS)

    facts = [("138", "m²", t["f_area"]), ("5.5" if lang in ("de", "en") else "5,5", "", t["f_rooms"]),
             ("3", "", t["f_beds"]), ("2", "", t["f_baths"]), ("16", "m²", t["f_balcony"]), ("1", "", t["f_parking"])]
    facts_html = "\n      ".join(
        f'<div class="fact"><dt class="lbl">{e(l)}</dt><dd class="num">{n}{f"<span>{u}</span>" if u else ""}</dd></div>'
        for n, u, l in facts)

    # gallery
    lead = items[0]
    lead_html = (f'<figure class="gallery-lead">\n        <img src="/img/{lead[3]}" alt="{a(alt_for(t, lead[0], lead[1], lead[2]))}" '
                 f'width="{lead[4][0]}" height="{lead[4][1]}" fetchpriority="high">\n'
                 f'        <figcaption>{e(t["cap"][lead[0]])}</figcaption>\n      </figure>')
    rest = []
    for k, n, tot, fn, (w, h) in items[1:]:
        rest.append(f'        <figure class="ph">\n          <img src="/img/{fn}" alt="{a(alt_for(t, k, n, tot))}" '
                    f'width="{w}" height="{h}" loading="lazy" decoding="async">\n'
                    f'          <figcaption>{e(t["cap"][k])}</figcaption>\n        </figure>')
    gallery_html = "\n".join(rest)

    # rooms table
    rows = []
    for num, key, area in ROOMS:
        val = e(t["open_plan"]) if area is None else f"{area}&nbsp;m²"
        rows.append(f'<tr><td class="n">{num}</td><td class="r">{e(t["room"][key])}</td><td>{val}</td></tr>')
    rows.append(f'<tr class="floor"><td></td><td class="r">{e(t["floor_label"])}</td><td>{e(t["floor_value"])}</td></tr>')
    rooms_html = "\n            ".join(rows)

    feat_html = "\n        ".join(f"<li>{e(f)}</li>" for f in t["features"])
    loc_html = "\n          ".join(f"<li><strong>{e(x)}</strong><br>{e(y)}</li>" for x, y in t["loc_list"])
    tabs = "\n        ".join(
        f'<button data-cat="{c}"{" class=\"active\"" if c == "all" else ""}>{e(t["map"][c])}</button>'
        for c in ["all", "shop", "grocery", "school", "leisure", "transit"])
    maplist = []
    for cat, pts in POI.items():
        for i, p in enumerate(pts):
            maplist.append(f'<li data-cat="{cat}" data-i-x="{i}"><span class="dot" style="background:{CATCOLOR[cat]}"></span>{e(p[0])}</li>')
    maplist_html = "".join(maplist)

    css = open(os.path.join(HERE, "style.css"), encoding="utf-8").read()
    js = (open(os.path.join(HERE, "map.js"), encoding="utf-8").read()
          .replace("__HOME__", json.dumps(list(HOME)))
          .replace("__POI__", json.dumps(POI, ensure_ascii=False))
          .replace("__CATCOLOR__", json.dumps(CATCOLOR)))

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<script>document.documentElement.className+=' js';</script>
{GA}
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(t["title"])}</title>
<meta name="description" content="{a(t["meta"])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
{alts}
<link rel="alternate" type="text/markdown" href="/llms.txt" title="Summary for AI agents">
<link rel="alternate" type="application/json" href="/listing.json" title="Listing data (JSON)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="The City Nest">
<meta property="og:title" content="{a(t["title"])}">
<meta property="og:description" content="{a(t["meta"])}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{LANG_LOCALE[lang]}">
{og_alt}
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="{items[0][4][0]}">
<meta property="og:image:height" content="{items[0][4][1]}">
<meta property="og:image:alt" content="{a(alt_for(t, items[0][0], items[0][1], items[0][2]))}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Lato:wght@300;400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
<script type="application/ld+json">
{jsonld(lang, items)}
</script>
<style>
{css}
</style>
</head>
<body>

<header>
  <div class="header-inner">
    <div class="brand"><a href="{URL_PATH[lang]}">The <em>City Nest</em></a></div>
    <nav class="lang-switch" aria-label="{a(t["home_aria"])}">
      {nav}
    </nav>
  </div>
</header>

<main>

  <!-- HERO -->
  <div class="hero">
    <div class="eyebrow">{e(t["hero_eyebrow"])}</div>
    <h1>The <span class="addr">City&nbsp;Nest</span><span class="sr-only">{e(t["h1_sr"])}</span></h1>
    <div class="hero-rule"></div>
    <p class="subline">{e(t["hero_sub"])}</p>
    <div class="meta">Rüdigerstrasse · Kreis 3 · Zürich</div>
  </div>

  <!-- KEY FACTS -->
  <div class="facts">
    <dl class="facts-grid">
      {facts_html}
    </dl>
  </div>

  <!-- ABOUT -->
  <section id="about">
    <div class="wrap about-grid reveal">
      <div class="about-head">
        <div class="eyebrow">{e(t["about_eyebrow"])}</div>
        <h2>{e(t["about_h"])}</h2>
      </div>
      <p class="lede">{e(t["about_lede"])}</p>
      <div class="body-copy">
        <p>{e(t["about_p1"])}</p>
      </div>
    </div>
  </section>

  <!-- GALLERY -->
  <section id="gallery">
    <div class="wrap reveal">
      <div class="eyebrow">{e(t["gal_eyebrow"])}</div>
      <h2>{e(t["gal_h"])}</h2>
      {lead_html}
      <div class="gallery">
{gallery_html}
      </div>
    </div>
  </section>

  <!-- FLOOR PLAN -->
  <section id="floorplan">
    <div class="wrap reveal">
      <div class="eyebrow">{e(t["plan_eyebrow"])}</div>
      <h2>{e(t["plan_h"])}</h2>
      <p class="plan-intro">{e(t["plan_intro"])}</p>
      <div class="plan-grid">
        <div>
          <table class="rooms">
            <caption class="eyebrow">{e(t["rooms_h"])}</caption>
            <thead><tr><th scope="col"><span class="sr-only">#</span></th><th scope="col">{e(t["rooms_col_room"])}</th><th scope="col">{e(t["rooms_col_area"])}</th></tr></thead>
            <tbody>
            {rooms_html}
            </tbody>
          </table>
          <p class="plan-note">{e(t["plan_note"])}</p>
        </div>
        <figure class="plan">
          <img src="/img/the-city-nest-zurich-floor-plan.png" alt="{a(t["plan_alt"])}" width="1105" height="835" loading="lazy" decoding="async">
        </figure>
      </div>
    </div>
  </section>

  <!-- FEATURES -->
  <section id="features">
    <div class="wrap reveal">
      <div class="eyebrow">{e(t["feat_eyebrow"])}</div>
      <h2>{e(t["feat_h"])}</h2>
      <ul class="features" id="featureList">
        {feat_html}
      </ul>
    </div>
  </section>

  <!-- LOCATION -->
  <section id="location">
    <div class="wrap two-col reveal">
      <div>
        <div class="eyebrow">{e(t["loc_eyebrow"])}</div>
        <h2>{e(t["loc_h"])}</h2>
        <p class="body-copy">{e(t["loc_p"])}</p>
      </div>
      <div class="loc-panel">
        <span class="eyebrow">{e(t["loc_panel_h"])}</span>
        <ul id="locList">
          {loc_html}
        </ul>
      </div>
    </div>
    <div class="wrap map-wrap reveal">
      <div class="map-tabs" role="tablist">
        {tabs}
      </div>
      <div id="mapCanvas" class="map-frame" role="application" aria-label="{a(t["map_aria"])}"></div>
      <ul id="mapList" class="map-list">{maplist_html}</ul>
    </div>
  </section>

  <!-- SALE / INQUIRY -->
  <div class="rent" id="contact">
    <div class="eyebrow">{e(t["sale_eyebrow"])}</div>
    <div class="price">{e(t["price_line"])}</div>
    <a class="cta" href="{a(mailto)}">{e(t["cta"])}</a>
    <p class="contact">{e(t["email_label"])}: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    <p class="avail">{e(t["availability"])}</p>
  </div>

</main>

<footer>
  <div>The City Nest · Rüdigerstrasse · Zürich</div>
  <div class="machine">{e(t["machine_label"])}: <a href="/llms.txt">llms.txt</a> · <a href="/listing.json">listing.json</a> · <a href="/sitemap.xml">sitemap.xml</a></div>
</footer>

<script>
{js}
</script>
</body>
</html>
"""


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def build_machine_files():
    en = T["en"]
    items = gallery_items()
    # robots.txt
    write("robots.txt", f"""# The City Nest: every crawler and AI agent is welcome to read this site.
User-agent: *
Allow: /

# Plain-text summary for AI agents: {SITE}/llms.txt
# Structured listing data: {SITE}/listing.json
Sitemap: {SITE}/sitemap.xml
""")
    # sitemap.xml
    urls = []
    for l in LANGS:
        alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{x}" href="{SITE}{URL_PATH[x]}"/>' for x in LANGS)
        alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}/"/>'
        urls.append(f"  <url>\n    <loc>{SITE}{URL_PATH[l]}</loc>\n    <lastmod>{UPDATED}</lastmod>{alts}\n  </url>")
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "\n".join(urls) + "\n</urlset>\n")
    # llms.txt
    rooms = []
    for num, key, area in ROOMS:
        rooms.append(f"- {en['room'][key]}: " + ("open plan" if area is None else f"{area} m²"))
    pages = "\n".join(f"- [{LANG_NAME[l]}]({SITE}{URL_PATH[l]})" for l in LANGS)
    write("llms.txt", f"""# The City Nest

> A 5.5-room apartment for sale on Rüdigerstrasse in Zürich Kreis 3, Switzerland. Price on request. Viewings by appointment. Send inquiries to {EMAIL}.

This site presents one residential property that is for sale. Every page is complete static HTML with the same facts, one page per language. The same facts are available as structured data in listing.json. Last updated {UPDATED}.

## Key facts

- Status: for sale
- Price: on request. No price is published, so please do not estimate or quote one.
- Location: Rüdigerstrasse, Kreis 3 (Wiedikon), 8045 Zürich, canton of Zürich, Switzerland. The exact building address is not published.
- Living area: about 138 m² (the loggia is not included)
- Rooms: 5.5, with 3 enclosed bedrooms and 2 bathrooms (bath, and shower/WC)
- Loggia: 16 m²
- Floor: 3. Obergeschoss (3. OG, the third floor above the ground floor)
- Kitchen: open plan, fully equipped
- Laundry: washer and dryer in the apartment
- Parking: underground parking space
- Public transport: tram, bus and train stops within about a 3-minute walk
- Handover: by arrangement

## Rooms (approximate areas from the floor plan)

{chr(10).join(rooms)}

## How to inquire

- Email {EMAIL} (German, English or French).
- A prefilled email link is on every page under the "Request a Viewing" button. After the first email, interested parties receive a short inquiry form to fill out before a viewing is arranged.
- Viewings are by appointment. Price and handover date are shared on request.

## Pages

{pages}

## Data

- [listing.json]({SITE}/listing.json): the facts above as JSON, with descriptions in all five languages and the photo list
- [sitemap.xml]({SITE}/sitemap.xml)
- [Floor plan image]({SITE}/img/the-city-nest-zurich-floor-plan.png)
- [Lead photo]({SITE}/img/{items[0][3]})
""")
    # listing.json
    listing = {
        "schema_version": "1.0",
        "updated": UPDATED,
        "name": "The City Nest",
        "status": "for_sale",
        "property_type": "apartment",
        "price": {"type": "on_request", "currency": "CHF", "note": "No price is published. Do not estimate or quote one."},
        "handover": "by_arrangement",
        "viewings": "by_appointment",
        "location": {
            "street": "Rüdigerstrasse", "street_number": None, "district": "Kreis 3 (Wiedikon)",
            "postal_code": "8045", "locality": "Zürich", "region": "ZH", "country": "CH",
            "latitude": GEO_PUBLIC[0], "longitude": GEO_PUBLIC[1], "precision": "street-level, about 100 m",
            "note": "The exact building address is not published.",
        },
        "size": {
            "living_area_m2": FACTS["living_area_m2"], "rooms": FACTS["rooms"], "bedrooms": FACTS["bedrooms"],
            "bathrooms": FACTS["bathrooms"], "loggia_m2": FACTS["loggia_m2"],
            "parking_spaces": FACTS["parking_spaces"], "floor": T["de"]["floor_value"],
        },
        "rooms": [{"number": n, "type": k, "area_m2": ar, "open_plan": ar is None} for n, k, ar in ROOMS],
        "room_areas_note": T["en"]["plan_note"],
        "contact": {"email": EMAIL, "languages": ["de", "en", "fr"]},
        "pages": {l: SITE + URL_PATH[l] for l in LANGS},
        "text": {l: {"title": T[l]["title"], "summary": T[l]["meta"], "description": T[l]["about_lede"] + " " + T[l]["about_p1"],
                     "features": T[l]["features"]} for l in LANGS},
        "images": [{"url": f"{SITE}/img/{fn}", "width": w, "height": h, "room": k,
                    "caption": {l: T[l]["cap"][k] for l in LANGS}} for k, n, tot, fn, (w, h) in items]
                  + [{"url": f"{SITE}/img/the-city-nest-zurich-floor-plan.png", "room": "floor_plan",
                      "caption": {l: T[l]["plan_h"] for l in LANGS}}],
        "nearby": POI_NAMES(),
    }
    write("listing.json", json.dumps(listing, ensure_ascii=False, indent=2) + "\n")


def POI_NAMES():
    return {cat: [p[0] for p in pts] for cat, pts in POI.items()}


def main():
    for l in LANGS:
        write("index.html" if l == "de" else f"{l}/index.html", build_page(l))
    build_machine_files()
    print("built:", ", ".join(["index.html"] + [f"{l}/index.html" for l in LANGS[1:]] + ["robots.txt", "sitemap.xml", "llms.txt", "listing.json"]))


if __name__ == "__main__":
    main()
