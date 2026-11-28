"""Dane do kafelków znaków chińskich: każdy składnik w innym kolorze, część fonetyczna zawsze na czerwono.

Źródło: Make Me a Hanzi (github.com/skishore/makemeahanzi): dictionary.txt (rozkład, etymologia,
część fonetyczna) i graphics.txt (kreski SVG z przypisaniem do składników). Licencja danych: LGPL / Arphic PL.
Pliki źródłowe (ok. 33 MB) nie są w repozytorium; skrypt pobiera je do langs/.mmah/, jeśli ich brak.

Uruchom: python3 langs/hanzi_tiles.py   →   langs/hz.json  (build.py kopiuje go do docs/py/hz.json)
Znaki brane są z kursów han i hanzi_hero (z SV_SRC/courses albo z docs/py/*.zip).

Format hz.json: {znak: [kreski, składniki, przypisanie]}
  kreski       lista ścieżek SVG (układ 1024×1024, oś Y odwrócona: transform scale(1,-1) translate(0,-900))
  składniki    lista [zapis, rola, pinyin, znaczenie_pl, znaczenie_en]; rola: "p" fonetyczna, "s" znaczeniowa, "" inna
  przypisanie  napis: dla każdej kreski indeks składnika (0-9) albo "-"
"""
import json, os, re, sys, zipfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CACHE = os.path.join(HERE, ".mmah")
URL = "https://raw.githubusercontent.com/skishore/makemeahanzi/master/"
COURSES = ("han", "hanzi_hero")
BIN = set("⿰⿱⿴⿵⿶⿷⿸⿹⿺⿻")
TRI = set("⿲⿳")


def src(name):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name)
    if not os.path.exists(p):
        print("pobieram", name)
        urllib.request.urlretrieve(URL + name, p)
    return p


def course_texts():
    """Treść kursów: najpierw katalog źródłowy, w razie braku zipy z docs/py."""
    base = os.path.join(os.environ.get("SV_SRC", "/home/claude/svietovit"), "courses")
    out = {}
    for cid in COURSES:
        d = os.path.join(base, cid)
        if os.path.isdir(d):
            out[cid] = [open(os.path.join(d, f), encoding="utf-8").read() for f in os.listdir(d) if f.startswith("content")]
        else:
            with zipfile.ZipFile(os.path.join(ROOT, "docs", "py", cid + ".zip")) as z:
                out[cid] = [z.read(n).decode("utf-8") for n in z.namelist() if os.path.basename(n).startswith("content")]
    return out


def is_han(c):
    return "㐀" <= c <= "鿿" or "\U00020000" <= c <= "\U0002ffff"


def parse(ids):
    """Rozkład IDS → drzewo: liść to znak, węzeł to (operator, [dzieci])."""
    pos = 0

    def node():
        nonlocal pos
        c = ids[pos]; pos += 1
        if c in BIN or c in TRI:
            return (c, [node() for _ in range(3 if c in TRI else 2)])
        return c
    try:
        t = node()
        return t if pos == len(ids) else None
    except IndexError:
        return None


def leaves(t):
    return [t] if isinstance(t, str) else [x for k in t[1] for x in leaves(k)]


def pl_meanings(texts):
    """Polskie znaczenia znaków i składników z kursu han (litery i słowa jednoznakowe)."""
    out = {}
    for s in texts.get("han", []):
        for m in re.finditer(r"\('([^'])', '([^']*)'", s):
            out.setdefault(m.group(1), re.sub(r"\s*\(klucz[^)]*\)", "", m.group(2)))
    return out


def short_en(d):
    d = (d or "").split(";")[0].split(",")[0].strip()
    return d[:28]


def build():
    texts = course_texts()
    chars = sorted({c for v in texts.values() for s in v for c in s if is_han(c)})
    D = {}
    for l in open(src("dictionary.txt"), encoding="utf-8"):
        d = json.loads(l); D[d["character"]] = d
    G = {}
    need = set(chars)
    for l in open(src("graphics.txt"), encoding="utf-8"):
        d = json.loads(l)
        if d["character"] in need:
            G[d["character"]] = d["strokes"]
    PL = pl_meanings(texts)
    out, stats = {}, {"znaki": 0, "z_fonetyczna": 0, "fonetyczna_nieznaleziona": 0}
    for ch in chars:
        d, strokes = D.get(ch), G.get(ch)
        if not d or not strokes:
            continue
        tree = parse(d.get("decomposition", ""))
        ety = d.get("etymology") or {}
        phon = ety.get("phonetic") if ety.get("type") == "pictophonetic" else None
        sem = ety.get("semantic") if ety.get("type") == "pictophonetic" else None
        # składniki: dzieci korzenia; węzeł rozwijamy, gdy fonetyczna lub znaczeniowa leży głębiej
        comps = []   # (ścieżka, poddrzewo)

        def walk(path, t):
            if isinstance(t, str):
                comps.append((path, t)); return
            for i, k in enumerate(t[1]):
                kp = path + [i]
                if not isinstance(k, str) and ((phon and phon in leaves(k)) or (sem and sem in leaves(k))):
                    walk(kp, k)
                else:
                    comps.append((kp, k))
        if tree is not None and not isinstance(tree, str):
            walk([], tree)
        if ety.get("type") == "pictographic":   # piktogram: rozkład czysto graficzny, bez kafelków
            comps = []
        if len(comps) < 2 or len(comps) > 10:
            comps = []
        matches = d.get("matches") or []
        assign = ""
        for m in matches:
            k = "-"
            if m is not None and comps:
                for i, (p, _) in enumerate(comps):
                    if m[:len(p)] == p:
                        k = str(i); break
            assign += k
        if comps and set(assign) <= {"-"}:
            comps = []
        cl = []
        for p, t in comps:
            g = t if isinstance(t, str) else "".join(x for x in leaves(t) if x != "？")
            role = "p" if phon and g == phon else ("s" if sem and g == sem else "")
            dd = D.get(g, {}) if len(g) == 1 else {}
            py = (dd.get("pinyin") or [""])[0] if dd else ""
            cl.append([g if g != "？" else "", role, py, PL.get(g, ""), short_en(dd.get("definition")) if dd else ""])
        if not cl:
            assign = ""
        stats["znaki"] += 1
        if phon:
            if any(c[1] == "p" for c in cl):
                stats["z_fonetyczna"] += 1
            else:
                stats["fonetyczna_nieznaleziona"] += 1
        paths = [re.sub(r" ?([MQLCZ]) ", r"\1", s) for s in strokes]
        out[ch] = [paths, cl, assign]
    p = os.path.join(HERE, "hz.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(stats, "→", p, round(os.path.getsize(p) / 1e6, 2), "MB")


if __name__ == "__main__":
    build()
