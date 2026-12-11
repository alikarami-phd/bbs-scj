# End-to-End Auditable Worked Example: Silicon Valley Bank (2023)

This worked example demonstrates the complete, independently reproducible chain from **public supervisory record** to **raw observable inputs**, **0-100 BBS proxy scores**, and **identical Python + HTML diagnostic verdicts**.

## 1. Primary Public Source
- **Document:** Board of Governors of the Federal Reserve System, *Review of the Federal Reserve's Supervision and Regulation of Silicon Valley Bank* (April 28, 2023).
- **Public URL:** `https://www.federalreserve.gov/publications/files/svb-review-20230428.pdf`

## 2. Document-to-Observable Audit Chain

| BBS Proxy | Public Source Locator | Documented Governance Fact | Raw Observable Coded | Deterministic Formula (`compute_proxies_from_observables`) | Resulting Score |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **LOI** (Limit Override Index) | Fed Review (2023), Sec. 2 & pp. 24-27 | Repeated breaches of internal Net Interest Income (NII) and Economic Value of Equity (EVE) interest-rate risk limits addressed by relaxing model assumptions rather than reducing duration exposure. | `6.56` effective limit exceptions / quarter | `min(100, (6.56 / 8.0) * 100)` | **82.0** |
| **CRD** (ALCO Remediation Delay) | Fed Review (2023), pp. 21-29 | Prolonged delay in remediating formal liquidity and interest-rate risk findings while operating without a permanent Chief Risk Officer (April 2022 - January 2023, >9 months). | `158.4` days median remediation delay | `min(100, (158.4 / 180.0) * 100)` | **88.0** |
| **V_WR** (Unresolved Warning Ratio) | Fed Review (2023), pp. 3-5, 31-35 | 31 open supervisory Matters Requiring Attention (MRAs) and Matters Requiring Immediate Attention (MRIAs) unresolved at failure (~3x peer median). | `79.0%` unresolved escalated warnings (>60d) | `min(100, 79.0)` | **79.0** |
| **tau_IS** (Board Signal Latency) | Fed Review (2023), pp. 24-28 | Delayed unfiltered escalation of severe unrealized HTM losses and uninsured deposit concentration to binding Board action. | `76.5` days ground-to-board signal latency | `min(100, (76.5 / 90.0) * 100)` | **85.0** |
| **Headline vs. SCJ** | SVB FY2022 10-K (CET1 = 12.05%) vs. Fed Review (2023) | Statutory CET1 remained well above minimum (`headline_score = 90.0`), while continuation lacked a quantified stop-loss cap and dated board exit trigger (`scj_score = 24.0`). | `headline = 90.0`, `scj = 24.0` | `p2_gap = 90.0 - 24.0 = 66.0 >= 20` | **P2 Trap ACTIVE** |

## 3. Exact Reproducible Command
Run `python3 examples/svb_end_to_end_audit.py` or click **SVB (2023 Audit)** in `app/BBS_SCJ_Supervisory_Diagnostic_Toolkit_v2.1.html`. Both interfaces return identically:
- `bbs_composite = 83.50`
- `override_weighted_bbs = 83.26`
- `p2_gap = 66.0` (`p2_trap = True`)
- `supervisory_tier = "RED_EEH_BREACHED"`
