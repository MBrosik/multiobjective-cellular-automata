---
title: evolutionary-algorithms

---

# Projects — Evolutionary Algorithms

## Class Rules

The projects will be prepared in groups of (at most) 3 people.

We shall have 7 meetings with each project group. Each group should present their progress and the final results - two presentations in total:

1. The first presentation should be a progress report. Depending on the date when it is given, you can focus on different aspects, but the main focus should be given to the theoretical/architectural aspects of the project. What will be verified at the end?
2. The second presentation will be a place where you can discuss the final results, together with the statistical analysis you have performed.

Attendance at the classes is **mandatory** - it's worth watching the progress of other groups, since the topics are diverse and can serve as an inspiration for other projects.

After the last meeting, you will be required to send the project files with a short description and the results of the analysis - you will be reminded about that later.

## Topics

Ideally, all projects should involve some form of statistical analysis with statistical tests (e.g., the paired sign test; it all depends on the problem). For most of the topics, you can try to compare two different methods on the same instances. If that is not possible, you can try to compare them differently. Showing a significant effect is not the point. Rather, the most important part is to prepare a simple analysis and see what is possible.

"Various" in general can be thought of as "at least two" in these descriptions.

1. Particle swarm optimization and genetic algorithms for hyperparameter tuning in machine learning applications.
2. Solving a [vehicle routing problem](https://en.wikipedia.org/wiki/Vehicle_routing_problem) variant with various evolutionary methods, e.g.:
   - Dynamic VRP
   - Time-Dependent VRP
   - Electric Vehicle Routing Problem
3. Solving a selected [packing problem](https://en.wikipedia.org/wiki/Packing_problems) with various methods in continuous space.
4. Learning a rule-based policy in order to explain a black-box behavior.
5. Testing various multiobjective algorithms on more complex problems. How do they perform as the number of objectives increases?
6. Evolution of Boolean circuits under some output constraints, possibly involving simplicity biases.
7. Coevolution in simple games (e.g., Connect-4 or similar) and comparison with a classical solution.
8. Various ways of evolving cellular automata - can this be framed as a multiobjective optimization problem?
9. Comparison of Evolution Strategies with an RL method in various environments. Steps should be taken to make sure the comparison is fair.
10. Comparison of various neuroevolution algorithms for solving POMDPs.
11. HyperNEAT - a comparison with a static architecture and NEAT.
12. Can we use evolutionary algorithms to represent distributions and perform Bayesian inference (inspired by sampling methods like MCMC)?
13. Exploring various mechanisms for improving exploration effectiveness, searching for novelty, and open-endedness in evolutionary search.
14. Symbolic regression/program synthesis with a more complex language, maybe a subset of Python. Testing the effectiveness of various simplicity biases.
15. Neuroevolution for finding solvable Minesweeper instances (or instances of other games), so that generation is effective.
16. Using a NEAT-like approach to evolve business processes based on historical data, a.k.a. [process mining](https://en.wikipedia.org/wiki/Process_mining).
17. [Something](https://github.com/ALFA-group/Tutorial_GP-LLM) like [AlphaEvolve](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/AlphaEvolve.pdf) with local/[small](https://huggingface.co/blog/smollm3) LLMs. A comparison of models with different numbers of parameters.
18. (Simplified) [Factorio](https://www.factorio.com/)/[Mindustry](https://mindustrygame.github.io/)-like factory optimization using evolutionary algorithms and a comparison of approaches.
19. NEAT + [policy gradient](https://spinningup.openai.com/en/latest/algorithms/ppo.html)/another RL algorithm, verification of whether such small networks benefit from such modifications. When exactly should we optimize the weights?
20. CoDeepNEAT - a comparison with a static architecture and NEAT.
21. Simulation of a complex environment with competition (using coevolution). The organisms should learn to perform some interesting actions. Before implementation, one or more hypotheses should be formulated.
22. Evolution of agents in PDDL-defined environments (for example, for all instances in a domain), with policies represented using neural networks, automata, or other means. Verification of the effects of changing the sizes of the domains on the effectiveness of the policies/evolutionary search.
23. [Evolution](https://arxiv.org/pdf/2505.22954) of LLM harnesses and comparison with hand-designed ones (potentially for weaker LLMs).
24. Evolution of proofs in a formal system defined in [Metamath](https://us.metamath.org/). Is it possible to get partial rewards easily? Possible use of neuroevolution or RL, but generally probably more direct representations and solutions should be considered first.
25. Or another topic if you want to - you can propose it, and we can discuss it.