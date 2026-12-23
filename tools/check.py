"""Checks a translation before building it.

usage: python check.py original ../translations/fr
("original" is the folder created by extract.py)
"""
import re, sys, os
from collections import Counter
from common import read_table

orig, translation = sys.argv[1:3]
errors = 0
marks = lambda s: Counter(re.findall(r"<[^>]*>", s)) + Counter({"\\n": s.count("\n")})
for name in ("book", "meta", "config", "interface", "names"):
    o, t = read_table(f"{orig}/{name}.txt"), read_table(f"{translation}/{name}.txt") if os.path.exists(f"{translation}/{name}.txt") else {}
    missing = [k for k in o if not t.get(k)]
    for k, v in t.items():
        if k not in o:
            print(f"{name}: unknown key: {k[:60]!r}"); errors += 1
        elif v:
            source = o[k] or k
            if marks(source) != marks(v):
                print(f"{name}|{k[:40]}: tags or line breaks differ"); errors += 1
    print(f"{name}: {len(o) - len(missing)} of {len(o)} lines translated")
print("errors:", errors)
sys.exit(1 if errors else 0)
