# Presentation Script — Progress Report 1: Concept and Plan
**Target time:** ~6 minutes | **Level:** English B1

## O co chodzi w projekcie (PL, dla nas)

Automat komórkowy to siatka kratek: każda jest żywa albo martwa. W każdym kroku kratka patrzy na 8 sąsiadów i według prostej reguły decyduje, czy żyje dalej. Przykładem jest Game of Life Conwaya (B3/S23): martwa kratka ożywa, gdy ma dokładnie 3 żywych sąsiadów, a żywa przeżywa przy 2 albo 3.

My nie piszemy reguły ręcznie — **algorytm ewolucyjny jej szuka**. Regułę zapisujemy jako 18 bitów (2^18 = 262 144 możliwych reguł; naprawa „wybuchowych” reguł zmniejszy tę liczbę). Ocena reguły to nie jedna liczba, tylko **3 mierzalne cele** (każdy w [0, 1]):
- **struktura** — czyste krawędzie, kilka połączonych „plam”, kolejna klatka podobna do poprzedniej,
- **aktywność** — jaki ułamek kratek zmienia się w jednym kroku; najlepiej w umiarkowanym paśmie (nie martwo, nie szum),
- **prostota** — 1 − (liczba jedynek)/18.

Zasada „anty-trik”: pusta lub prawie pusta siatka daje strukturę = aktywność = 0.

„Różne sposoby” z tematu rozumiemy tak:
- **główny:** NSGA-II (cele osobno, front Pareto) vs **GA z sumą ważoną** (jeden wynik),
- **opcjonalny:** teraz reguły 2D typu Life, później (jeśli starczy czasu) reguły 1D.

Żeby porównanie hypervolume było uczciwe, GA z sumą ważoną uruchamiamy dla kilku wektorów wag, które razem mają **ten sam budżet ewaluacji** co NSGA-II. Front obu metod = reguły niezdominowane z **archiwum** wszystkich ocenionych reguł. HV liczymy na (struktura × aktywność) z punktem referencyjnym (0, 0).

Hipotezy: **H1** — NSGA-II ma wyższe hypervolume i bardziej zróżnicowany front; **H2** — GA z sumą ważoną ma wyższy wynik na swoim własnym ważonym kryterium. Testy parami po ziarnach (≥30): test znaków i Wilcoxon. Planujemy też ocenić wszystkie reguły (lub dużą próbkę) raz, aby mieć „prawdziwy” front jako odniesienie. Ta prezentacja to tylko **plan** — bez wyników.

---

## Title (~10 sec)
Hello everyone. Our project is about evolving cellular automata. Today we show our idea and our plan — we have no results yet.

## 01 — Our topic (~35 sec)
Our topic asks about "various ways" of evolving cellular automata, and if this can be a multiobjective problem.
For us, the main "way" is a comparison. On the left: we keep the goals separate and use NSGA-II. On the right: we mix all goals into one score and use a normal genetic algorithm.
There is also an optional second way: we start with 2D rules like the Game of Life, and if we have time, we also try 1D rules.
So the main question is simple: is it better to keep goals separate, or to mix them?

## 02 — What is a cellular automaton? (~35 sec)
A cellular automaton is a grid of cells. Each cell is alive or dead.
In every step, each cell looks at its eight neighbours, and a simple rule decides what happens.
"B" means birth — a dead cell becomes alive. "S" means survival — an alive cell stays alive.
Conway's Game of Life is B3/S23. In the picture, the centre cell has three alive neighbours, so it is born.

## 03 — How we encode a rule (~35 sec)
One rule is just 18 bits: nine for birth, nine for survival. The example is Conway's rule.
To evolve rules, we flip random bits — that is mutation — and mix two parents bit by bit — that is crossover.
Some rules explode. B0 or B1 fill the whole grid very fast. So we plan to repair them.
Why is this nice? There are only about 262 thousand rules. That is small. So we plan to score all of them once, or a big sample. Then we know the true best trade-offs, and we can check how close each method gets.

## 04 — Three goals (~45 sec)
Here are three small worlds. The first is dead — nothing happens. The second is noise — everything changes, but there are no shapes. The third is what we want: clear shapes, and some of them move, like this small glider.
So we need numbers for this.
Structure looks at clean edges, a few connected blobs, and if the next frame looks similar.
Activity counts how many cells change in one step. Zero is dead, half the grid is noise — we want something in the middle.
Simplicity is easy: fewer ones in the 18 bits means a simpler rule.
And one safety rule: an empty grid must not win. An empty or almost empty grid gets zero.

## 05 — Pareto front (~30 sec)
This picture is only a sketch, not real data.
The goals fight. More activity usually means less structure. So there is no single best rule.
Rule A dominates rule B when A is not worse in any goal and better in at least one. The red points are not dominated by anyone — this is the Pareto front. We want a front that is good and also wide.

## 06 — Two methods (~30 sec)
NSGA-II sorts rules by domination and likes rules in empty parts of the front. So it keeps variety and returns a whole set of trade-offs.
The weighted-sum GA gives each goal a weight, for example 50, 35 and 15 percent, and adds them up. It is a classic GA, and it is good for these weights only.
The loop at the bottom is the same for both. It stops when the evaluation budget is used.

## 07 — A front from the weighted-sum GA (~35 sec)
There is a problem: a weighted GA gives one best rule, not a front. But to compare fronts, we need a front.
So we run it with a few weight vectors — like the blue arrows. Each one pushes the search in a different direction. Together they get the same number of evaluations as one NSGA-II run.
We keep an archive of every rule we scored. The front is the rules in the archive that nobody dominates.
We do exactly the same for NSGA-II, so the comparison is fair.

## 08 — Planned experiment (~30 sec)
The plan is: two methods, at least 30 random seeds, and the same evaluation budget for every run. Both methods use the same seeds, so we can compare them run by run.
Every rule starts from random noise and also from the R-pentomino — a small, well-known starting pattern of five cells.
We compare with two known rules: Conway, and HighLife, which is a known Life-like rule, B36/S23.
Everything goes into a CSV file, and then we run paired tests.

## 09 — How we score a front (~30 sec)
To score a front, we use hypervolume: the green area between the front and a reference point. A bigger area means a better and wider front.
All goals are already between zero and one, so the reference point is simply the worst point, zero-zero.
We compute it on structure and activity, and we report simplicity next to it.
We also count how many different good rules we find, how close we get to the true front, and if we find rules like Conway.

## 10 — Hypotheses and tests (~35 sec)
We have two hypotheses. H1: NSGA-II gets a higher hypervolume and a more varied front. H2: the weighted-sum GA gets a higher value on its own mixed score — because that is exactly what it optimises.
For the tests, the same seed gives us one pair of runs. The sign test counts how often NSGA-II wins. The Wilcoxon test asks: are the differences mostly on one side — more than luck would give?
If there is no difference, that is also fine. The goal is a correct analysis.

## 11 — Risks and next steps (~25 sec)
Some risks: our scores may not really mean "interesting", so we will also look at the pictures. A strict repair can make the search space too small. And splitting the budget gives fewer generations per weight vector.
Next, we build the simulator and the scores, then both algorithms with the archive, then the true front. After small test runs, we do the full experiment.
In the next report we will show the first real fronts and test results. Thank you — questions are welcome.
