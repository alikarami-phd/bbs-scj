# Unified Auditable Worked Example: Silicon Valley Bank (GBFD-01, 2023)

This worked example unifies the `GBFD-01` benchmark row (`global_behavioral_failure_dataset_v2.csv`), the Python engine, and the offline HTML preset under **one single coding** (`headline_score = 86.0`, `scj_score = 30.0`, `p2_gap = 56.0`), and explicitly separates **directly observed Federal Reserve facts** from **coder-assigned 0-100 benchmark scores**.

## 1. Primary Public Source
- **Document:** Board of Governors of the Federal Reserve System, *Review of the Federal Reserve's Supervision and Regulation of Silicon Valley Bank* (April 28, 2023), plus SVB Financial Group FY2022 Form 10-K.
- **Public URL:** `https://www.federalreserve.gov/publications/files/svb-review-20230428.pdf`

## 2. Transparent Separation: Observed Document Facts vs. Coder-Assigned Benchmark Scores

| Dimension | Exact Public Source Locator | Directly Observed Public Fact (Verbatim / Countable) | Coder-Assigned 0-100 Benchmark Score (Uncertainty Band) | Implied Observable Equivalent (for Software Mapping) |
| :--- | :--- | :--- | :---: | :--- |
| **LOI** (Limit Override Index) | Fed Review (2023), Sec. 2 & pp. 24-27 | Repeated breaches of internal NII and EVE interest-rate risk limits addressed by relaxing model assumptions rather than cutting duration exposure. *(No exact quarterly exception count table is published in the public report.)* | **82.0** *(coder judgment; range 75-90)* | `6.56` effective exceptions/qtr (`min(100, (6.56/8)*100) = 82.0`) |
| **CRD** (ALCO Remediation Delay) | Fed Review (2023), pp. 21-29 | Prolonged remediation delay while operating without a permanent Chief Risk Officer from **April 2022 to January 2023** (~9 months / ~270 calendar days vacancy). | **88.0** *(coder judgment; range 80-95)* | `158.4` days median delay (`min(100, (158.4/180)*100) = 88.0`) |
| **V_WR** (Unresolved Warning Ratio) | Fed Review (2023), pp. 3-5, 31-35 | **31 open supervisory findings** (MRAs and MRIAs) unresolved at failure (~3x peer median). *(The public report states the open count of 31, not the internal denominator of total aged >60d escalations.)* | **79.0** *(coder judgment; range 72-86)* | `79.0%` unresolved ratio (`min(100, 79.0) = 79.0`) |
| **tau_IS** (Board Signal Latency) | Fed Review (2023), pp. 24-28 | Delayed unfiltered escalation of severe unrealized HTM losses and uninsured deposit concentration to binding Board action. | **85.0** *(coder judgment; range 78-92)* | `76.5` days latency (`min(100, (76.5/90)*100) = 85.0`) |
| **Headline vs. SCJ** | SVB FY2022 10-K & Fed Review (2023) | Statutory **CET1 = 12.05%** remained compliant (`headline_score = 86.0`), while continuation lacked a binding stop-loss cap and dated Board exit trigger (`scj_score = 30.0`). | **Gap = +56.0** (`86.0 - 30.0`) | Matches `GBFD-01` row identically (**P2 Trap ACTIVE**) |

## 3. Exact Reproducible Command
Run `python3 examples/svb_end_to_end_audit.py` or click **SVB (2023 GBFD-01)** in `app/BBS_SCJ_Supervisory_Diagnostic_Toolkit_v2.1.1.html`. Both interfaces return identically:
- `bbs_composite = 83.50`
- `override_weighted_bbs = 83.26`
- `p2_gap = 56.0` (`p2_trap = True`)
- `supervisory_tier = "RED_EEH_BREACHED"`
