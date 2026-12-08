#!/usr/bin/env python3
# Fix unmapped national $ figures in "What drives the price" and
# "What to know before you get quotes" on state pages: multiply by the page's
# multiplier (base = national page values, in order). Only touches services
# whose state sections are still byte-identical to the national page.
# fmt matches gen_state.py: 2 decimals under 100, whole dollars with commas >= 100.
import re, glob, os

PRICE = re.compile(r'\$([0-9][0-9,.]*[0-9])')
SECS = ['What drives the price', 'What to know before you get quotes']

def fmt(v):
    return f"{v:.2f}" if v < 100 else f"{v:,.0f}"

def sect_span(h, name):
    m = re.search(r'(<h2>' + re.escape(name) + r'</h2>)(.*?)(</section>)', h, re.S)
    return m

changed, skipped = [], []
for nat_path in sorted(glob.glob('*/index.html')):
    svc = nat_path.split('/')[0]
    nat = open(nat_path).read()
    for state_path in sorted(glob.glob(f'{svc}/*/index.html')):
        h = open(state_path).read()
        mm = re.search(r'"mult": ([0-9.]+)', h)
        if not mm:
            skipped.append((state_path, 'no mult'))
            continue
        mult = float(mm.group(1))
        did = False
        for s in SECS:
            mn, ms = sect_span(nat, s), sect_span(h, s)
            if not mn or not ms:
                continue
            nat_inner, st_inner = mn.group(2), ms.group(2)
            if st_inner != nat_inner or '$' not in nat_inner:
                continue  # already mapped/different, or nothing to map
            vals = iter(float(v.replace(',', '')) for v in PRICE.findall(nat_inner))
            def rep(mo):
                return '$' + fmt(next(vals) * mult)
            new_inner = PRICE.sub(rep, st_inner)
            h = h[:ms.start(2)] + new_inner + h[ms.end(2):]
            did = True
        if did:
            open(state_path, 'w').write(h)
            changed.append(state_path)
        else:
            skipped.append((state_path, 'already mapped or no figures'))

print(f'changed: {len(changed)}  skipped: {len(skipped)}')
from collections import Counter
print(Counter(w for _, w in skipped))
