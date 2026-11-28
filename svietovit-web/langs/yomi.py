"""Dane do ćwiczeń z czytań kanji (kursy kana i nihon): sinoczytanie (on'yomi), japoczytanie (kun'yomi),
czytanie całego słowa (jukujikun).

Źródła:
  - słowa i ich czytania: kursy kana i nihon (UNITS[...]['words'], READINGS),
  - podział czytania na znaki: JmdictFurigana (github.com/Doublevil/JmdictFurigana, licencja CC BY-SA, jak JMdict),
  - listy czytań on/kun każdego znaku: animCJK dictionaryJa.txt (LGPL).
Pliki źródłowe leżą w langs/.mmah/ (pobierane, jeśli ich brak; nie są w repozytorium).

Uruchom: python3 langs/yomi.py  →  langs/yomi_ja.json  (build.py kopiuje go do docs/py/yomi_ja.json)

Format: {"words": [{"w": zapis, "r": czytanie, "m": znaczenie PL, "e": znaczenie EN, "c": kurs, "s": [[tekst, czytanie, rodzaj, zmiana, forma_bazowa]]}],
         "kanji": {znak: [[on (hiragana)], [kun]]}}
  rodzaj: "on" sinoczytanie, "kun" japoczytanie, "juku" całe słowo, "kana" zwykła kana, "?" niepewne
  zmiana: "" albo "rendaku" (udźwięcznienie: か→が), "handaku" (h→p: ひゃく→ぴゃく), "sokuon" (skrócenie do っ)
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from hanzi_tiles import src, URL_JA, is_han   # noqa: E402

FURI_URL = "https://github.com/Doublevil/JmdictFurigana/releases/latest/download/"
UNVOICE = dict(zip("がぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ", "かきくけこさしすせそたちつてとはひふへほはひふへほ"))


def hira(s):
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)


def variants(r):
    """Odczyt bazowy, który mógł dać zapis r: (bazowy, zmiana)."""
    out = [(r, "")]
    if r and r[0] in UNVOICE:
        out.append((UNVOICE[r[0]] + r[1:], "handaku" if r[0] in "ぱぴぷぺぽ" else "rendaku"))
    if r.endswith("っ"):
        for k in "つくちき":
            out.append((r[:-1] + k, "sokuon"))
    return out


def classify(ch, r, K):
    """Rodzaj czytania r znaku ch. Dokładne dopasowanie wygrywa z przedrostkiem kun (kun bywa z okurigana)."""
    on, kun = K.get(ch, ([], []))
    oe, ke, kp = [], [], []
    for base, chg in variants(r):
        if base in on:
            oe.append((chg, base))
        if base in kun:
            ke.append((chg, base))
        elif any(k.startswith(base) for k in kun):
            kp.append((chg, base))
    if oe and ke:
        return "?", "", ""
    if oe:
        return ("on",) + min(oe, key=lambda x: len(x[0]))
    if ke or kp:
        return ("kun",) + min(ke or kp, key=lambda x: len(x[0]))
    return "?", "", ""


def course_files():
    """{kurs: {nazwa_pliku: tekst}} dla content*.py kursów kana i nihon (katalog źródłowy albo zipy z docs/py)."""
    import zipfile
    base = os.path.join(os.environ.get("SV_SRC", "/home/claude/svietovit"), "courses")
    out = {}
    for cid in ("kana", "nihon"):
        d = os.path.join(base, cid)
        if os.path.isdir(d):
            out[cid] = {f: open(os.path.join(d, f), encoding="utf-8").read() for f in os.listdir(d) if f.startswith("content")}
        else:
            with zipfile.ZipFile(os.path.join(os.path.dirname(HERE), "docs", "py", cid + ".zip")) as z:
                out[cid] = {os.path.basename(n): z.read(n).decode("utf-8") for n in z.namelist() if os.path.basename(n).startswith("content")}
    return out


def course_words():
    """[(zapis, znaczenie_pl, znaczenie_en, kurs)] dla słów z kanji oraz czytania z READINGS."""
    words, readings, en = [], {}, {}
    for cid, files in course_files().items():
        for name in sorted(files):
            ns = {}
            exec(compile(files[name], cid + "/" + name, "exec"), ns)
            for k, v in ns.get("READINGS", {}).items():
                readings.setdefault(k, v)
            for u in ns.get("UNITS", []):
                for w in u.get("words", []):
                    if not any(is_han(c) for c in w[0]):
                        continue
                    if name == "content_en.py":
                        en.setdefault(w[0], w[1])
                    elif name == "content.py":
                        words.append((w[0], w[1], cid))
    return [(f, m, en.get(f, ""), c) for f, m, c in words], readings


def segment(word, reading, FURI):
    """Podział czytania na znaki: z JmdictFurigana, a gdy brak, dopasowanie po kanie w zapisie."""
    f = FURI.get((word, reading))
    if f is not None:
        segs, used = [], set()
        for part in f.split(";"):
            if not part:
                continue
            pos, fr = part.split(":", 1)
            a, b = (pos.split("-") + [pos])[:2]
            a, b = int(a), int(b)
            segs.append((a, b, fr)); used.update(range(a, b + 1))
        out, i = [], 0
        segs.sort()
        for a, b, fr in segs:
            if i < a:
                out.append([word[i:a], "", "kana"])
            out.append([word[a:b + 1], fr, None]); i = b + 1
        if i < len(word):
            out.append([word[i:], "", "kana"])
        return out
    # dopasowanie: kanji-bloki oddzielone kaną
    parts = re.findall(r"[㐀-鿿々]+|[^㐀-鿿々]+", word)
    pat = "".join("(.+?)" if is_han(p[0]) or p[0] == "々" else "(" + re.escape(hira(p)) + ")" for p in parts)
    m = re.fullmatch(pat, hira(reading))
    if not m:
        return None
    out = []
    for p, g in zip(parts, m.groups()):
        if is_han(p[0]) or p[0] == "々":
            if len(p) > 1:
                return None   # kilka kanji bez podziału: nie zgadujemy
            out.append([p, g, None])
        else:
            out.append([p, "", "kana"])
    return out


def build():
    words, readings = course_words()
    D = {}
    for l in open(src("dictionaryJa.txt", URL_JA), encoding="utf-8"):
        d = json.loads(l)
        D[d["character"]] = ([hira(x) for x in d.get("on", [])], [x.replace(".", "").replace("-", "") for x in d.get("kun", [])])
    FURI = {}
    for l in open(src("JmdictFurigana.txt", FURI_URL), encoding="utf-8-sig"):
        p = l.rstrip("\n").split("|")
        if len(p) == 3:
            FURI.setdefault((p[0], p[1]), p[2])
    out, seen = [], set()
    stats = {"słowa": 0, "bez_podziału": 0, "on": 0, "kun": 0, "juku": 0, "?": 0}
    for form, mean, mean_en, cid in words:
        if form in seen:
            continue
        seen.add(form)
        r = readings.get(form)
        if not r:
            continue
        segs = segment(form, r, FURI)
        if not segs:
            stats["bez_podziału"] += 1
            continue
        prev = None
        for sg in segs:
            if sg[2] == "kana":
                sg += ["", ""]; continue
            t = sg[0]
            if len(t) > 1:
                sg[2], chg, base = "juku", "", ""
            else:
                ch = prev if t == "々" and prev else t
                sg[2], chg, base = classify(ch, hira(sg[1]), D)
                prev = ch
            sg += [chg, base if chg else ""]
            stats[sg[2]] += 1
        stats["słowa"] += 1
        out.append({"w": form, "r": r, "m": mean, "e": mean_en, "c": cid, "s": segs})
    used = {sg[0] for e in out for sg in e["s"] if sg[2] in ("on", "kun")}
    kanji = {k: [D[k][0], D[k][1]] for k in sorted(used) if k in D}
    p = os.path.join(HERE, "yomi_ja.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"words": out, "kanji": kanji}, f, ensure_ascii=False, separators=(",", ":"))
    print(stats, "→", p, round(os.path.getsize(p) / 1e6, 2), "MB")


if __name__ == "__main__":
    build()
