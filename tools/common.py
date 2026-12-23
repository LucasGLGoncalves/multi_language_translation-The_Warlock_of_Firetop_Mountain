"""Functions shared by extract.py and build.py."""
import json, os, re, struct, sys, glob
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

DATA = "The Warlock of Firetop Mountain_Data"
BOOK = "Documents/paxau.warlockoffiretopmountain03_external.txt"
INNER_BOOK = "paxau.warlockoffiretopmountain"
FILES = ["level1", "level2", "level3", "level4", "level5", "level6", "level8", "level27",
            "resources.assets", "sharedassets2.assets", "sharedassets3.assets"]
META_FIELDS = ("name", "desc", "description", "positiveHeader", "negativeHeader")
# class -> text fields shown on screen
CLASSES = {
    "UnityEngine.UI.Text": ("m_Text",), "GBAction": ("display_name",),
    "OrianaRewriteOwnSkill": ("display_name",), "MiniatureLocation": ("mmMap_locName",),
    "SelectMiniatureGroup": ("group_name",), "BestiaryGroup": ("group_name",),
    "MapMiniature": ("miniature_name", "hero_name"), "GBChallengeData": (),
}
esc = lambda s: s.replace("\r", "\\r").replace("\n", "\\n")
unesc = lambda s: s.replace("\\n", "\n").replace("\\r", "\r")


def read_table(path):
    """Reads a file with one 'key|text' per line."""
    d = {}
    for n, l in enumerate(open(path, encoding="utf-8"), 1):
        l = l.rstrip("\n")
        if not l or l.startswith("##"):
            continue
        if "|" not in l:
            sys.exit(f"{path}:{n}: line without '|': {l[:60]}")
        k, v = l.split("|", 1)
        d[unesc(k)] = unesc(v)
    return d


def read_json(text):
    return json.loads(text, strict=False)


def write_json(b):
    return json.dumps(b, ensure_ascii=False, separators=(",", ":"))


def book_texts(b):
    """Yields (section, container, key) for each visible text in the book, in order."""
    for k, v in b.items():
        if not k.startswith("section"):
            continue
        for e in v:
            t, val = e.get("type"), e.get("value")
            if t in ("text", "mapText", "mapLinkText"):
                yield k, e, "value"
            elif isinstance(val, dict):
                for f in ("link", "description", "title"):
                    if isinstance(val.get(f), str) and "gogogo" not in val[f].lower():
                        yield k, val, f


def visible(s):
    return isinstance(s, str) and re.search("[A-Za-z]", s) is not None


class Game:
    def __init__(self, folder):
        self.folder = folder
        self.data = os.path.join(folder, DATA)
        if not os.path.isdir(self.data):
            sys.exit("Invalid game folder: " + folder)
        self._scripts = {}
        self._gen = None

    @property
    def generator(self):
        if self._gen is None:
            self._gen = TypeTreeGenerator("5.5.2f1", "AssetStudio")
            name = os.path.basename
            dlls = sorted(glob.glob(os.path.join(self.data, "Managed", "*.dll")),
                          key=lambda p: (name(p) != "mscorlib.dll", not name(p).startswith("System"),
                                         not name(p).startswith("Unity"), p))
            for d in dlls:
                self._gen.load_dll(open(d, "rb").read())
        return self._gen

    def _map(self, name):
        name = os.path.basename(name)
        if name not in self._scripts:
            m, p = {}, os.path.join(self.data, name)
            if os.path.exists(p):
                for o in UnityPy.load(p).objects:
                    if o.type.name == "MonoScript":
                        d = o.read()
                        m[o.path_id] = (d.m_AssemblyName,
                                        (d.m_Namespace + "." if d.m_Namespace else "") + d.m_ClassName)
            self._scripts[name] = m
        return self._scripts[name]

    def class_of(self, o):
        fid, pid = struct.unpack_from("<iq", o.get_raw_data(), 16)
        f = o.assets_file
        return self._map(f.name if fid == 0 else f.externals[fid - 1].path).get(pid)

    def text_objects(self, env):
        """(object, class, nodes) of each component that holds text."""
        for o in list(env.objects):
            if o.type.name == "MonoBehaviour":
                s = self.class_of(o)
                if s and s[1] in CLASSES:
                    yield o, s[1], self.generator.get_nodes_up(*s)
            elif o.type.name in ("TextMesh", "TextAsset"):
                yield o, o.type.name, None
