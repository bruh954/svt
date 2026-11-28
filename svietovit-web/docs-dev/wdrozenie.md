# Wdrożenie
Praca w `/home/claude/svietovit-web`, repozytorium git w `/home/claude/svt` (podkatalog `svietovit-web/`).
1. `cd langs && python3 larps.py <kurs> && python3 make.py`; test przejścia poziomów.
2. `cd .. && python3 build.py` (składa `docs/`).
3. Skopiuj `langs docs src web` do `/home/claude/svt/svietovit-web/` (brak rsync: `rm -rf` + `cp -r`), usuń `__pycache__`.
4. Commit na gałęzi roboczej; stopka: `Co-Authored-By` i `Claude-Session` z system-remindera.
5. Scalenie do `main` i push na `apk-android` (APK) dopiero na prośbę użytkownika.
6. Listy `DO-SPRAWDZENIA-*.md` z `langs/larps/` → `C:\aplikacje\do-sprawdzenia\` (force).
Sieć sandboxa blokuje curl do strony i API Pages; nie da się sprawdzić wdrożenia stąd.
