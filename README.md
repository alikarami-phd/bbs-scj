# `bbs-scj` (Version 2.1.1)

**Open Behavioral Balance Sheet (BBS) & Strategic Continuation Justifiability (SCJ) Supervisory Diagnostic Engine, Agentic AI Tooling Adapter, and Global 12-Case Behavioral Failure Dataset (GBFD v2.0)**

- **Permanent Zenodo Archive (All Versions Concept DOI):** `10.5281/zenodo.25021020`
- **Version 1.1.0 Release DOI:** `https://doi.org/10.5281/zenodo.25021021`
- **Lead Author:** Ali Karami, Ph.D. ([ORCID: 0009-0009-7251-4194](https://orcid.org/0009-0009-7251-4194))
- **Co-Authors:** Soroush Heydarpour & Fatemeh Mosaddegh
- **License:** MIT License (Source Code) | CC-BY-4.0 (Benchmark Dataset & Documentation)

## Quick Start

```bash
# Install locally or from PyPI (once published)
pip install -e .

# Run built-in 12-case global crisis benchmark directly from CLI
bbs-scj --benchmark

# Export Markdown table or run Red Zone threshold sensitivity (65 / 70 / 75)
bbs-scj --benchmark --format markdown
bbs-scj --benchmark --sensitivity

# Export JSON-Schema tool declarations for Gemini, OpenAI, or MCP AI agents
bbs-scj --export-ai-schemas gemini
```

## Python API & Executive AI Example

```python
from bbs_scj import (
    compute_proxies_from_observables,
    evaluate_institution,
    audit_ai_credit_governance,
    get_tool_schemas,
)

proxies = compute_proxies_from_observables(
    limit_overrides_per_quarter=6.5,
    alco_remediation_delay_days=150,
    unresolved_warning_ratio_pct=78,
    signal_latency_days=75,
)

result = evaluate_institution(
    name="Regional Bank Example",
    **proxies,
    scj_score=32.0,
    headline_score=84.0,
    entity_type="commercial_bank",
    cet1_pct=12.4,
)
print(result["verdict"])

# Register deterministic supervisory tools with Gemini / OpenAI / MCP agents
tool_declarations = get_tool_schemas("gemini")
```

## Repository Structure
- `src/bbs_scj/` — Zero-dependency, PEP 561-typed Python 3 diagnostic engine (`engine.py`), executive AI tool-calling adapter (`ai_tools.py`), CLI (`cli.py`), and bundled dataset (`data/`)
- `data/` — Global 12-Case Behavioral Failure & Supervisory Benchmark Dataset (`GBFD v2.0`, CSV & JSON)
- `app/` — 100% offline interactive browser diagnostic toolkit (HTML)
- `tests/` — Comprehensive automated `pytest` verification suite
- `paper/` — Official *Journal of Open Source Software (JOSS)* manuscript (`paper.md` + `paper.bib`)
- `.github/workflows/tests.yml` — Continuous Integration workflow for GitHub Actions (Python 3.9–3.13)

## Running Tests

```bash
pip install -e ".[dev]"
pytest -v
```

*Disclaimer: Developed in an independent academic and research capacity; views expressed do not necessarily represent the official position of the Central Bank of Iran.*

## Scale Convention Warning (`bbs-scj` vs. `bbs-observatory`)
- In **`bbs-scj`**, `scj_score` (0-100) measures **positive continuation-justification strength** (higher = stronger governance justification).
- In **`bbs-observatory`**, `bbs_scj_score` (0-100) measures **composite governance weakness** (higher = weaker governance, combining 4 BBS dimensions [0-60] + 8-state SCJ deficit [0-40]).
- Never feed `bbs_scj_score` directly into `scj_score`.

## End-to-End Worked Example & Python-HTML Parity
- See `examples/svb_end_to_end_audit.md` and `examples/svb_end_to_end_audit.py` for a complete document-to-verdict trace for Silicon Valley Bank (2023).
- Run `pytest` to verify both Python unit tests and bit-for-bit parity against the 100% air-gapped HTML interface (`app/BBS_SCJ_Supervisory_Diagnostic_Toolkit_v2.1.html`).
