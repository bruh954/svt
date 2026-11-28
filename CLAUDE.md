# Śviętovit: zasady pracy (czytaj najpierw)

Użytkownik pisze po polsku. **Odpowiadaj po polsku, krótko.**
Projekt: wielokursowa PWA do nauki języków (silniki w Pyodide, HTML/CSS/JS) + APK (WebView).
Hasło projektu: „larpy”, czyli interaktywne sceny w obcym języku, gdzie rozumienie ma znaczenie.

## Gdzie co leży (katalog `svietovit-web/`)
- `src/bridge.py`: silnik gry i larpów (logika odpowiedzi, cierpliwość, ukryte poziomy).
- `web/app.js`, `web/style.css`, `web/index.html`, `web/sw.js`: interfejs.
- `langs/larps/<kurs>.txt`: scenariusze larpów → `python3 langs/larps.py <kurs>` → `content_<kurs>.py` → `python3 langs/make.py` → `courses/`.
- `build.py`: składa stronę do `docs/` (GitHub Pages). Nie edytuj `docs/` ręcznie.
- `android/`, `gh/apk.yml`: APK budowane na push do `apk-android`.

## Czytaj tylko, gdy zadanie tego dotyczy (`svietovit-web/docs-dev/`)
- `format-larpow.md`: format plików `.txt` larpów.
- `wdrozenie.md`: build, commit, scalenie, APK, listy do sprawdzenia.
- `zasady-jezykowe.md`: reguły zgłaszane przez użytkownika (kolory, wielkie litery, zwroty).
- `otwarte.md`: lista rzeczy niedokończonych.
Do drobnej poprawki UI (czcionka, przecinek) czytaj tylko plik, który zmieniasz.

## Twarde reguły
- Treść pisana przez AI wymaga natywnej weryfikacji: listy `DO-SPRAWDZENIA-<kurs>.md` kopiuj do `C:\aplikacje\do-sprawdzenia\` (device_commit_files, `force: true`).
- Nie scalaj do `main` ani nie wypychaj na `apk-android` bez prośby użytkownika.
- Po zmianie testuj: `python3 langs/larps.py <kurs>` bez błędów, potem przejście poziomów.
- PWA cache: po wdrożeniu użytkownik musi przeładować stronę dwa razy.
