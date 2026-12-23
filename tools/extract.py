"""Extracts the English text from YOUR copy of the game.

usage: python extract.py "C:/.../The Warlock of Firetop Mountain" [output_folder]

Creates output_folder/ with book, meta, config, interface and names. Do not publish
those files: they contain the original text of the game.
"""
import os, sys
from common import *

game = Game(sys.argv[1])
output = sys.argv[2] if len(sys.argv) > 2 else "original"
os.makedirs(output, exist_ok=True)


def write(name, lines):
    with open(os.path.join(output, name), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{name}: {len(lines)} lines")


b = read_json(open(os.path.join(game.folder, BOOK), encoding="utf-8-sig").read())
seen, lines = {}, []
for section, r, k in book_texts(b):
    s = r[k]
    if visible(s) and s not in seen:
        seen[s] = len(seen)
        lines.append(f"{seen[s]}|{esc(s)}")
write("book.txt", lines)

lines = []
for i, x in enumerate(b["meta"]):
    if x["type"] in ("hidden", "persistent") and "negativeHeader" not in x:
        continue
    for f in META_FIELDS:
        if visible(x.get(f)):
            lines.append(f"{i}.{f}|{esc(x[f])}")
    for j, s in enumerate(x.get("monologues", [])):
        lines.append(f"{i}.m{j}|{esc(s)}")
write("meta.txt", lines)
write("config.txt", [f"{k}|{esc(v)}" for k, v in b["engineConfig"].items() if visible(v)])

ui, names = {}, {}
for file in FILES:
    env = UnityPy.load(os.path.join(game.data, file))
    for o, c, nodes in game.text_objects(env):
        if c == "TextAsset":
            continue
        if c == "TextMesh":
            ui[o.read_typetree()["m_Text"]] = 1
            continue
        t = o.read_typetree(nodes=nodes)
        if c == "UnityEngine.UI.Text":
            ui[t["m_Text"]] = 1
        elif c == "GBChallengeData":
            for k in ("header", "can_escape_message", "description"):
                names[t.get(k)] = 1
            for e in t["enemies"]:
                for k in ("name", "appear_message", "no_vulnerability_message"):
                    names[e.get(k)] = 1
            for e in t["pickup_objects"]:
                names[e.get("pickup_message")] = 1
        else:
            for k in CLASSES[c]:
                names[t.get(k)] = 1
for k, v in b.items():
    if k.startswith("section"):
        for e in v:
            val = e.get("value")
            if isinstance(val, dict) and isinstance(val.get("enemies"), list):
                for en in val["enemies"]:
                    names[en.get("name")] = 1
write("interface.txt", [f"{esc(s)}|" for s in ui if visible(s)])
write("names.txt", [f"{esc(s)}|" for s in names if visible(s)])
