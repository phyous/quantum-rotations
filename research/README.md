# How short can a calibration-resistant random qubit sequence be?

**29 December 2026 · Candidate result for review**  
[Read the seven-page draft](paper/paper.pdf) · [Proof data](certificates.json) · [Exact checks](verification.txt) · [Simulation](measurements.csv)

## The idea

Suppose a dial turns a tiny bit too far every time you give it the same command. Repeating an experiment a million times will give a precise answer that can still be biased.

We studied a qubit with six commands. They rotate it either way around each of three axes. Many quantum experiments need just two sets of statistics from random rotations. We asked how few commands can reproduce both sets exactly while cancelling the leading bias from small systematic calibration errors. The individual rotations can still be wrong. The protection comes from how often each sequence is selected.

Every rotation can have small errors in both its angle and its axis. With a fixed error per command, four pulses suffice in both systems we tested. A different problem arises if the same command makes a different error on the second step than it does on the first. In this setting, quarter-turns still need four. Another widely studied gate family, called V rotations, provably requires a fifth under the model. The lower bounds allow arbitrary probabilities on sequences within the selected alphabet.

| Commands | Error depends on | Minimum maximum pulses | Lowest mean at that limit |
|---|---|---:|---:|
| V rotations | Command | 4 | 2.670340 |
| Quarter-turns | Command | 4 | 91/30 |
| V rotations | Command and step | 5 | 3.871944 |
| Quarter-turns | Command and step | 4 | 23/6 |

The minimum is about **pulse count**. There are no free compensating rotations, adaptive measurements or waits. The same command at the same step in two different sequences has the same coherent error. If an error can depend on the whole sequence, the guarantee fails. Missing pulses, decay, leakage and stochastic noise are outside the result. Real V pulses may cost more time or hardware resources than quarter-turns.

## How confident should we be?

The numerical search found probabilities. A second implementation verifies each claim with integers and fractions, including lower bounds over *all* sequences inside the cap. The largest verification checks 9,331 possible sequences before grouping by symmetry. It checks the actual probabilities against 90 independent infinitesimal error directions. No optimization package is needed to verify these results. This is a computer-assisted argument. It still needs independent review of the mathematics, checker and priority.

An independent spinor calculation compared the designs at finite error. For errors varying by step, our V sampler averages 3.872 pulses versus 4.969 in an elementary two-block construction, a 22% saving. That longer control also had a smaller residual at 0.01 radians in our test. The medians were 0.00000971 for the control and 0.0000243 for the shorter design. Real hardware performance is open. The next practical test should hold elapsed time and device calibration fixed, measure the actual twirl, and include realistic compiler optimization.

Our original six-pulse pilot used the [V alphabet from Bocharov and colleagues](https://arxiv.org/abs/1303.1411). Our pilot mixed lengths of uniformly sampled nonreversing words. It works for miscalibrated rotations that stay exact inverses. Its sampler is also obtained by taking two copies of a shorter design and removing adjacent inverse pairs. We broadened the search to a separate weight for each symmetry orbit of words. That change allows a shorter circuit and a stronger error model. Canceling nominal inverse pairs after optimization can destroy protection. Use an explicitly reduced design if your compiler insists on removing such pairs.

## Reproduce

Run these from the directory containing this file. The first three commands need only Python 3.10+ with assertions enabled.

~~~sh
python3 verify.py
python3 blocks.py
python3 sample.py V5slotmean -n 10 --seed 625
~~~

The checker tests all eleven rational primal and dual certificates. The second script checks the elementary comparison blocks from Section 3. The third prints nominal command sequences in execution order. It uses integer probability weights and a seeded pseudorandom generator for reproducibility. Use C4slotmean for quarter-turns with step-specific errors, V4mean or C4mean for fixed errors, and V4rmean or C4rmean for reduced words. The sample code does not operate a device.

To repeat discovery, simulation and typesetting, use a copy. The following commands write files. Python dependencies are specified in each script. A first run needs network access to install them.

~~~sh
uv run --python 3.12 orbit.py
python3 verify.py
uv run --python 3.12 benchmark.py
(cd paper && tectonic paper.tex)
~~~

The optimizer may choose another optimal basis on a different machine. In that case, check objective values and feasibility, since the support of an optimum need not be unique. Keep the supplied certificates for reproducibility of the exact finite-error examples. In benchmark.py each median uses eight random-axis draws seeded 129169 through 129176. All supported words are included with exact probabilities converted to double precision. The ordinary V baseline uses the four nonreversing length weights on page 6. The ordinary Clifford baseline samples each of the 24 proper cube rotations once using a shortest representative. The compact and fixed alternatives use the exact construction on page 3. The last two parenthesized values in each row of benchmark.txt show the base-two log ratio from halving the error from 0.0025 to 0.00125 radians.

## Certificate format

Each key in certificates.json identifies an alphabet, cap and objective. The field angle stores the cosine numerator, sine numerator and common denominator d. Positive and negative rotations about x, y, z use digits 0, 1, 2, 3, 4, 5 in that order. The empty string denotes identity. The weight of a representative is split equally among distinct proper cube relabelings. Sampling a uniform relabeling among all 24 is equivalent by orbit-stabilizer. The word is applied from left to right.

The dual entries are rational prices for rows of the orbit-average matrix after scaling by 24 d^(2N), where N is the cap. Missing entries are zero. Row 0 is normalization. Rows 1 to 81 are the outer product of the nine row-major entries of the Bloch rotation, again in row-major order. The remaining rows are blocks of 81 entries of its derivative. Test the positive x label and use slots in ascending execution order, then x, y and z generators, each acting by cross product on the left. Static derivatives sum all occurrences. Symmetry extends this to every other label. The independent primal check verifies every label explicitly. The two symmetric indices in each 9 by 9 derivative block can be interchanged. The cost is mean length or probability at the cap. All statements apply to the specified alphabet and error model.

## Originality and sources

Known work includes [exact unitary designs](https://arxiv.org/abs/quant-ph/0606161), [design cardinality and linear programming](https://arxiv.org/abs/0809.3813), [Clifford designs](https://arxiv.org/abs/1510.02769), [exact circuit constructions](https://arxiv.org/abs/2102.12617), [gate-dependent benchmarking errors](https://arxiv.org/abs/1804.05951), [qubit noise channels](https://arxiv.org/abs/2203.13771), [Eulerian dynamical decoupling](https://arxiv.org/abs/quant-ph/0208056) and [continuous designs for robust control](https://arxiv.org/abs/2601.01988). These precedents make any broad claim of inventing robust designs untenable. The proposed contribution is the sharp depth and cost comparison for discrete qubit ensembles under the two stated perturbation models.

A targeted INSPIRE and Crossref search and direct checks of the linked papers did not identify the same bounds. OpenAlex and arXiv keyword search were rate limited. A deeper citation search in quantum control, robust twirling, weighted designs and circuit compilation remains due. The connection to arithmetic [golden gates](https://arxiv.org/abs/1704.02106) is the choice of rotations. None of the arguments requires a new Langlands result or a claim of formal verification.
