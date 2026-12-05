#!/usr/bin/env python3
"""Add BreadcrumbList JSON-LD to every service page. Idempotent. No price strings touched."""
import os, json
ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://projectpricely.pages.dev"
SKIP = {".git"}
def title(s): return " ".join(w.capitalize() for w in s.split("-"))
n = 0
for svc in sorted(os.listdir(ROOT)):
    d = os.path.join(ROOT, svc)
    if svc in SKIP or not os.path.isdir(d) or not os.path.exists(os.path.join(d, "index.html")): continue
    targets = [(d, None)]
    for st in sorted(os.listdir(d)):
        if os.path.exists(os.path.join(d, st, "index.html")): targets.append((os.path.join(d, st), st))
    for p, st in targets:
        f = os.path.join(p, "index.html")
        h = open(f, encoding="utf-8").read()
        if "BreadcrumbList" in h or "</head>" not in h: continue
        items = [("Home", BASE + "/"), (title(svc) + " cost", f"{BASE}/{svc}/")]
        if st: items.append((title(st), f"{BASE}/{svc}/{st}/"))
        ld = {"@context": "https://schema.org", "@type": "BreadcrumbList",
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": a, "item": b} for i, (a, b) in enumerate(items)]}
        tag = '<script type="application/ld+json">' + json.dumps(ld) + "</script>"
        open(f, "w", encoding="utf-8").write(h.replace("</head>", tag + "</head>", 1))
        n += 1
print("pages updated:", n)
