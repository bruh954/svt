"""Dane do kafelków znaków chińskich i kanji: każdy składnik w innym kolorze, część fonetyczna (tylko chiński) na czerwono.

Źródło: Make Me a Hanzi (github.com/skishore/makemeahanzi): dictionary.txt (rozkład, etymologia,
część fonetyczna) i graphics.txt (kreski SVG z przypisaniem do składników). Licencja danych: LGPL / Arphic PL.
Pliki źródłowe (ok. 33 MB) nie są w repozytorium; skrypt pobiera je do langs/.mmah/, jeśli ich brak.

Uruchom: python3 langs/hanzi_tiles.py   →   langs/hz.json i langs/kanji.json  (build.py kopiuje je do docs/py/)
hz.json: znaki z kursów han i hanzi_hero; kanji.json: kanji z kursów kana i nihon (z SV_SRC/courses albo z docs/py/*.zip).

Kanji: animCJK (github.com/parsimonhi/animCJK, dictionaryJa.txt + graphicsJa.txt; licencja LGPL / Arphic PL).
Pole „acjk” podaje składniki w kolejności kresek z liczbą kresek każdego. Bez części fonetycznej i bez czytań:
w japońskim wskazówka wymowy ze składnika zwykle nie działa.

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
URL_JA = "https://raw.githubusercontent.com/parsimonhi/animCJK/master/"
BIN = set("⿰⿱⿴⿵⿶⿷⿸⿹⿺⿻")
TRI = set("⿲⿳")


def src(name, url=URL):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, name)
    if not os.path.exists(p):
        print("pobieram", name)
        urllib.request.urlretrieve(url + name, p)
    return p


def course_texts(courses):
    """Treść kursów: najpierw katalog źródłowy, w razie braku zipy z docs/py."""
    base = os.path.join(os.environ.get("SV_SRC", "/home/claude/svietovit"), "courses")
    out = {}
    for cid in courses:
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


def pl_meanings(texts, cid="han"):
    """Polskie znaczenia znaków i składników z kursu (litery i słowa jednoznakowe)."""
    out = {}
    for s in texts.get(cid, []):
        for m in re.finditer(r"\('([^'])', '([^']*)'", s):
            out.setdefault(m.group(1), re.sub(r"\s*\(klucz[^)]*\)", "", m.group(2)))
    return out


def short_en(d):
    d = (d or "").split(";")[0].split(",")[0].strip()
    return d[:28]


def build():
    texts = course_texts(("han", "hanzi_hero"))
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


def parse_acjk(a):
    r = _parse_acjk(a)
    if r is None and ("⿲" in a or "⿳" in a):   # animCJK bywa, że ⿲/⿳ ma tylko dwa składniki
        r = _parse_acjk(a.replace("⿲", "⿰").replace("⿳", "⿱"))
    return r


def _parse_acjk(a):
    """acjk animCJK → (składniki najwyższego poziomu, odcinki kresek [(indeks składnika, liczba kresek)] po kolei), albo None.
    Przykład: 国⿴囗.:2玉5囗.:1 → (['囗', '玉'], [(0, 2), (1, 5), (0, 1)])."""
    toks, i = [], 0
    while i < len(a):
        c = a[i]; i += 1
        if c in BIN or c in TRI:
            toks.append(("op", c)); continue
        if c in ".:~ab" or c.isdigit():
            return None   # znacznik bez znaku przed nim
        j = i
        while j < len(a) and a[j] in ".:~ab":
            j += 1
        k = j
        while k < len(a) and a[k].isdigit():
            k += 1
        toks.append(("ch", c, int(a[j:k]) if k > j else None)); i = k
    if not toks or toks[0][0] != "ch":
        return None
    radical_head = len(a) > 1 and a[1] == "."
    head = toks[0]
    pos = 1

    def node():
        nonlocal pos
        t = toks[pos]; pos += 1
        if t[0] == "op":
            return (None, [node() for _ in range(3 if t[1] in TRI else 2)])
        if t[2] is not None:
            return (t[1], t[2])
        return (t[1], [node()])     # nazwany składnik złożony: znak + jego rozkład

    def total(n):
        return n[1] if isinstance(n[1], int) else sum(total(k) for k in n[1])

    def label(n):
        if n[0]:
            return n[0]
        return "".join(label(k) for k in n[1])
    try:
        if pos >= len(toks) or toks[pos][0] != "op" or head[2] is not None or radical_head:
            return None   # znak prosty albo sam będący kluczem (piktogram): rozkład czysto graficzny
        root = node()
        labels = [label(k) for k in root[1]]
        seq = [(i, total(k)) for i, k in enumerate(root[1])]
        while pos < len(toks):        # dokończenie rozdzielonego składnika (np. dolna kreska 囗)
            n = node(); g = label(n)
            if g not in labels:
                return None
            seq.append((len(labels) - 1 - labels[::-1].index(g), total(n)))
        return labels, seq
    except (IndexError, TypeError):
        return None


def build_ja():
    texts = course_texts(("kana", "nihon", "han"))
    chars = sorted({c for k in ("kana", "nihon") for s in texts[k] for c in s if is_han(c)})
    D = {}
    for l in open(src("dictionaryJa.txt", URL_JA), encoding="utf-8"):
        d = json.loads(l); D[d["character"]] = d
    G, need = {}, set(chars)
    for l in open(src("graphicsJa.txt", URL_JA), encoding="utf-8"):
        d = json.loads(l)
        if d["character"] in need:
            G[d["character"]] = d["strokes"]
    PL = {}
    for cid in ("kana", "nihon", "han"):
        for k, v in pl_meanings(texts, cid).items():
            PL.setdefault(k, v)
    out, stats = {}, {"kanji": 0, "brak_danych": 0, "z_kafelkami": 0}
    for ch in chars:
        d, strokes = D.get(ch), G.get(ch)
        if not d or not strokes:
            stats["brak_danych"] += 1; continue
        stats["kanji"] += 1
        r = parse_acjk(d.get("acjk") or "")
        comps, assign = None, ""
        if r and 2 <= len(r[0]) <= 10 and sum(n for _, n in r[1]) == len(strokes):
            comps = r[0]
            assign = "".join(str(i) * n for i, n in r[1])
        cl = []
        if comps:
            for g in comps:
                dd = D.get(g, {}) if len(g) == 1 else {}
                shown = g if all("\u2e80" <= x <= "\u2fdf" or "\u3400" <= x <= "\u9fff" for x in g) else ""  # rzadkie znaki: font ich nie ma
                cl.append([shown, "", "", PL.get(g, ""), short_en(dd.get("definition")) if dd else ""])
            stats["z_kafelkami"] += 1
        paths = [re.sub(r"\s*([MQLCZ])\s*", r"\1", s) for s in strokes]
        out[ch] = [paths, cl, assign if cl else ""]
    p = os.path.join(HERE, "kanji.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(stats, "→", p, round(os.path.getsize(p) / 1e6, 2), "MB")


if __name__ == "__main__":
    build()
    build_ja()
