#!/usr/bin/env python3
# Add a permit-related FAQ (visible details + FAQPage JSON-LD) to every service
# page (national + states). Answers are per-service, no price strings.
import re, os, json, glob

QA = {
 'bathroom-remodel': ("Do I need a permit to remodel a bathroom?",
  "Usually yes if you are moving plumbing or electrical or changing the layout; like-for-like cosmetic updates (new vanity, tile, paint) typically do not need one. The contractor usually pulls the permit - confirm with your local building department."),
 'deck-installation': ("Do I need a permit to build a deck?",
  "Most jurisdictions require a permit for any attached deck or one above a modest height (often 30 inches); small freestanding platforms are sometimes exempt. Footing depth and railing codes are inspected, so check with your local building department before building."),
 'exterior-painting': ("Do I need a permit for exterior painting?",
  "Painting alone almost never needs a permit. The exception is lead-safe rules: in homes built before 1978, contractors must be EPA RRP-certified for prep work that disturbs old paint."),
 'fence-installation': ("Do I need a permit to install a fence?",
  "Often yes. Many cities require a fence permit and regulate height (commonly around 4 feet in front yards and 6 feet in back) plus setbacks from property lines. If the line is unclear, a survey may be needed - check your local zoning office."),
 'flooring-installation': ("Do I need a permit to replace flooring?",
  "No - replacement flooring is considered cosmetic. Condo and HOA buildings may require approved underlayment for sound ratings, so check association rules if you are in one."),
 'garage-door-replacement': ("Do I need a permit to replace a garage door?",
  "A like-for-like replacement usually needs no permit; new openings or structural changes do. Wind-load-rated doors are required in hurricane-prone coastal areas, so check local code if that applies to you."),
 'gutter-installation': ("Do I need a permit for gutter installation?",
  "Gutters generally do not require a permit. If the project ties into storm drains or changes site drainage, local rules may apply - check with your municipality."),
 'hvac-replacement': ("Do I need a permit to replace an HVAC system?",
  "Yes, almost everywhere: HVAC replacement requires a mechanical permit, and the electrical work may need its own. Reputable contractors include permitting in the quote, and an unpermitted install can complicate insurance claims and resale."),
 'insulation': ("Do I need a permit to add insulation?",
  "Retrofit insulation typically needs no permit, though the work is expected to meet current energy-code R-values in most states. Utility rebate programs often require pre-approval before work starts, so apply before you book."),
 'interior-painting': ("Do I need a permit for interior painting?",
  "No - interior painting is cosmetic work. Homes built before 1978 fall under EPA lead-safe (RRP) rules if old paint will be disturbed."),
 'kitchen-remodel': ("Do I need a permit to remodel a kitchen?",
  "Yes for most full remodels: moving plumbing, adding circuits, or changing walls triggers plumbing, electrical, and building permits. Cabinet and countertop swaps in the same layout usually do not. Your contractor should pull them - verify with your building department."),
 'landscaping': ("Do I need a permit for landscaping work?",
  "Most planting and lawn work needs no permit, but retaining walls above roughly 4 feet, major grading, drainage changes, and tree removal are regulated in many areas. Check local rules before any earthwork."),
 'pressure-washing': ("Do I need a permit for pressure washing?",
  "No permit is required. Some municipalities restrict wash-water runoff into storm drains, so a professional should reclaim water or direct it to landscaping."),
 'roof-replacement': ("Do I need a permit to replace a roof?",
  "Yes - reroofing requires a building permit in nearly all jurisdictions, and many limit a roof to two shingle layers before tear-off is mandatory. Ice-barrier and underlayment rules are set by local code; your roofer typically pulls the permit."),
 'water-heater-installation': ("Do I need a permit to replace a water heater?",
  "Yes in most jurisdictions: replacement needs a plumbing permit (plus a gas or electrical permit where applicable), and some states require expansion tanks or seismic strapping. The installer usually handles the paperwork."),
 'window-replacement': ("Do I need a permit to replace windows?",
  "Replacement windows in existing openings usually need a simple permit or none at all depending on the city; new or enlarged openings always require one. Bedroom windows must meet egress rules."),
}

changed, skipped = [], []
for svc, (q, a) in QA.items():
    for p in sorted(glob.glob(f'{svc}/index.html') + glob.glob(f'{svc}/*/index.html')):
        h = open(p).read()
        if f'<summary>{q}</summary>' in h:
            skipped.append((p, 'present'))
            continue
        block = f'<details><summary>{q}</summary><p>{a}</p></details>'
        if h.count('</details></section>') != 1:
            skipped.append((p, 'faq anchor ambiguous'))
            continue
        h = h.replace('</details></section>', '</details>' + block + '</section>')
        lm = re.search(r'(<script type="application/ld\+json">)(\{"@context": [^{]*"FAQPage".*?\})(</script>)', h, re.S)
        if not lm:
            skipped.append((p, 'no faq jsonld'))
            continue
        data = json.loads(lm.group(2))
        data['mainEntity'].append({"@type": "Question", "name": q,
                                   "acceptedAnswer": {"@type": "Answer", "text": a}})
        h = h[:lm.start(2)] + json.dumps(data) + h[lm.end(2):]
        open(p, 'w').write(h)
        changed.append(p)

print(f'changed: {len(changed)}  skipped: {len(skipped)}')
for p, why in skipped[:10]:
    print('SKIP', p, why)
