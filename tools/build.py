"""Applies a translation to YOUR ORIGINAL copy of the game, without changing that copy.

usage: python build.py "C:/.../The Warlock of Firetop Mountain" ../translations/pt-BR [output_folder]

The translated files go to output_folder/, with the same structure as the game.
"""
import difflib, os, subprocess, sys
from common import *

here = os.path.dirname(os.path.abspath(__file__))
game, translation = Game(sys.argv[1]), sys.argv[2]
output = sys.argv[3] if len(sys.argv) > 3 else "output"
L = {n: read_table(os.path.join(translation, n + ".txt")) for n in ("book", "meta", "config", "interface", "names")}
NM, UI = L["names"], L["interface"]
os.makedirs(os.path.join(output, "Documents"), exist_ok=True)
os.makedirs(os.path.join(output, DATA, "Managed"), exist_ok=True)

# ---- book
original = open(os.path.join(game.folder, BOOK), encoding="utf-8-sig").read()
b = read_json(original)
assert write_json(b) == original, "unexpected book format (already translated by another tool?)"
T, missing, n = {}, [], 0
seen = set()
for _, r, k in book_texts(b):
    s = r[k]
    if visible(s) and s not in seen:
        seen.add(s)
        v = L["book"].get(str(n))
        n += 1
        if v:
            T[s] = s[:len(s) - len(s.lstrip())] + v.strip() + s[len(s.rstrip()):]
        else:
            missing.append(s)
print(f"book: {len(T)} of {n} passages translated")


def apply(b, extra=None, meta=None):
    for _, r, k in book_texts(b):
        s = r[k]
        r[k] = T.get(s) or (extra or {}).get(s) or s
    for k, v in b.items():
        if k.startswith("section"):
            for e in v:
                val = e.get("value")
                if isinstance(val, dict) and isinstance(val.get("enemies"), list):
                    for en in val["enemies"]:
                        if en.get("name") in NM:
                            en["name"] = NM[en["name"]]
    for k, v in L["config"].items():
        if k in b["engineConfig"]:
            b["engineConfig"][k] = v
    M = {} if meta is None else meta
    for i, x in enumerate(b["meta"]):
        if meta is not None and x.get("type") in ("hidden", "persistent"):
            continue
        for f in META_FIELDS:
            if meta is None:
                v = L["meta"].get(f"{i}.{f}")
                if v:
                    M[(f, x[f])] = v
                    x[f] = v
            elif (f, x.get(f)) in M:
                x[f] = M[(f, x[f])]
        if "monologues" in x:
            for j, s in enumerate(x["monologues"]):
                v = L["meta"].get(f"{i}.m{j}") if meta is None else M.get(("m", s))
                if v:
                    M[("m", s)] = v
                    x["monologues"][j] = v
    return M


meta = apply(b)
with open(os.path.join(output, BOOK), "w", encoding="utf-8", newline="") as f:
    f.write(write_json(b))


def inner_book(text):
    """Older copy of the book inside the game; used if Documents does not exist."""
    c = read_json(text)
    extra, keys = {}, list(T)
    for _, r, k in book_texts(c):
        s = r[k]
        if visible(s) and s not in T and s not in extra and len(s) > 30:
            p = difflib.get_close_matches(s, keys, 1, 0.9)
            if p:
                extra[s] = T[p[0]]
    apply(c, extra, meta)
    return write_json(c)


# ---- assets
own = os.path.join(translation, "font_fit.json")  # list specific to the language, if there is one
FIT = {k: set(v) for k, v in json.load(open(own if os.path.exists(own) else os.path.join(here, "font_fit.json"))).items()}
for file in FILES:
    env = UnityPy.load(os.path.join(game.data, file))
    af, changed = env.objects[0].assets_file, 0
    for o, c, nodes in game.text_objects(env):
        if c == "TextAsset":
            d = o.read()
            if d.m_Name == INNER_BOOK:
                d.m_Script = inner_book(d.m_Script)
                d.save()
                changed += 1
            continue
        if c == "TextMesh":
            t = o.read_typetree()
            if t["m_Text"] in UI:
                t["m_Text"] = UI[t["m_Text"]]
                o.save_typetree(t)
                changed += 1
            continue
        raw = o.get_raw_data()
        t = o.read_typetree(nodes=nodes, check_read=True)
        n = 0
        if c == "GBChallengeData":
            targets = [(t, k) for k in ("header", "can_escape_message", "description")]
            targets += [(e, k) for e in t["enemies"] for k in ("name", "appear_message", "no_vulnerability_message")]
            targets += [(e, "pickup_message") for e in t["pickup_objects"]]
        else:
            targets = [(t, k) for k in CLASSES[c]]
        D = UI if c == "UnityEngine.UI.Text" else NM
        for r, k in targets:
            if D.get(r.get(k)):
                r[k] = D[r[k]]
                n += 1
        if c == "UnityEngine.UI.Text" and o.path_id in FIT.get(file, ()) and not t["m_FontData"]["m_BestFit"]:
            fd = t["m_FontData"]  # shrinks the font if the text does not fit
            fd["m_BestFit"], fd["m_MinSize"], fd["m_MaxSize"] = True, min(8, fd["m_FontSize"]), fd["m_FontSize"]
            n += 1
        if n:
            o.save_typetree(o.read_typetree(nodes=nodes), nodes=nodes)
            assert o.get_raw_data() == raw, f"{file}: object {o.path_id} does not save back identically"
            o.save_typetree(t, nodes=nodes)
            changed += 1
    with open(os.path.join(output, DATA, file), "wb") as f:
        f.write(af.save())
    print(f"{file}: {changed} objects changed")

# ---- code
subprocess.check_call(["dotnet", "run", "--project", os.path.join(here, "dll"), "--",
                       os.path.join(game.data, "Managed", "Assembly-CSharp.dll"),
                       os.path.join(output, DATA, "Managed", "Assembly-CSharp.dll"),
                       os.path.join(game.data, "Managed"),
                       os.path.join(translation, "code.txt"), os.path.join(translation, "words.txt")])
print("Done:", output)
