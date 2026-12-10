---
title: 'bbs-scj: An Open-Source Python Engine, Agentic Tooling Adapter, and Global Benchmark Dataset for Behavioral Balance Sheet and Pillar 2 Supervisory Diagnostics'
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
date: 10 December 2026
bibliography: paper.bib
---

# Summary

`bbs-scj` is a zero-dependency Python 3 software package, command-line batch scorer, executive AI tool-calling adapter, offline browser application, and 12-case archival benchmark dataset that operationalizes the **Behavioral Balance Sheet (BBS)** and **Strategic Continuation Justifiability (SCJ)** supervisory diagnostic framework [@karami2026toolkit]. Designed for central bankers, Pillar 2 Supervisory Review and Evaluation Process (SREP) examiners, chief risk officers, AI risk-governance teams, and financial-stability researchers, `bbs-scj` converts four auditable institutional governance logs—risk-limit overrides, Asset-Liability Committee (ALCO) remediation delays, unresolved risk warnings, and board reporting signal latency—into deterministic early-warning scores (`0–100`), Epistemic Event Horizon (EEH) breach flags, Proposition P2 strategic continuation trap alerts, ACFE-calibrated executive-override sensitivity checks, threshold stability diagnostics, and structured `0–30 / 30–90` day supervisory remediation protocols.

# Statement of need

Conventional prudential supervision and macrofinancial stress testing rely heavily on statutory accounting and market-valuation metrics such as Common Equity Tier 1 (CET1), the Liquidity Coverage Ratio (LCR), and the Net Stable Funding Ratio (NSFR). Yet historical banking failures—from Northern Rock (2007) and Lehman Brothers (2008) to Silicon Valley Bank, Signature Bank, First Republic Bank, and Credit Suisse (2023)—demonstrate that statutory capital ratios remain deceptively compliant long after governance breakdown has locked an institution into an irreversible balance-sheet trajectory [@fed2023svb; @finma2023cs]. In an empirical benchmark of 50 FDIC-failed banks (2001–2023) versus 50 matched survivors, 100% of failed banks still satisfied statutory capital minima at the Epistemic Event Horizon, whereas behavioral governance deterioration surfaced an average of 1.29 years prior to formal regulatory enforcement (2SLS $\hat{\beta} = 0.847$, $p < 0.001$). Similarly, global fraud and governance-failure data from the Association of Certified Fraud Examiners confirm a $7.65\times$ median loss multiplier when senior executives override internal controls [@acfe2024].

Despite growing international attention to risk culture and supervisory modernization [@fsb2026modernisation], researchers and supervisory authorities lack an open, reproducible, auditable software engine that maps observable governance records into standardized early-warning scores without exposing confidential supervisory data to external cloud servers. Moreover, as financial supervisors begin deploying large language models (LLMs) and agentic AI assistants, delegating quantitative risk triage directly to unconstrained generative models introduces arithmetic hallucination risks. `bbs-scj` addresses both gaps by providing a transparent, deterministic, strictly validated Python engine with native JSON-Schema tool-calling adapters that runs 100% locally across commercial banks, central banks, leveraged Non-Bank Financial Intermediaries (NBFIs), and AI-driven credit-governance workflows.

# Software Architecture and Functionality

`bbs-scj` is structured as a lightweight, zero-dependency, PEP 561-typed Python 3.9+ package (`src/bbs_scj/`) accompanied by an offline HTML diagnostic interface (`app/`), a bundled package dataset (`src/bbs_scj/data/`), and an automated `pytest` verification suite (`tests/`):

1. **Deterministic Observable-Input Proxy Calculator (`compute_proxies_from_observables`):** Maps four pre-existing institutional records—quarterly risk-limit overrides (`LOI`), ALCO/Board remediation delay in days (`CRD`), unresolved escalated warning percentage (`V_WR/RPI`), and ground-to-board signal latency in days (`tau_IS`)—into bounded `[0, 100]` scores with strict input validation (rejecting negative counts, `NaN`, and non-finite values so corrupted data can never silently mask as healthy).
2. **Epistemic Event Horizon, SCJ Trap & Threshold Sensitivity Engine (`evaluate_institution`, `DiagnosticResult`, `run_threshold_sensitivity`):** Computes equal-weighted and ACFE-weighted BBS composites, flags an **EEH Breach** whenever $\ge 2$ of 4 proxies enter the Red Zone ($\ge 70$), detects a **Proposition P2 Strategic Continuation Trap** whenever headline compliance exceeds Strategic Continuation Justifiability by $\ge 20$ points, separates entity-specific statutory anchors (`commercial_bank`, `central_bank`, `nbfi`, `ai_governance`), and stress-tests verdict stability across Red Zone threshold perturbations (e.g., `65 / 70 / 75`).
3. **Executive AI & Agentic Tool-Calling Adapter (`ai_tools.py`):** Exposes zero-dependency JSON-Schema tool declarations (`get_tool_schemas`) formatted for OpenAI Tools, Google Gemini Function Calling, and Model Context Protocol (MCP) servers, paired with a safe deterministic dispatcher (`dispatch_tool_call`) and an `audit_ai_credit_governance` helper for algorithmic credit-model override and kill-switch audits.
4. **Bundled Benchmark Loader & Multi-Format CLI (`load_benchmark_dataset`, `bbs-scj`):** Allows supervisors and researchers to score custom CSV panels or run the built-in 12-case benchmark (`bbs-scj --benchmark`), export Markdown/JSON reports, run threshold sensitivity checks (`--sensitivity`), and emit AI tool schemas (`--export-ai-schemas`) directly from the command line.

# Global 12-Case Benchmark Dataset (GBFD v2.0)

To support reproducible cross-jurisdictional research and teaching, `bbs-scj` bundles the **Global Behavioral Failure & Supervisory Benchmark Dataset (GBFD v2.0)** in both CSV and JSON formats (`data/` and `src/bbs_scj/data/`). The dataset encodes 12 landmark supervisory cases grounded in official post-mortem inquiries—eight major bank failures (Silicon Valley Bank, Credit Suisse, First Republic, Signature Bank, Banco Popular Espanol, Northern Rock, Lehman Brothers, and Washington Mutual), one central-bank policy-exit benchmark (Reserve Bank of Australia 2020–21 Yield Curve Control [@rba2022ycc]), one leveraged NBFI liquidity spiral archetype (UK 2022 LDI episode [@boe2022fsr]), one illustrative regional ALCO stress review, and one healthy Pillar 2 SREP control peer. Automated tests verify that all 11 distress benchmarks trigger EEH breach flags while the healthy SREP control remains cleanly in the Green Zone.

# Acknowledgements

The views expressed in this software and accompanying paper are solely those of the authors in an independent academic and research capacity and do not necessarily represent the official views of the Central Bank of Iran.

# References
