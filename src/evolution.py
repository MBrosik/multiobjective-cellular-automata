"""Single-objective GA and multiobjective NSGA-II for CA rule evolution."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .fitness import OBJECTIVE_NAMES, evaluate_genome
from .genome import crossover, mutate, random_genome


@dataclass
class Individual:
    genome: np.ndarray
    objectives: np.ndarray | None = None  # maximize
    rank: int = 0
    crowding: float = 0.0


@dataclass
class RunResult:
    method: str
    history_best: list[float] = field(default_factory=list)
    history_mean: list[float] = field(default_factory=list)
    final_population: list[Individual] = field(default_factory=list)
    pareto_front: list[Individual] = field(default_factory=list)
    seed: int = 0


def _dominates(a: np.ndarray, b: np.ndarray) -> bool:
    """True if a Pareto-dominates b (both maximize)."""
    return bool(np.all(a >= b) and np.any(a > b))


def fast_nondominated_sort(pop: list[Individual]) -> list[list[Individual]]:
    fronts: list[list[Individual]] = [[]]
    S: dict[int, list[int]] = {i: [] for i in range(len(pop))}
    n = [0] * len(pop)

    for i, p in enumerate(pop):
        for j, q in enumerate(pop):
            if i == j:
                continue
            assert p.objectives is not None and q.objectives is not None
            if _dominates(p.objectives, q.objectives):
                S[i].append(j)
            elif _dominates(q.objectives, p.objectives):
                n[i] += 1
        if n[i] == 0:
            p.rank = 0
            fronts[0].append(p)

    i = 0
    while fronts[i]:
        next_front: list[Individual] = []
        for p in fronts[i]:
            pi = next(k for k, ind in enumerate(pop) if ind is p)
            for j in S[pi]:
                n[j] -= 1
                if n[j] == 0:
                    pop[j].rank = i + 1
                    next_front.append(pop[j])
        i += 1
        fronts.append(next_front)
    return [f for f in fronts if f]


def crowding_distance(front: list[Individual]) -> None:
    n = len(front)
    if n == 0:
        return
    for ind in front:
        ind.crowding = 0.0
    m = len(front[0].objectives)  # type: ignore[arg-type]
    for obj in range(m):
        front.sort(key=lambda ind: float(ind.objectives[obj]))  # type: ignore[index]
        front[0].crowding = front[-1].crowding = float("inf")
        vals = [float(ind.objectives[obj]) for ind in front]  # type: ignore[index]
        span = vals[-1] - vals[0]
        if span <= 1e-12:
            continue
        for i in range(1, n - 1):
            front[i].crowding += (vals[i + 1] - vals[i - 1]) / span


def tournament_nsga(pop: list[Individual], rng: np.random.Generator) -> Individual:
    a, b = rng.choice(len(pop), size=2, replace=False)
    x, y = pop[a], pop[b]
    if x.rank < y.rank:
        return x
    if y.rank < x.rank:
        return y
    return x if x.crowding >= y.crowding else y


def evaluate_population(
    pop: list[Individual],
    size: int,
    steps: int,
    seeds: tuple[int, ...],
) -> None:
    for ind in pop:
        if ind.objectives is None:
            ind.objectives = evaluate_genome(
                ind.genome, size=size, steps=steps, seeds=seeds
            )


def run_nsga2(
    generations: int = 40,
    pop_size: int = 40,
    seed: int = 0,
    ca_size: int = 28,
    ca_steps: int = 50,
    eval_seeds: tuple[int, ...] = (0, 1, 2),
    mutation_rate: float = 0.1,
) -> RunResult:
    rng = np.random.default_rng(seed)
    pop = [Individual(random_genome(rng)) for _ in range(pop_size)]
    evaluate_population(pop, ca_size, ca_steps, eval_seeds)

    result = RunResult(method="NSGA-II", seed=seed)

    for gen in range(generations):
        fronts = fast_nondominated_sort(pop)
        for f in fronts:
            crowding_distance(f)

        # scalar tracking: mean interestingness of rank-0
        front0 = fronts[0]
        scores = [float(ind.objectives[0]) for ind in front0]  # type: ignore[index]
        all_scores = [float(ind.objectives[0]) for ind in pop]  # type: ignore[index]
        result.history_best.append(max(scores) if scores else 0.0)
        result.history_mean.append(float(np.mean(all_scores)))

        offspring: list[Individual] = []
        while len(offspring) < pop_size:
            p1 = tournament_nsga(pop, rng)
            p2 = tournament_nsga(pop, rng)
            c1g, c2g = crossover(p1.genome, p2.genome, rng)
            offspring.append(Individual(mutate(c1g, rng, mutation_rate)))
            if len(offspring) < pop_size:
                offspring.append(Individual(mutate(c2g, rng, mutation_rate)))

        evaluate_population(offspring, ca_size, ca_steps, eval_seeds)
        combined = pop + offspring
        fronts = fast_nondominated_sort(combined)
        for f in fronts:
            crowding_distance(f)

        new_pop: list[Individual] = []
        for front in fronts:
            if len(new_pop) + len(front) <= pop_size:
                new_pop.extend(front)
            else:
                front.sort(key=lambda ind: ind.crowding, reverse=True)
                new_pop.extend(front[: pop_size - len(new_pop)])
                break
        pop = new_pop

    fronts = fast_nondominated_sort(pop)
    for f in fronts:
        crowding_distance(f)
    result.final_population = pop
    result.pareto_front = fronts[0]
    return result


def run_single_objective_ga(
    generations: int = 40,
    pop_size: int = 40,
    seed: int = 0,
    ca_size: int = 28,
    ca_steps: int = 50,
    eval_seeds: tuple[int, ...] = (0, 1, 2),
    mutation_rate: float = 0.1,
    weights: tuple[float, float, float] = (0.5, 0.35, 0.15),
) -> RunResult:
    """Weighted-sum GA for comparison against NSGA-II."""
    rng = np.random.default_rng(seed)
    w = np.array(weights, dtype=float)
    w = w / w.sum()

    def scalar(obj: np.ndarray) -> float:
        return float(np.dot(obj, w))

    pop = [Individual(random_genome(rng)) for _ in range(pop_size)]
    evaluate_population(pop, ca_size, ca_steps, eval_seeds)
    result = RunResult(method="Weighted-GA", seed=seed)

    for _ in range(generations):
        scores = [scalar(ind.objectives) for ind in pop]  # type: ignore[arg-type]
        result.history_best.append(max(scores))
        result.history_mean.append(float(np.mean(scores)))

        # elitism + tournament
        order = np.argsort(scores)[::-1]
        elites = [pop[i] for i in order[: max(2, pop_size // 10)]]
        offspring = list(elites)
        while len(offspring) < pop_size:
            i, j = rng.choice(len(pop), size=2, replace=False)
            p1 = pop[i] if scores[i] >= scores[j] else pop[j]
            i, j = rng.choice(len(pop), size=2, replace=False)
            p2 = pop[i] if scores[i] >= scores[j] else pop[j]
            c1g, c2g = crossover(p1.genome, p2.genome, rng)
            offspring.append(Individual(mutate(c1g, rng, mutation_rate)))
            if len(offspring) < pop_size:
                offspring.append(Individual(mutate(c2g, rng, mutation_rate)))
        pop = offspring[:pop_size]
        evaluate_population(pop, ca_size, ca_steps, eval_seeds)

    # treat non-dominated among final pop as "front"
    fronts = fast_nondominated_sort(pop)
    result.final_population = pop
    result.pareto_front = fronts[0]
    return result


def objectives_matrix(inds: list[Individual]) -> np.ndarray:
    return np.vstack([ind.objectives for ind in inds])


__all__ = [
    "Individual",
    "RunResult",
    "OBJECTIVE_NAMES",
    "run_nsga2",
    "run_single_objective_ga",
    "objectives_matrix",
]
