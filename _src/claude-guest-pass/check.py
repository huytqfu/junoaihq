#!/usr/bin/env python3
"""Checks for the built guest pass pages. Exit 1 on any error."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
data = json.load(open(os.path.join(HERE, "content.json"), encoding="utf-8"))
SITE = "https://junoaihq.com"
errs, warn = [], []
paths = {SITE + l["path"] for l in data["langs"]}
for l in data["langs"]:
    p = os.path.join(ROOT, l["path"].strip("/"), "index.html")
    s = open(p, encoding="utf-8").read()
    tag = l["code"]
    if f'<html lang="{l["hreflang"]}">' not in s: errs.append(f"{tag}: html lang")
    if s.count("<h1>") != 1: errs.append(f"{tag}: h1 count")
    alts = set(re.findall(r'hreflang="([^"]+)" href="([^"]+)"', s))
    if {h for _, h in alts if True} - paths - {SITE + "/claude-guest-pass/"}: errs.append(f"{tag}: stray alternate")
    if {h for _, h in alts} != paths: errs.append(f"{tag}: hreflang set not symmetric")
    if ("x-default", SITE + "/claude-guest-pass/") not in alts: errs.append(f"{tag}: x-default")
    if f'<link rel="canonical" href="{SITE}{l["path"]}">' not in s: errs.append(f"{tag}: canonical")
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    g = json.loads(m.group(1))["@graph"]
    for node in g:
        if node["@type"] in ("WebPage", "Article", "FAQPage", "HowTo") and node.get("inLanguage") != l["hreflang"]:
            errs.append(f"{tag}: inLanguage on {node['@type']}")
    faq = next(n for n in g if n["@type"] == "FAQPage")
    shown = [(html.unescape(q), html.unescape(a)) for q, a in re.findall(r'<summary>(.*?)</summary><p>(.*?)</p>', s)]
    ld = [(q["name"], q["acceptedAnswer"]["text"]) for q in faq["mainEntity"]]
    if shown != ld: errs.append(f"{tag}: FAQ schema != visible text")
    how = next(n for n in g if n["@type"] == "HowTo")
    ol = re.search(r"<ol>(.*?)</ol>", s, re.S).group(1)
    if [html.unescape(x) for x in re.findall(r"<li>(.*?)</li>", ol)] != [st["text"] for st in how["step"]]:
        errs.append(f"{tag}: HowTo != visible steps")
    if "REPLACE-WITH-GUEST-PASS-LINK" in s: warn.append(f"{tag}: placeholder link")
    if len(l["desc"]) > 200: warn.append(f"{tag}: meta description {len(l['desc'])} chars")
    if len(l["title"]) > 70: warn.append(f"{tag}: title {len(l['title'])} chars")
for w in warn: print("WARN", w)
for x in errs: print("ERROR", x)
print(f"{len(errs)} errors, {len(warn)} warnings")
sys.exit(1 if errs else 0)
