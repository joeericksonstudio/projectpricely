#!/usr/bin/env python3
# Add one state-specific cost FAQ (visible details + FAQPage JSON-LD) to every
# state page. No absolute price strings (protects gen_state.py price mapping).
import re, os, json

ROOT = '.'
changed, skipped = [], []

def pct_phrase(mult):
    pct = round((mult - 1) * 100)
    if pct > 0:
        return f"about {pct}% above the national average"
    if pct < 0:
        return f"about {abs(pct)}% below the national average"
    return "roughly in line with the national average"

for svc in sorted(os.listdir(ROOT)):
    if not (os.path.isdir(svc) and os.path.exists(f'{svc}/index.html')):
        continue
    for slug in sorted(os.listdir(svc)):
        p = f'{svc}/{slug}/index.html'
        if not os.path.exists(p):
            continue
        h = open(p).read()
        m = re.search(r'<h1[^>]*>(.*?)\s+cost in ([A-Za-z ]+) \((\d{4})\)</h1>', h)
        mm = re.search(r'"mult": ([0-9.]+)', h)
        if not m or not mm:
            skipped.append((p, 'no h1/mult'))
            continue
        service = m.group(1)
        service_l = service.lower().replace('hvac', 'HVAC')
        UNCOUNT = {'insulation', 'landscaping', 'pressure washing', 'exterior painting', 'interior painting'}
        if service_l in UNCOUNT:
            art = ''
        elif service_l[0] in 'aeiou' or service_l.startswith('HVAC'):
            art = 'an '
        else:
            art = 'a '
        state = m.group(2).strip()
        mult = float(mm.group(1))
        q = f"How much does {art}{service_l} cost in {state}?"
        if q in h:
            skipped.append((p, 'already added'))
            continue
        a = (f"In {state}, {service_l} prices typically run {pct_phrase(mult)}. "
             f"Local labor rates are the biggest driver of that difference; material "
             f"costs vary much less from state to state. The calculator at the top of "
             f"this page is already set to current {state} pricing.")
        block = f'<details><summary>{q}</summary><p>{a}</p></details>'
        if h.count('</details></section>') != 1:
            skipped.append((p, 'faq anchor ambiguous'))
            continue
        h = h.replace('</details></section>', '</details>' + block + '</section>')
        # JSON-LD FAQPage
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
