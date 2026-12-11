---
title: 'bbs-scj: A Zero-Dependency Python Engine, Offline Browser Interface, and Auditable Benchmark Suite for Behavioral Balance Sheet and Pillar 2 Supervisory Diagnostics'
tags:
  - Python
  - banking supervision
  - behavioral balance sheet
  - financial stability
  - Pillar 2 SREP
  - risk governance
  - AI governance
authors:
  - name: Ali Karami
    orcid: 0009-0009-7251-4194
    corresponding: true
    affiliation: 1
  - name: Soroush Heydarpour
    affiliation: 1
  - name: Fatemeh Mosaddegh
    affiliation: 1
affiliations:
  - name: Risk Management Department, Central Bank of Iran, Tehran, Iran
    index: 1
date: 11 December 2026
bibliography: paper.bib
---

# Summary

`bbs-scj` (v2.1.1) is a zero-dependency Python 3 software package, command-line batch scorer, deterministic AI tool-calling adapter, air-gapped offline HTML interface, and 12-case archival benchmark suite that operationalizes the **Behavioral Balance Sheet (BBS)** and **Strategic Continuation Justifiability (SCJ)** supervisory diagnostic framework [@karami2026toolkit]. Designed for central bankers, Pillar 2 Supervisory Review and Evaluation Process (SREP) examiners, chief risk officers, and financial-stability researchers, `bbs-scj` maps four auditable institutional governance inputs—quarterly risk-limit overrides (`LOI`), Asset-Liability Committee (ALCO) remediation delays (`CRD`), unresolved escalated warning ratios (`V_WR`), and board signal latency (`tau_IS`)—into deterministic `0–100` scores, Epistemic Event Horizon (EEH) flags, Proposition P2 strategic continuation trap alerts, executive-override sensitivity checks, threshold stability diagnostics, and structured `0–30 / 30–90` day supervisory remediation checklists.

# Statement of Need

Conventional prudential monitoring and stress testing rely heavily on statutory accounting and market metrics such as Common Equity Tier 1 (CET1), the Liquidity Coverage Ratio (LCR), and the Net Stable Funding Ratio (NSFR). Yet official post-mortem inquiries of major banking failures—including Silicon Valley Bank and Credit Suisse (2023)—show that statutory capital ratios can remain compliant while internal governance breakdown, unaddressed supervisory warnings, and delayed board escalation accumulate [@fed2023svb; @finma2023cs].

Despite growing regulatory emphasis on risk culture and supervisory modernization [@fsb2026modernisation], examiners and researchers lack an open, deterministic, air-gapped software tool that records and tests structured governance judgments reproducibly without sending confidential supervisory data to external cloud servers. Furthermore, as supervisory agencies explore large language models (LLMs), delegating quantitative risk scoring directly to generative models creates arithmetic hallucination risks. `bbs-scj` addresses this gap by separating deterministic scoring from narrative extraction: every calculation runs locally with strict input validation, canonical Python-to-HTML parity, and JSON-Schema tool-calling adapters.

# State of the Field and Comparison with Existing Software

Existing open-source quantitative finance libraries—such as `QuantLib` [@quantlib], `Riskfolio-Lib`, `PyPortfolioOpt`, and `statsmodels` [@seabold2010statsmodels]—excel at derivative pricing, portfolio optimization, and econometric estimation, but none encode institutional governance logs, Pillar 2 remediation delays, or strategic continuation-justification rules. In supervisory practice, behavioral risk assessments are typically performed in ad hoc internal spreadsheets with unversioned formulas and non-reproducible narrative memos. `bbs-scj` fills this specific methodological niche by providing (i) a version-controlled, zero-dependency scoring engine with explicit boundary validation (`NaN`/infinity rejection), (ii) a single canonical rule specification verified bit-for-bit across both Python and an air-gapped browser interface, and (iii) an auditable end-to-end document-to-verdict trace (`examples/svb_end_to_end_audit.md`) that independent reviewers can replicate without author assistance.

# Software Architecture and Design Decisions

`bbs-scj` is implemented as a PEP 561-typed, zero-dependency Python 3.9+ package (`src/bbs_scj/`) paired with an air-gapped HTML interface (`app/BBS_SCJ_Supervisory_Diagnostic_Toolkit_v2.1.1.html`), bundled benchmark data (`src/bbs_scj/data/`), worked audit examples (`examples/`), and an automated `pytest` + Node.js parity suite (`tests/`). Four core architectural choices govern the implementation:

1. **Zero Runtime Dependencies and True Air-Gapped Execution:** Prudential supervisors frequently work inside restricted central-bank networks. Using only the Python standard library and removing all external CDN scripts, stylesheets, and web fonts from the HTML interface (rendering charts via inline SVG) ensures 100% offline execution.
2. **Canonical Python–HTML Rule Parity (`tests/parity_vectors.json`, `tests/test_parity.py`):** Earlier prototypes risked drift between Python and browser implementations. Version 2.1.1 enforces a single canonical specification (`RED >= 70`, `EEH >= 2 Red proxies`, `P2 Trap` whenever `headline_score - scj_score >= 20`, and executive-override sensitivity weights `0.40 / 0.22 / 0.20 / 0.18`). Automated parity tests extract the embedded JavaScript directly from the HTML file and assert exact equality with `bbs_scj.engine.evaluate_institution` across shared boundary vectors.
3. **Strict Defensive Validation & Immutable Results (`DiagnosticResult`):** All numeric inputs reject booleans, `NaN`, and non-finite values with explicit `ValueError` exceptions so corrupted supervisory feeds can never silently default to a Green rating.
4. **Deterministic AI Tool-Calling Adapter (`ai_tools.py`):** Exposes JSON-Schema tool definitions (`get_tool_schemas`) and a safe dispatcher (`dispatch_tool_call`) compatible with OpenAI Tools, Google Gemini Function Calling, and Model Context Protocol (MCP) servers, keeping all arithmetic strictly inside deterministic Python code.

# Evidence Tiers, Sensitivity Profile, and Interoperability

To maintain strict scientific transparency, `bbs-scj` explicitly distinguishes three separate evidence tiers rather than conflating them:

1. **Bundled 12-Case Archival & Illustrative Benchmark (`GBFD v2.0`):** Bundles 8 historical bank failures (Silicon Valley Bank, Credit Suisse, First Republic, Signature Bank, Banco Popular Espanol, Northern Rock, Lehman Brothers, Washington Mutual), 2 non-bank/central-bank policy archetypes (Reserve Bank of Australia Yield Curve Control [@rba2022ycc]; UK 2022 LDI episode [@boe2022fsr]), and 2 explicitly illustrative cases (regional ALCO stress review and healthy Pillar 2 SREP control). Automated threshold-sensitivity checks (`bbs-scj --sensitivity`) verify stability across Red Zone thresholds (`65 / 70 / 75`).
2. **End-to-End Auditable Worked Example (`examples/svb_end_to_end_audit.md`):** Demonstrates the full reproducible chain from the Federal Reserve Board's April 2023 SVB Review (exact section/page locators) to raw observables (`compute_proxies_from_observables`), 0–100 proxy scores (`82, 88, 79, 85` and `headline/scj = 86/30` matching `GBFD-01`), and identical Python/HTML alerts. Separate external empirical studies (e.g., multi-bank historical panel regressions) are intentionally excluded from this software paper's core reproducibility claims.
3. **Executive-Override Sensitivity Profile & Companion Observatory Interoperability:** The `override_weighted_bbs` profile (`0.40 / 0.22 / 0.20 / 0.18`) is a **sensitivity analysis** assigning higher weight to executive limit overrides—motivated qualitatively by the $7.65\times$ owner/executive versus employee median fraud-loss disparity reported by ACFE [@acfe2024]—rather than an econometric calibration. Users integrating `bbs-scj` with the companion prospective pilot package `bbs-observatory` (`v1.0.0`, Zenodo DOI `10.5281/zenodo.25060426`) must note the explicit scale convention: in `bbs-scj`, `scj_score` (`0–100`) measures *positive continuation-justification strength* (higher = stronger), whereas in `bbs-observatory`, `bbs_scj_score` (`0–100`) measures *composite governance weakness* (higher = weaker, combining all four BBS dimensions plus an 8-state SCJ deficit).

# Research Impact Statement

`bbs-scj` provides an immediately usable, reproducible computational foundation for central-bank Pillar 2 SREP teams, financial-stability researchers, and banking-governance educators seeking to audit managerial override patterns alongside traditional capital metrics. Both the software archive (`10.5281/zenodo.25021020`) and its companion pre-registered prospective observatory protocol (`10.5281/zenodo.25060426`) are openly licensed under MIT to enable independent cross-jurisdictional replication and falsification testing.

# AI Usage Disclosure

Large language model assistants were used to assist with software refactoring, documentation drafting, and test-case scaffolding during development. All methodological specifications, supervisory rules, benchmark encodings, and final code/manuscript text were reviewed, verified against automated Python and JavaScript parity tests, and approved by the human authors, who retain full responsibility for the software and paper.

# Acknowledgements

The views expressed in this software and accompanying paper are solely those of the authors in an independent academic and research capacity and do not necessarily represent the official views of the Central Bank of Iran.

# References
