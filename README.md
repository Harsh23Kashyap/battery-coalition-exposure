# Crossed Paths

An interactive country-group exposure desk and a complete finite study of overlap in a released battery-material supply-chain model.

[Review desk](https://harsh23kashyap.github.io/battery-coalition-exposure/) · [Findings](FINDINGS.md) · [Prospective protocol](PROTOCOL.md)

For South Africa, Australia and Japan together, the NMC proportional source-defined index is 64.23%. Adding individual indices and clipping at 100% gives 100%, an overstatement of 35.77 percentage points. This is the registered worst clipped-sum error within the complete eight-country cohort, not an observed disruption. The largest-singleton shortcut has a smaller worst error but a larger mean error across the cohort; neither wins on both criteria.

## What was done

- Read the main article, full 41-page supplement and 2025 correction, plus both complete analysis scripts. Coverage and exclusions are stated in PAPER_NOTES.md; no full peer-review-file or raw-trade-file reading claim.
- Executed unchanged source calculation function bodies on all 256 country subsets, five chemistry/mineral pairs and four source assumptions: 5,120 values.
- Added a separately registered stage-cap sensitivity: 1,280 more values. Only one of 256 NMC composite groups changes after taking the source's maximum over its four mineral indices. Lower values do not establish lower physical risk or a validated correction.
- Independently reconstructed all 6,400 values using graph/LP and routing calculations, including primal/capacity/conservation/matching-cut certificates.
- Checked the summary and all conditional Shapley allocations against 1,096,010 enumerated permutations.
- Built a reviewer application with country toggles, distinct assumption cases, real flow context, finite stage trace, conditional attribution, inspectable numerical certificates, private notes and local exports.

This is not a new max-flow or Shapley algorithm, a current risk rating, a supply equilibrium forecast, a probability estimate or a policy recommendation. It is a historical-model sensitivity and a useful way to inspect joint exposure. No new survey, production or price data were collected.

## Reproduce

The first source run used Python 3.11.14, NumPy 1.26.4, pandas 2.2.3, SciPy 1.13.1. The upstream source used Python 3.9.7. Project-local dependencies preserve the source's legacy single-Series-to-float conversion; deprecation warnings are retained in results/first-run-warnings.txt.

```sh
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python check_release.py
node study/check_browser.mjs
```

Run full independent verification in an isolated copy so the first saved scientific reports stay unchanged:

```sh
mkdir -p /tmp/crossed-paths-independent-check
cp -R study inputs results /tmp/crossed-paths-independent-check/
.venv/bin/python /tmp/crossed-paths-independent-check/study/validate.py
.venv/bin/python /tmp/crossed-paths-independent-check/study/analyze.py
.venv/bin/python /tmp/crossed-paths-independent-check/study/check_analysis.py
```

The source runner refuses to overwrite first-cells.jsonl. For a full source replay, make a separate copy/checkout with a fresh empty results directory and run study/run.py. It executes 6,400 cells serially; the first complete run took about 171 seconds on the study machine. Keep first outputs and any failure separate. No fresh source run is needed merely to serve the site.

Serve locally using `python3 -m http.server 4436 --directory website`. The website is static and has no credentials, server-side inference, analytics or external form. Notes stay in local browser storage and are separately identified in exported JSON. The public compressed numerical projection is hash-verified before use.

## Model/source boundaries

Anthony L. Cheng, Erica R. H. Fuchs, Valerie J. Karplus and Jeremy J. Michalek, [Electric vehicle battery chemistry affects supply chain disruption vulnerabilities](https://doi.org/10.1038/s41467-024-46418-1), Nature Communications 15, 2143 (2024), with the [2025 author correction](https://doi.org/10.1038/s41467-025-61370-4). Corrected NMC–lithium figure labels must not be confused with the overall NMC index limited by another mineral.

[Upstream code and processed data](https://github.com/acheng98/ev-battery-chemistry-supply-chain-vulnerabilities/tree/6fbf2a5697dbcb027572f294657c029ea176b39f), pinned at6fbf2a5697dbcb027572f294657c029ea176b39f. Necessary unchanged function bodies and four processed CSVs retain their MIT attribution and notice in UPSTREAM_LICENSE.txt. Our code is MIT. Article/supplement/correction links retain their own licenses; source PDFs and the bulk raw trade files are not republished. Newsreader and Chivo are self-hosted with OFL notices.

All results are conditional on 2020 flows, assumed production accuracy and the source's material mappings. Uncertainty cases use different missing-trade assumptions and are not confidence intervals. NCM in source files is displayed as NMC. Phosphorus is outside the main cohort. The authored stage-cap model adds per-node restrictions, not a complete shared conservation budget; it is not asserted to implement every physical condition in SI Table 6.

## Verification state

Numerical verification is separate from browser behavior, publication and performance. See the saved numerical reports and the campaign's publication evidence for what actually passed. Spoken screen-reader and OS reduced-motion behavior are not inferred from markup or source-code inspection. No messages were sent as part of this project.
