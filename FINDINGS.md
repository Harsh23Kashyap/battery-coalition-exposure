# Joint exposure, shortcuts and uncertainty caps

This is a finite historical-model analysis, not a disruption forecast. It extends a released battery-material flow calculation with complete country-group comparisons, conventional attribution and an inspectable review application.

## Registered primary result

For NMC under the proportional definition, the largest absolute clipped-sum error over all 247 groups containing at least two of the eight selected countries occurs at the group South Africa + Australia + Japan:

| Calculation | Index |
|---|---:|
| Largest singleton | 51.701110% |
| Exact joint source calculation | 64.234327% |
| Sum of singletons, clipped at 100% | 100.000000% |

The clipped sum overstates the exact source-defined index by **35.765673 percentage points**. The strongest-singleton shortcut understates it by 12.533217 points for this same group. This is the prospectively registered worst-case endpoint within the complete fixed cohort, not a hand-picked group presented as typical.

Across all 247 multi-country groups in that primary case:

| Shortcut | Mean absolute error | Worst absolute error |
|---|---:|---:|
| Largest singleton | 14.631673 pp | 25.835763 pp |
| Clipped sum | 9.338796 pp | 35.765673 pp |

Thus neither shortcut is uniformly preferable by both criteria. The exact group calculation is the released method, not a newly proposed algorithm and not observed ground truth. Adding individual indices loses the overlap structure; interpreting them as independent probabilities is not supported.

## Complete cohort and attribution

The run includes all 256 subsets of eight countries: China, Russia, DRC, South Africa, Australia, Japan, South Korea and the USA, using the exact official source-country names in the inputs. These countries were selected from the paper's Figure 5 and Supplementary Figure 7 before calculation.

Five chemistry/mineral pairs, four source definitions and all 256 groups yield **5,120 source cells**. The source's NCM alias means NMC. NMC's composite index is the maximum across lithium, cobalt, nickel and manganese within the same group and assumption, following its Leontief convention. LFP uses lithium. Different minerals' tonnages are never added.

Exact Shapley values allocate each complete eight-country game; the application also allocates each user-selected subgroup. A separate permutation oracle checks all 2,560 subgroup allocations across ten displayed games, using 1,096,010 permutations. Efficiency is checked against v(S)−v(empty). These are conventional allocations of a model-defined index, not empirical causal responsibility or national policy rankings. Attributions under separate assumption cases are not uncertainty bounds on a single unknown allocation.

## Stage-cap sensitivity: a model comparison, not a correction

Static source inspection found that uncertain-supply node names are reached by the source function's empty-suffix branch, which uses its final-stage cap entry. The separately registered alternative assigns raw uncertainty nodes the mining cap and refined uncertainty nodes the refining cap. All other source network rules remain.

Of 1,280 mineral/group cases, **66 change** beyond 1e-9:

| Pair | Changed groups out of 256 |
|---|---:|
| LFP–lithium | 0 |
| NMC–lithium | 24 |
| NMC–cobalt | 12 |
| NMC–nickel | 2 |
| NMC–manganese | 28 |

The largest per-mineral difference is NMC–cobalt for South Korea alone: released extreme index 100%, alternative 27.080169%, a 72.919831-point difference. This is not evidence that South Korea's real supply-chain risk fell by that amount.

The strong composite control matters: once the maximum over all four NMC minerals is applied, **only one of 256 groups changes**, with a maximum composite difference of 14.922370 points. LFP remains unchanged. The large mineral-specific changes mostly do not change the bottleneck-defined composite index.

The alternative adds per-node stage restrictions and therefore cannot increase the optimized maximum except numerical tolerance. Lower values are partly by construction. It does not enforce shared uncertainty budgets across nodes, is not asserted to implement every physical constraint in SI Table 6, and is not established as a more accurate bound. The application labels it as authored sensitivity throughout.

## Verification and preservation

Protocol commit `7744d6c`; complete runner, inputs and independent LP checker frozen at `9bb8433`, with additional independent attribution/application checks specified at `7530858` before aggregate outcomes were inspected. The first full run completed all 6,400 cells in about 171 seconds, with no source execution failure. First outputs are preserved at `e678984`; source pandas deprecation warnings are retained.

The independent checker imports neither the source functions nor the runner. It reconstructs all network cases, solves LPs, checks capacity/conservation and matching cut capacity, and independently reconstructs proportional routing. All 6,400 values agree within 4.45e-16 in index units. Maximum certificate capacity/conservation/cut residuals are below 2.23e-16 in normalized units. The independent summary and permutation checker also passes.

The source's raw trade aggregation, conversion factors and production assumptions were not reestimated. We used four released processed files, all of which have unique edges and finite nonnegative capacities. This is not a full raw-data reproduction. The source and dependency versions are pinned; all first results and registered methods remain preserved.

## Source interpretation and limits

Cheng, Fuchs, Karplus and Michalek (2024), Nature Communications 15, 2143, DOI10.1038/s41467-024-46418-1, with the 2025 correction DOI10.1038/s41467-025-61370-4. Corrected Figure 4e reports 78% for proportional China involvement in NMC–lithium, distinct from the overall NMC composite near 80%. The released calculations reproduce the source-defined quantities rather than treating rounded plot labels as exact targets.

Historical 2020 flows do not estimate present supplier conditions, disruption probabilities, prices, stockpile responses, market equilibrium or new capacity. Production-data accuracy is assumed in the source; its uncertainty cases do not cover all production measurement error. Proportional and known-trade extrema use different treatments of missing trade, so the proportional value can exceed the known-trade maximum. These are distinct model cases, not a confidence interval.
