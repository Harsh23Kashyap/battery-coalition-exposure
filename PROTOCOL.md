# Joint exposure in battery-material supply chains

Prospective protocol, 12 December 2026. Freeze this protocol, all numerical inputs, runner and independent checker before calculating vulnerability or coalition outcomes. Source CSVs have been inspected for schema, finite/nonnegative values and duplicate edges only; no vulnerability calculations have run.

## Sources and reading

Anthony L. Cheng, Erica R. H. Fuchs, Valerie J. Karplus and Jeremy J. Michalek, “Electric vehicle battery chemistry affects supply chain disruption vulnerabilities,” Nature Communications15,2143 (2024), DOI10.1038/s41467-024-46418-1, with Author Correction16,5414 (2025), DOI10.1038/s41467-025-61370-4. All639XML-derived main paragraph/caption lines and all1337layout lines of the41-page supplement read. Main-reference bibliography not separately read; peer-review file beyond first40lines and three-page image-only reporting summary not read. Corrected Figure4 and SI pages12,14,18 visually inspected; other plots not digitized. The correction changes Figure4e Li refining23→22% and total80→78%, and adds a rounding note; do not confuse its NMC-lithium correction with the overall NMC80% index driven by other minerals.

Source code/data: acheng98/ev-battery-chemistry-supply-chain-vulnerabilities at6fbf2a5697dbcb027572f294657c029ea176b39f, MIT. Full572-line VulnerabilityCalc.py,791-line SankeyData.py,README and license read. Four released Processed Data CSVs: Lithium67edges, Cobalt143, Nickel109, Manganese121; each edge unique and capacities finite/nonnegative. The alternate Lithium_with_edits file has identical Source/Target/Value triples and only an additional blank column. Use the ordinary named CSV. Do not regenerate production/trade quantities from all raw trade files or claim full data-aggregation reproduction. No 2026 follow-up paper reproduction or current inventory/market forecast.

The paper's vulnerability index measures end-cathode material potentially involving focal countries under fixed2020flows. It is not a disruption probability, expected economic loss, supply equilibrium or estimate of future capacity. The paper already supports country groups and discusses uncertainty. We do not claim those ideas, maximum-flow methods or Shapley attribution as novel.

## Research question and complete fixed cohort

How much overlap is lost when a multi-country exposure report uses the largest singleton index or a clipped sum of singleton indices, and how are joint contributions allocated across that same finite network?

Eight countries, selected from the source's Figure5 and Supplementary Figure7 rather than based on our outcomes, in this fixed bit order:
0China;1Russian Federation;2Congo, Democratic Republic of the;3South Africa;4Australia;5Japan;6Korea, Republic of;7United States of America.

Enumerate all256subsets, including empty/full. Five source chemistry/mineral pairs: LFP–Lithium, NCM–Lithium, NCM–Cobalt, NCM–Nickel, NCM–Manganese. Four released definitions: proportional, minimum, maximum known trade, extreme maximum including missing/indirect trade. Total5120source index cells. Preserve NCM source spelling; display NMC with an explanatory alias. For NMC composite take the maximum of its four mineral indices separately for each same country group and same uncertainty rule, following the source's Leontief assumption. LFP composite equals its lithium index; phosphorus remains excluded from the main study as in the source because its regional-only data do not support the same geography.

Every source cell must execute the unchanged pinned function bodies with their actual inputs. Exclude only plotting/heavy unused imports via AST extraction and supply declared pandas/numpy/constants/PRINT flags. Use a project-local Python3.11 environment with NumPy1.26.4, pandas2.2.3, SciPy1.13.1; pandas2 preserves the source's float(single-rowSeries) conversion with its deprecation warning retained. Source ran Python3.9.7; version differences are explicit. No source function edits or silent dependency patching. A technical exception stops the attempt, preserves completed/failed records, and requires an explicit documented repair before a resumed attempt. No dropping inconvenient country groups or changing cohort after outcomes.

## Comparisons and registered primary endpoint

For every composite chemistry, rule and group S, compare:
- exact source group index v(S);
- strongest-singleton shortcut max_i∈S v({i}), zero for empty;
- clipped-sum shortcut min(1,sum_i∈S v({i})).

Primary descriptive endpoint: worst absolute clipped-sum error over all247NMC proportional groups of size>=2 (256 minus empty minus8singletons). Also report mean absolute and signed error, the maximizing group's identity, strongest-singleton errors, every case, and both chemistries/four definitions. Tie to1e-10, select lowest mask for tied extrema. No confidence interval is justified: this is a complete finite cohort conditional on fixed historical inputs, not sampled disruptions. Source results are the reference definition, not observed ground truth. Exact recomputation cannot establish a better real-world risk detector.

Compute exact Shapley attribution separately for each of the eight composite chemistry/rule games, using all subsets and factorial weights. Verify efficiency sum_i(phi_i)=v(all)-v(empty), every marginal, dummy checks when applicable, and retain negative contributions if any arise rather than clamping. Compare singleton ranking and leave-one-out marginal ranking, with stable bit-order ties. These are alternative attribution conventions, not empirically adjudicated importance labels. Attribution for different minimum/maximum games is not a guaranteed uncertainty interval for a common unknown allocation; do not display it that way. No causal responsibility or national policy recommendation.

## Separately registered stage-cap sensitivity

Static source inspection shows get_max_flow tries suffixes mine/ref_poss/ref/cath_poss/empty. Uncertain nodes named exactly as the ACRO strings are reached through the empty suffix, so their direct source capacity is limited by the final max_dep entry even when they represent raw or refined uncertainty. This is a source-code observation, not yet a runtime finding or proof that the original published uncertainty bounds are invalid.

Construct an alternative, explicitly authored stage-cap model for the extreme maximum only: Unknown Raw Material Source_mine and Trade from countries with no mining use max_dep[0]; Unaccounted for Additional Refining Production, Trade from countries with no refining and Missing Refined Material Trade use max_dep[2]. Preserve all other released graph-construction rules and capacities. This is1280additional pair/group values, with512composite chemistry/group summaries. It adds per-node stage restrictions but NOT shared conservation budgets across uncertain nodes. It is not asserted to implement every detail of SI Table6, a validated tighter physical bound, or a correction. No performance/accuracy advantage claim from lower values by construction.

Report source-minus-alternative value for every cell, counts changed within1e-9, per-pair extrema and original four-country Figure5 cases. Report zeros as prominently as changes. Added restrictions should not increase a max flow; independently test, and retain any discrepancy as a failure. Supply a min-cut or primal/dual LP certificate for the alternative graph so readers can inspect what binds. Because source cap functions pool several production quantities, physical interpretation remains conditional; do not turn this into new economic mitigation results.

## Independent validation before publication

The independent checker must not import the runner or upstream max-flow/DFS/calculation functions. Parse input CSVs independently, derive graph topology through explicit adjacency/reachability rather than source pandas loops, and solve the source maximum/minimum networks with a linear-programming formulation and SciPyHiGHS. Verify all5120source cells (proportional via independent topological probability recursion; capacity cases via LP), plus all1280stage-cap cases. Independently check primal edge capacities, conservation, objective and a matching cut/dual bound to numerical tolerance1e-7fraction or1e-6absolute material units as appropriate; record residuals, not merely solver success.

Check all composite max-over-minerals, shortcut errors, extrema, full Shapley sums/marginals and rankings independently. Confirm frozen file hashes and all public projections. Edge/table material units differ: never add lithium tonnage to nickel tonnage. Retain first output, source warnings, failures and any unsupported condition. If an original source calculation fails, do not manufacture a source score using our independent solver; mark the failed evidence state and explicitly amend only technical wrappers before continuation. No new inference, paid API, email or Gmail access.

## Useful application and publication boundary

Build an interactive joint-exposure review desk from the actual saved complete results. Eight country toggles, chemistry and uncertainty-case controls; display exact joint exposure beside largest-singleton/clipped-sum shortcuts, source-bound flow or cut figure and Shapley attribution. Let readers switch the separately authored stage-cap sensitivity and inspect which uncertainty caps bind. Supply finite user-triggered propagation animation and static reduced-motion steps, private review notes and export of selected countries, assumptions, actual numerical source record and limitations. No current supplier certification, financial advice, probability forecast or claim of newly measured production. Keep methodological details progressively disclosed and the key result/action first.

Publish own code and the necessary MIT source/processed inputs with notices; link article/SI/correction rather than gratuitously redistribute all source PDFs or raw files. Test desktop/phone/keyboard/data recovery and actual export, then GitHubCI/actual Pages artifact/hosted bytes and native hosted application before marking published. Manual speech/OS-motion/performance gaps must be stated rather than inferred from structural tests.
