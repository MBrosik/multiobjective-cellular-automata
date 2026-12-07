# Presentation Script — Progress Report 1: Concept and Plan
**Target time:** ~6 minutes | **Level:** English B1

## O co chodzi w projekcie (PL, dla nas)

Automat komórkowy to siatka kratek: każda jest żywa albo martwa. W każdym kroku kratka patrzy na 8 sąsiadów i według prostej reguły decyduje, czy żyje dalej. Przykładem jest Game of Life Conwaya (B3/S23): martwa kratka ożywa, gdy ma dokładnie 3 żywych sąsiadów, a żywa przeżywa przy 2 albo 3.

My nie piszemy reguły ręcznie — **algorytm ewolucyjny jej szuka**. Regułę zapisujemy jako 18 bitów, a algorytm mutuje je i krzyżuje. Ocena reguły to nie jedna liczba, tylko **3 cele**: struktura (ładne kształty, a nie szum), aktywność (coś się dzieje, ale nie chaos) i prostota (krótka reguła).

Porównujemy dwie metody:
- **NSGA-II** traktuje 3 cele osobno i zwraca cały zestaw kompromisów (front Pareto),
- **zwykły GA z sumą ważoną** skleja 3 cele w jeden wynik.

Na końcu sprawdzamy testami statystycznymi (Wilcoxon i test znaków, ≥30 powtórzeń), która metoda daje lepsze kompromisy. Ta prezentacja to tylko **plan** — bez wyników.

---

## Title (~15 sec)
Hello everyone. Our project is about evolving cellular automata. Today we show our idea and our plan. We do not have results yet.

## 01 — Our topic (~40 sec)
Our topic is number 8: "Can evolving cellular automata be a multiobjective problem?"
In simple words: we let a computer evolve the rules of a small world. We want rules that make interesting pictures — not empty and not random noise.
But "interesting" is not one number. So we use several goals at the same time.
Our main question is: is it better to keep the goals separate, or to mix them into one score?

## 02 — What is a cellular automaton? (~45 sec)
A cellular automaton is a grid of cells. Each cell is alive or dead.
In every step, each cell looks at its eight neighbours. A simple rule decides what happens next.
"B" means birth: when a dead cell becomes alive. "S" means survival: when an alive cell stays alive.
For example, Conway's Game of Life is B3/S23. On the right, the dead cell in the middle has three alive neighbours, so it is born.
The grid wraps around, so there are no borders.

## 03 — How we encode a rule (~40 sec)
One rule is 18 bits. The first nine bits are for birth, the next nine are for survival. A "one" means "yes for this number of neighbours".
The example is Conway's rule.
Mutation flips some random bits. Crossover makes a child from two parents, bit by bit.
We also repair bad rules. For example, B0 or B1 fill the whole grid very fast, so we block them.

## 04 — Three goals (~40 sec)
We have three goals, and we want all of them to be high.
First, structure: clear shapes, not noise, and shapes that stay similar over time.
Second, activity: something keeps moving — not dead, not frozen, but also not chaos.
Third, simplicity: fewer "one" bits, so the rule is easier to understand.
These goals fight each other. More activity often means less structure. So there is no single best rule.

## 05 — Pareto front (~35 sec)
This picture is only a sketch, not real data.
Rule A dominates rule B when A is not worse in any goal and is better in at least one.
The Pareto front is the set of rules that no other rule dominates — the red points.
We want a front that is good and also wide, not just one point.

## 06 — Two methods (~45 sec)
We compare two methods.
NSGA-II is a multiobjective algorithm. It sorts rules into fronts and prefers rules from empty parts of the front, so we keep variety. The result is a whole set of trade-offs.
The baseline is a normal genetic algorithm with a weighted sum. It mixes the three goals into one score with fixed weights. The result is good only for these weights.
The loop at the bottom is the same for both: random rules, run the simulation, score the goals, select, mutate and cross over, and repeat.

## 07 — Planned experiment (~35 sec)
To make the comparison fair, both methods get the same population size, the same number of generations and the same number of evaluations.
They also use the same random seeds. We repeat everything at least 30 times.
Every rule starts from random noise and from small known patterns. We also compare with known rules, like Conway and HighLife.
We save every seed and every result to CSV files.

## 08 — What we will check (~45 sec)
At the end we measure three things.
Hypervolume: how much space the front covers — bigger is better.
Front size and diversity: how many different good rules we find.
And if we find rules similar to known ones, like Conway.
For statistics we compare the two methods run by run, with the Wilcoxon signed-rank test and the sign test.
Our hypotheses: H1 — NSGA-II finds a wider and more varied front. H2 — the weighted-sum GA is as good, but only near its own weights.
If there is no difference, that is also fine. The goal is a correct analysis.

## 09 — Open questions and risks (~30 sec)
We have some open questions.
Do our scores really measure "interesting"? A rule can trick the score, for example with an almost empty grid.
How strict should the repair be? If it is too strict, the search space becomes very small.
Which weights should the baseline use? We may test a few sets.
Optionally, for "various ways", we can try 1D automata, or novelty as an extra goal.

## 10 — Next steps (~30 sec)
Next, we will build the simulator and the three scores, then implement both algorithms.
After small test runs we will tune the scores, and then run the full experiment with statistics, pictures and animations.
To sum up: we evolve simple rules for 2D cellular automata, we compare one mixed score with a true multiobjective method, and we check with statistical tests which one gives better trade-offs.
Thank you — we are happy to answer your questions.
