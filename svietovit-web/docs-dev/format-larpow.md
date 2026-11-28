# Format larpów (`langs/larps/<kurs>.txt`)
Pełny opis: docstring na początku `langs/larps.py`. Skrót:
- `@larp id | Tytuł | Rozmówca | Awatar | Scena | Cel`; ustawienia: fee, reward, strict, story, disclaimer, warning, win/partial/fail.
- `@level N | Tytuł | patience= cap= endless= typed= extra= hint= after= reward= secret=N barely=N`; wiersze: desc, scene, goal, partner.
- `w słowo | znaczenie | rodzajnik | l.mn. | z czego`: nowe słowo, wiersz PRZED zdaniem, w którym występuje.
- `t bot | bot pl | odpowiedź | zadanie | wyjaśnienie | warianty ; | OPCJE`; `d` śmiertelna; `o` opcje; `k` śmiertelne opcje; `e` koniec (narracja); `x` extra. Opcje węzła: gain=, loss=, shift=.
- `larps.py <kurs> --missing` wypisuje nieznane słowa. Narzędzie ignoruje ogonki i podmienia podobne słowa (np. „chce”→„chcę”): unikaj takich słów.
- Poziomy ukryte: `secret=N` (idealne przejście poziomu N), `barely=N` (ledwo zaliczony N).
