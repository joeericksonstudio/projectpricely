#!/usr/bin/env python3
# Append state cost context to generic FAQ answers (visible + FAQPage JSON-LD)
# on every state page. Only answers containing $ figures get the sentence.
# No new price strings (protects gen_state.py price mapping).
import re, os, json, glob

changed, skipped = [], []

def pct_phrase(mult):
    pct = round((mult - 1) * 100)
    if pct > 0:
        return f"about {pct}% higher than the national figures above"
    if pct < 0:
        return f"about {abs(pct)}% lower than the national figures above"
    return "roughly in line with the national figures above"

for p in sorted(glob.glob('*/*/index.html')):
    h = open(p).read()
    m = re.search(r'<h1[^>]*>.*? cost in ([A-Za-z ]+) \(\d{4}\)</h1>', h)
    mm = re.search(r'"mult": ([0-9.]+)', h)
    if not m or not mm:
        skipped.append((p, 'no h1/mult'))
        continue
    state = m.group(1).strip()
    phrase = pct_phrase(float(mm.group(1)))
    lm = re.search(r'(<script type="application/ld\+json">)(\{"@context": [^{]*"FAQPage".*?\})(</script>)', h, re.S)
    if not lm:
        skipped.append((p, 'no faq jsonld'))
        continue
    data = json.loads(lm.group(2))
    touched = False
    for ent in data['mainEntity'][:-1]:  # skip the state FAQ (last)
        ans = ent['acceptedAnswer']['text']
        if '$' in ans and 'national figures above' not in ans:
            ent['acceptedAnswer']['text'] = ans + f" In {state}, plan on {phrase}."
            touched = True
    if not touched:
        skipped.append((p, 'nothing to append'))
        continue
    # sync visible details blocks
    for ent in data['mainEntity']:
        q, a = ent['name'], ent['acceptedAnswer']['text']
        pat = re.compile(r'(<details><summary>' + re.escape(q) + r'</summary><p>).*?(</p></details>)', re.S)
        h2 = pat.sub(lambda mo: mo.group(1) + a + mo.group(2), h)
        if h2 == h and f'<summary>{q}</summary>' in h:
            pass  # will catch below
        h = h2
    # re-locate JSON-LD after details edits, then replace
    lm2 = re.search(r'(<script type="application/ld\+json">)(\{"@context": [^{]*"FAQPage".*?\})(</script>)', h, re.S)
    h = h[:lm2.start(2)] + json.dumps(data) + h[lm2.end(2):]
    open(p, 'w').write(h)
    changed.append(p)

print(f'changed: {len(changed)}  skipped: {len(skipped)}')
for p, why in skipped[:10]:
    print('SKIP', p, why)
