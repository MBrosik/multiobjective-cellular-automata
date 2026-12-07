# Presentation Script — Progress Report 1: Concept and Plan
**Target time:** ~5–6 minutes | **Level:** English B1 | **Slides:** title + 7

## O co chodzi (PL, dla nas)

Ewoluujemy reguły dwuwymiarowego automatu komórkowego typu Life (B/S, 18 bitów: 9 narodzin + 9 przeżycia). Naprawa (repair) zawsze włącza B3, wyłącza B0, B1, B7, B8 oraz S0, S1, S7, S8 i zostawia najwyżej 2 bity narodzin i 3 bity przeżycia. Każdą regułę oceniamy **3 maksymalizowanymi celami** w [0, 1]: struktura, aktywność, prostota. „Różne sposoby” z tematu to u nas **dwie metody optymalizacji**: **NSGA-II** (cele osobno) i **GA z sumą ważoną** (jeden wynik), przy **tym samym budżecie ewaluacji** (ta sama populacja × pokolenia) i tych samych ziarnach. GA ma jeden wektor wag (0.5, 0.35, 0.15). Front każdej metody = reguły niezdominowane z jej końcowej populacji. Miara: hypervolume na (struktura × aktywność), punkt ref. (0, 0); test Wilcoxona parami i test znaków po ≥30 ziarnach. Reguły referencyjne: Conway i HighLife. Zakres jest zamknięty — nic poza tym nie zapowiadamy. To tylko **plan** — bez wyników.

---

## Title (~10 sec)
Hello everyone. Our project is about evolving cellular automata. Today we show our idea and our plan. We have no results yet.

## 1 — Topic (~40 sec)
Our topic asks about "various ways" of evolving cellular automata, and if this can be a multiobjective problem.
Our problem is 2D Life-like rules, like the Game of Life. For us, the "various ways" are two ways to evolve these rules. In the first way, we keep the goals separate and use NSGA-II. In the second way, we mix all goals into one score and use a normal genetic algorithm.
So our main question is simple: is it better to keep the goals separate, or to mix them?

## 2 — Cellular automaton and genome (~50 sec)
A cellular automaton is a grid of cells. Each cell is alive or dead. In every step, a cell looks at its eight neighbours, and a rule decides what happens. The grid wraps around, so there are no borders.
"B" means birth: a dead cell becomes alive. "S" means survival: an alive cell stays alive. In the picture, the centre cell has three alive neighbours, so in Conway's Game of Life, B3/S23, it is born.
We write one rule as 18 bits: nine for birth and nine for survival. Mutation flips bits, and crossover mixes two parents bit by bit.
Some rules explode. For example, B0 or B1 fill the whole grid very fast. So after every change we use a repair step. B3 is always on. B0, B1, B7 and B8 are off, and the same for survival. A rule can have at most two birth bits and three survival bits.
So there are about 262 thousand bit strings, but repair keeps only sparse rules with B3, like Conway's rule.

## 3 — Three goals (~55 sec)
Here are three small worlds. The first one is empty: nothing happens. The second is noise: everything changes, but there are no shapes. The third is what we want: a clear shape that moves, like this glider.
So we need numbers for this.
Structure: we look at clean edges and a few connected blobs, and we check if the next frame looks similar.
Activity: how many cells change in one step. Zero is dead, half the grid is noise. We want a gentle middle band.
Simplicity: fewer ones in the 18 bits means a simpler rule.
All three are numbers from zero to one, and we maximise all of them.
And one safety rule: an empty grid must not win. Our scores use target bands, so empty grids and exploding grids get lower scores than Life-like grids.

## 4 — Pareto front (~35 sec)
This picture is only a sketch, not real data.
The goals fight. More activity often breaks the shapes, so structure goes down. So there is no single best rule.
One rule dominates another when it is not worse in any goal and better in at least one. The red points are not dominated by anyone. This is the Pareto front.
We want a front that is good, and also wide.

## 5 — Two methods (~50 sec)
NSGA-II sorts rules by domination and likes rules in empty parts of the front. So it keeps variety, and one run gives a whole front.
The weighted-sum GA gives each goal a weight: 50, 35 and 15 percent, and adds them up. It is a classic GA with elitism. It uses only this one weight vector, so its population gathers around one trade-off, like the blue points.
To compare fronts, we take the same thing from both methods: the rules in the final population that nobody dominates.
The comparison is fair: both methods use the same population size, the same number of generations, so the same number of evaluations, and the same seeds.

## 6 — Planned experiment (~55 sec)
The plan: two methods, at least 30 random seeds, and the same evaluation budget for every run. Both methods use the same seeds.
Every rule is tested on three start grids: random noise, the R-pentomino, which is a small known pattern, and a small cross. As reference rules, we use Conway and HighLife, which is another known Life-like rule. The results are saved as JSON files and a short stats report.
To score a front, we use hypervolume: the green area under the front. Bigger means better and wider. All goals are already between zero and one, so the reference point is simply the worst point, zero-zero. We compute it on structure and activity, and we report simplicity next to it.
Our hypotheses: H0 says there is no difference in hypervolume. H1 says NSGA-II gets a higher hypervolume.
The same seed gives us one pair of runs. The Wilcoxon test checks if the differences are mostly on one side, more than luck would give. A simple sign test counts how often NSGA-II wins. If there is no difference, that is also a valid result.

## 7 — Risks and next steps (~30 sec)
Next, we finish the simulator, the three scores, and both algorithms. After small test runs, we do the full experiment with 30 seeds. Then we compute hypervolume, the Wilcoxon test and the sign test.
Two main risks. First, our scores may not really mean "interesting", so we will also look at the pictures. Second, the simulation is slow, so each evaluation uses a small grid: 28 by 28 cells and 45 steps.
In the next report we will show the first real fronts, pictures and test results. Thank you — questions are welcome.
