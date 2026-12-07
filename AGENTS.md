# AGENTS.md — Evolutionary Algorithms, Project 1

Instrukcje dla agentów AI pracujących w tym katalogu. To odpowiednik `CLAUDE.md` —
DSH czyta automatycznie `AGENTS.md` **oraz** `CLAUDE.md` (kandydaci domyślni), więc
ten plik działa tak samo jak `claude.md` u Claude Code. Warstwa lokalna:
`AGENTS.local.md` (ładowana po tym pliku).

## Kontekst projektu

- **Przedmiot:** Evolutionary Algorithms, studia magisterskie (sem. 2), Projekt 1 — projekt grupowy (max 3 osoby).
- **Wybrany temat:** nr **8** — *„Various ways of evolving cellular automata — can this be framed as a multiobjective optimization problem?"* — **zajęty przez naszą grupę**, patrz [docs/topic-8-taken.md](docs/topic-8-taken.md).
- **Materiały źródłowe:** [docs/course/evolutionary-algorithms.md](docs/course/evolutionary-algorithms.md) (lista tematów + regulamin), `docs/course/ProjectsEvolutionary.pdf` (ten sam dokument w PDF). Tych plików nie modyfikujemy.
- Katalog jest repozytorium git (`origin`: `MichalBurda4/multiobjective-cellular-automata` na GitHubie). Nie commituj i nie pushuj bez prośby.

## Wymagania zaliczenia (z regulaminu)

1. 7 spotkań z prowadzącym; **obecność obowiązkowa**.
2. Dwie prezentacje:
   - **prezentacja postępu** — akcent na teorię i architekturę rozwiązania („co będzie weryfikowane na końcu?"),
   - **prezentacja końcowa** — wyniki + analiza statystyczna.
3. Po ostatnim spotkaniu: pliki projektu + krótki opis + wyniki analizy.
4. Wymagana **analiza statystyczna z testami** (np. test znaków dla par, Wilcoxon). Istotność efektu nie jest celem — celem jest rzetelnie przeprowadzona analiza.

## Ustalenia zakresu (temat 8)

Status: **propozycja do zamrożenia na 1. spotkaniu** — nie traktować jako ostatecznej decyzji.

- **Zadania CA:** density classification + synchronizacja (1D); opcjonalnie 2D life-like / edge detection.
- **Reprezentacje („various ways"):** bezpośrednia tablica przejść; wariant parametryzowany (lambda / genomowe przejścia); opcjonalnie NN-CA / CPPN.
- **Kryteria:** dokładność, złożoność reguły, odporność na asynchronię/szum, generalizacja na większe siatki.
- **Algorytmy:** NSGA-II vs. baseline jednokryterialny (suma ważona / porządek leksykograficzny).
- **Statystyka:** ≥ 30 seedów, Wilcoxon / test znaków dla par, hiperobjętość i pokrycie frontu.

**Teza do sprawdzenia:** czy ewolucja wielokryterialna daje reguły lepiej generalizujące
(większe siatki, asynchronia, szum) niż jednokryterialna przy porównywalnej dokładności.
Wynik negatywny jest akceptowalny i wartościowy.

## Konwencje pracy

- **Język:** polski w rozmowie, notatkach i opisach; angielskie terminy techniczne i nazwy własne bez tłumaczenia.
- **Odtwarzalność:** każdy eksperyment zapisuje seed; wyniki → CSV w `results/`; jeden skrypt odtwarza cały przebieg.
- **Struktura katalogów:** `src/` (implementacja), skrypty uruchomieniowe w katalogu głównym (`run_experiment.py`, `demo.py`, `make_pretty_gifs.py`), `results/` (surowe wyniki + CSV, poza gitem), `docs/` (notatki, raporty), `docs/course/` (materiały od prowadzącego), `presentations/` (prezentacje LaTeX, template AGH).
- Nie nadpisuj plików źródłowych (`docs/course/`) ani notatki [docs/topic-8-taken.md](docs/topic-8-taken.md).

## Zasady dla agenta

- Odpowiadaj po polsku, konkretnie i bez rozwlekłości.
- Przy niejasnym zakresie **pytaj** zamiast zgadywać — temat jest szeroki i łatwo go rozjechać.
- Zmiany w kodzie rób małymi krokami; uruchamiaj to, co da się uruchomić lokalnie.
- Nie dodawaj zależności ani nie zmieniaj struktury katalogów bez uzgodnienia.
