"""Kurs 汉字: działy tematyczne (Ludzie, Ciało, Jedzenie…) uczą samych znaków, nie słów. Działy HSK zostają ze słowami.

Skrypt bierze z kursu han (SV_SRC/courses/han albo docs/py/han.zip) słowa działów tematycznych (v01–v24 i z10),
wyciąga z nich znaki w kolejności pierwszego pojawienia się, pomija znaki uczone już w z1–z9 i układa je w działy
po ok. 10 znaków. Każdy znak dostaje znaczenie (z kursu, a gdy go brak, z han_znaki_pl.py) i przykład słowa z tematu.

Uruchom: python3 langs/han_znaki.py  →  langs/han_znaki.json  (build.py kopiuje do docs/py/; bridge.py przebudowuje kurs)
Format: {"replace": [id działów do usunięcia], "units": [{"id", "title", "icon", "words": [[znak, znaczenie, przykład, jego znaczenie, uwaga]]}],
         "pinyin": {znak: pinyin cyfrowy}}
"""
import json, os, re, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from han_znaki_pl import GLOSS, PY   # noqa: E402

TONE = {c: (b, n) for b, s in {"a": "āáǎà", "e": "ēéěè", "i": "īíǐì", "o": "ōóǒò", "u": "ūúǔù", "ü": "ǖǘǚǜ"}.items() for n, c in enumerate(s, 1)}


def numbered(p):
    t = 5
    out = ""
    for c in p:
        if c in TONE:
            b, t = TONE[c]; out += b
        else:
            out += c
    return out.replace("ü", "v") + str(t) if out else ""


def load():
    base = os.path.join(os.environ.get("SV_SRC", "/home/claude/svietovit"), "courses", "han")
    files = {}
    if os.path.isdir(base):
        for f in ("content.py", "pinyin_data.py"):
            files[f] = open(os.path.join(base, f), encoding="utf-8").read()
    else:
        with zipfile.ZipFile(os.path.join(os.path.dirname(HERE), "docs", "py", "han.zip")) as z:
            for f in ("content.py", "pinyin_data.py"):
                files[f] = z.read("courses/han/" + f).decode("utf-8")
    C, P = {}, {}
    exec(files["content.py"], C); exec(files["pinyin_data.py"], P)
    return C["UNITS"], P["PINYIN"]


def theme_of(u):
    t = u["title"]
    return re.sub(r"\s+\d+$", "", t)


def is_thematic(u):
    m = re.fullmatch(r"v(\d\d)[a-z]", u["id"])
    return u["id"] == "z10" or (m and 1 <= int(m.group(1)) <= 24)


def build():
    units, PINYIN = load()
    mm = {}
    for l in open(os.path.join(HERE, ".mmah", "dictionary.txt"), encoding="utf-8"):
        d = json.loads(l); mm[d["character"]] = (d.get("pinyin") or [""])[0]
    known = {}      # znak → znaczenie z kursu (pojedyncze słowa i litery)
    for u in units:
        for w in u.get("words", []):
            if len(w[0]) == 1:
                known.setdefault(w[0], (w[1], w[3]))
    early = {w[0] for u in units if re.fullmatch(r"z[1-9]", u["id"]) for w in u.get("words", [])}
    themes, order, seen = {}, [], set(early)
    for u in units:
        if not is_thematic(u):
            continue
        th = "Słowa ze znanych znaków" if u["id"] == "z10" else theme_of(u)
        if th not in themes:
            themes[th] = []; order.append(th)
        for w in u.get("words", []):
            for c in w[0]:
                if not ("一" <= c <= "鿿") or c in seen:
                    continue
                seen.add(c)
                mean, hook = known.get(c, (GLOSS.get(c), None))
                if not mean:
                    print("brak znaczenia:", c); continue
                ex, exm = (w[0], w[1]) if len(w[0]) > 1 else ("", "")
                themes[th].append([c, mean, ex, exm, hook or ""])
    out_units = []
    for k, th in enumerate(order):
        cs = themes[th]
        if not cs:
            continue
        chunks = [cs[i:i + 10] for i in range(0, len(cs), 10)]
        if len(chunks) > 1 and len(chunks[-1]) < 4:
            chunks[-2] += chunks.pop()
        for j, ch in enumerate(chunks):
            title = th if len(chunks) == 1 else "%s %d" % (th, j + 1)
            if th == "Słowa ze znanych znaków":
                title = "Znaki ze złożeń" + ("" if len(chunks) == 1 else " %d" % (j + 1))
            out_units.append({"id": "c%02d%s" % (k + 1, "abcdefghijklmnopqrstuvwxyz"[j]), "title": title,
                              "icon": ch[0][0], "words": ch})
    pinyin = {}
    for u in out_units:
        for w in u["words"]:
            c = w[0]
            if c in PY:
                pinyin[c] = PY[c]
            elif c not in PINYIN and mm.get(c):
                pinyin[c] = numbered(mm[c])
    data = {"replace": [u["id"] for u in units if is_thematic(u)], "units": out_units, "pinyin": pinyin}
    p = os.path.join(HERE, "han_znaki.json")
    json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(out_units), "działów,", sum(len(u["words"]) for u in out_units), "znaków,", len(pinyin), "nowych pinyinów →", p)


if __name__ == "__main__":
    build()
