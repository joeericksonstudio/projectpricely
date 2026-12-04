#!/usr/bin/env python3
"""Insert a 'Related cost guides' section (cross-service internal links) into every
service page (national + state). Idempotent: skips pages that already have it.
Anchor: immediately before <section class="srcs">. No price strings touched."""
import os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))

RELATED = {
    "kitchen-remodel": ["bathroom-remodel", "flooring-installation", "interior-painting", "window-replacement"],
    "bathroom-remodel": ["kitchen-remodel", "flooring-installation", "water-heater-installation", "interior-painting"],
    "roof-replacement": ["gutter-installation", "insulation", "exterior-painting", "window-replacement"],
    "deck-installation": ["fence-installation", "landscaping", "pressure-washing", "exterior-painting"],
    "fence-installation": ["deck-installation", "landscaping", "pressure-washing", "garage-door-replacement"],
    "hvac-replacement": ["insulation", "water-heater-installation", "window-replacement", "roof-replacement"],
    "window-replacement": ["insulation", "exterior-painting", "hvac-replacement", "roof-replacement"],
    "flooring-installation": ["interior-painting", "kitchen-remodel", "bathroom-remodel", "insulation"],
    "interior-painting": ["flooring-installation", "kitchen-remodel", "bathroom-remodel", "pressure-washing"],
    "exterior-painting": ["pressure-washing", "roof-replacement", "window-replacement", "deck-installation"],
    "landscaping": ["fence-installation", "deck-installation", "pressure-washing", "gutter-installation"],
    "pressure-washing": ["exterior-painting", "deck-installation", "gutter-installation", "landscaping"],
    "gutter-installation": ["roof-replacement", "pressure-washing", "exterior-painting", "landscaping"],
    "insulation": ["hvac-replacement", "window-replacement", "roof-replacement", "flooring-installation"],
    "garage-door-replacement": ["fence-installation", "exterior-painting", "roof-replacement", "pressure-washing"],
    "water-heater-installation": ["hvac-replacement", "bathroom-remodel", "kitchen-remodel", "insulation"],
}

def title(s):
    return " ".join(w.capitalize() for w in s.split("-"))

changed = 0
for svc, rels in RELATED.items():
    block = '<section class="rel"><h2>Related cost guides</h2><p>' + " &middot; ".join(
        f'<a href="/{r}/" style="color:var(--acc)">{title(r)} cost</a>' for r in rels) + "</p></section>"
    svc_dir = os.path.join(ROOT, svc)
    if not os.path.isdir(svc_dir):
        print("missing service dir:", svc); continue
    targets = [os.path.join(svc_dir, "index.html")]
    for st in sorted(os.listdir(svc_dir)):
        p = os.path.join(svc_dir, st, "index.html")
        if os.path.isdir(os.path.join(svc_dir, st)) and os.path.exists(p):
            targets.append(p)
    for p in targets:
        h = open(p, encoding="utf-8").read()
        if 'class="rel"' in h:
            continue
        anchor = '<section class="srcs">'
        if anchor not in h:
            print("NO ANCHOR:", p); continue
        h = h.replace(anchor, block + anchor, 1)
        open(p, "w", encoding="utf-8").write(h)
        changed += 1
print("pages updated:", changed)
