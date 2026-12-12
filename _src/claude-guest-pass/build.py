#!/usr/bin/env python3
"""Build the Claude guest pass guide in every language from content.json.

Usage:
  python3 _src/claude-guest-pass/build.py --link https://claude.ai/...   # real build
  python3 _src/claude-guest-pass/build.py                                # preview, placeholder link

Writes /claude-guest-pass/index.html (en) and /claude-guest-pass/<code>/index.html.
Exits 2 while the placeholder link is still in use, so it is never published by mistake.
"""
import argparse, html, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SITE = "https://junoaihq.com"
PLACEHOLDER = "https://claude.ai/REPLACE-WITH-GUEST-PASS-LINK"
ORG_ID = SITE + "/#org"
SAME_AS = [
    "https://www.youtube.com/@junoaihq", "https://www.tiktok.com/@junoaihq",
    "https://x.com/junoaihq", "https://www.instagram.com/junoaihq",
    "https://www.threads.com/@junoaihq", "https://www.facebook.com/junoaihq",
]
e = html.escape


def ld(lang, data, link):
    url = SITE + lang["path"]
    il = lang["hreflang"]
    en = data["langs"][0]
    art = {
        "@type": "Article", "@id": url + "#article", "inLanguage": il,
        "headline": lang["h1"], "description": lang["desc"],
        "datePublished": data["published"], "dateModified": data["checked"],
        "mainEntityOfPage": {"@id": url + "#webpage"},
        "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID},
        "citation": [data["sources"]["terms"], data["sources"]["help"]],
        "about": {"@type": "Thing", "name": "Claude guest pass"},
    }
    if lang["code"] == "en":
        art["workTranslation"] = [{"@id": SITE + l["path"] + "#article"} for l in data["langs"][1:]]
    else:
        art["translationOfWork"] = {"@id": SITE + en["path"] + "#article"}
    graph = [
        {"@type": "Organization", "@id": ORG_ID, "name": "The Juno Desk", "url": SITE + "/",
         "logo": SITE + "/apple-touch-icon.png", "sameAs": SAME_AS},
        {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "The Juno Desk",
         "publisher": {"@id": ORG_ID}},
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": lang["title"],
         "inLanguage": il, "isPartOf": {"@id": SITE + "/#website"},
         "breadcrumb": {"@id": url + "#breadcrumb"}},
        art,
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": lang["home"], "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": lang["crumb"], "item": url}]},
        {"@type": "HowTo", "@id": url + "#howto", "inLanguage": il, "name": lang["h_steps"],
         "step": [{"@type": "HowToStep", "position": i + 1, "text": s} for i, s in enumerate(lang["steps"])]},
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": il, "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in lang["faq"]]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)


def page(lang, data, link):
    url = SITE + lang["path"]
    alts = "\n".join(f'  <link rel="alternate" hreflang="{l["hreflang"]}" href="{SITE}{l["path"]}">' for l in data["langs"])
    alts += f'\n  <link rel="alternate" hreflang="x-default" href="{SITE}{data["langs"][0]["path"]}">'
    switch = " · ".join(
        (f'<b>{e(l["label"])}</b>' if l is lang else f'<a href="{l["path"]}" hreflang="{l["hreflang"]}" lang="{l["hreflang"]}">{e(l["label"])}</a>')
        for l in data["langs"])
    who = "\n".join(f"    <li>{e(x)}</li>" for x in lang["who"])
    steps = "\n".join(f"    <li>{e(x)}</li>" for x in lang["steps"])
    faq = "\n".join(
        f'  <details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in lang["faq"])
    src = data["sources"]
    return f"""<!DOCTYPE html>
<html lang="{lang['hreflang']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(lang['title'])}</title>
<meta name="description" content="{e(lang['desc'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Inter:wght@400;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
  <link rel="canonical" href="{url}">
{alts}
  <meta property="og:title" content="{e(lang['title'])}">
  <meta property="og:description" content="{e(lang['desc'])}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{url}">
  <meta property="og:site_name" content="The Juno Desk">
  <meta property="og:locale" content="{lang['hreflang'].replace('-', '_')}">
  <meta property="og:image" content="{SITE}/og-image.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{SITE}/og-image.png">
  <meta name="twitter:site" content="@junoaihq">
  <meta name="twitter:title" content="{e(lang['title'])}">
  <meta name="twitter:description" content="{e(lang['desc'])}">
  <meta name="robots" content="index, follow">
  <meta name="referrer" content="strict-origin-when-cross-origin">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <style>
    .pass-cta {{ background: var(--ink); color: var(--paper); border-radius: 4px; padding: 26px 24px; margin: 26px 0; text-align: center; }}
    .pass-cta a.btn {{ display: inline-block; background: var(--red); color: var(--paper); text-decoration: none; font-weight: 700; font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.12em; padding: 12px 22px; border-radius: 2px; }}
    .pass-cta .raw {{ font-family: ui-monospace, monospace; font-size: 0.85rem; word-break: break-all; padding-top: 12px; color: rgba(245,243,238,0.85); }}
    .pass-cta .raw a {{ color: var(--paper); }}
    .pass-cta .note {{ font-size: 0.88rem; color: rgba(245,243,238,0.75); padding-top: 10px; }}
    .article-body ol, .article-body ul {{ padding: 6px 0 6px 1.4em; }}
    .article-body li {{ padding: 3px 0; }}
    details.faq {{ border-bottom: 1px solid rgba(90,95,102,0.35); padding: 10px 0; }}
    details.faq summary {{ font-weight: 700; cursor: pointer; }}
    .langs {{ font-size: 0.85rem; color: var(--slate); padding: 6px 0 0; }}
    .langs a {{ color: var(--ink); }}
    .sources {{ font-size: 0.9rem; }}
    .sources a {{ color: var(--red); }}
  </style>
  <script type="application/ld+json">
{ld(lang, data, link)}
  </script>
</head>
<body>

<header>
  <div class="rule-double"></div>
  <div class="masthead" style="font-size:2rem; padding:10px 0 4px"><a href="/" style="color:inherit;text-decoration:none">The Juno Desk</a></div>
  <div class="rule-double"></div>
  <nav>
    <a href="/">The Briefing</a>
    <a href="/desk-survival/">Desk Survival</a>
    <a href="/about/">About</a>
  </nav>
</header>

<main class="wrap article-body">

  <span class="kicker">{e(lang['kicker'])}</span>
  <h1>{e(lang['h1'])}</h1>
  <p class="byline">{e(lang['byline'])} · <time datetime="{data['checked']}">{e(lang['date_fmt'])}</time></p>
  <p class="langs">{e(lang['langs_label'])}: {switch}</p>

  <p class="standfirst">{e(lang['lead'])}</p>

  <div class="ed-note">{e(lang['disclosure'])}</div>

  <div class="pass-cta">
    <a class="btn" href="{e(link)}" rel="sponsored nofollow noopener" target="_blank">{e(lang['cta'])}</a>
    <p class="raw">{e(lang['link_label'])} <a href="{e(link)}" rel="sponsored nofollow noopener" target="_blank">{e(link)}</a></p>
    <p class="note">{e(lang['cta_note'])}</p>
  </div>

  <h2>{e(lang['h_get'])}</h2>
  <p>{e(lang['get'])}</p>

  <h2>{e(lang['h_who'])}</h2>
  <ul>
{who}
  </ul>

  <h2>{e(lang['h_steps'])}</h2>
  <ol>
{steps}
  </ol>

  <h2>{e(lang['h_after'])}</h2>
  <p>{e(lang['after'])}</p>

  <h2>{e(lang['h_faq'])}</h2>
{faq}

  <h2>{e(lang['h_sources'])}</h2>
  <ul class="sources">
    <li><a href="{src['terms']}" rel="noopener" target="_blank">{e(lang['src_terms'])}</a></li>
    <li><a href="{src['help']}" rel="noopener" target="_blank">{e(lang['src_help'])}</a></li>
  </ul>
  <p class="byline">{e(lang['checked_label'])} <time datetime="{data['checked']}">{e(lang['date_fmt'])}</time>.</p>

</main>

<footer>
  <div class="social wrap">
    <a href="https://www.youtube.com/@junoaihq" target="_blank" rel="noopener">YouTube</a>
    <a href="https://www.tiktok.com/@junoaihq" target="_blank" rel="noopener">TikTok</a>
    <a href="https://x.com/junoaihq" target="_blank" rel="noopener">X</a>
    <a href="https://www.instagram.com/junoaihq" target="_blank" rel="noopener">Instagram</a>
    <a href="https://www.threads.com/@junoaihq" target="_blank" rel="noopener">Threads</a>
    <a href="https://www.facebook.com/junoaihq" target="_blank" rel="noopener">Facebook</a>
  </div>
  <div class="links wrap">
    <a href="/about/">About</a>
    <a href="/contact/">Contact</a>
    <a href="/privacy/">Privacy Policy</a>
    <a href="/terms/">Terms of Service</a>
  </div>
  <p class="fine">© 2026 The Juno Desk · junoaihq.com · Some guides include affiliate links, clearly disclosed.</p>
</footer>

</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--link", default=PLACEHOLDER)
    a = ap.parse_args()
    link = a.link.strip()
    if not link.startswith("https://"):
        sys.exit("link must start with https://")
    data = json.load(open(os.path.join(HERE, "content.json"), encoding="utf-8"))
    for lang in data["langs"]:
        out = os.path.join(ROOT, lang["path"].strip("/"), "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(page(lang, data, link))
        print("wrote", os.path.relpath(out, ROOT))
    if link == PLACEHOLDER:
        print("WARNING: placeholder link in use. Rebuild with --link before publishing.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
