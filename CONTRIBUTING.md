# Contributing to `bbs-scj`

We welcome contributions from central bankers, Pillar 2 SREP examiners, risk practitioners, and academic researchers.

## How to Contribute
1. **Report Issues or Calibration Suggestions:** Open a GitHub Issue describing the supervisory use case, jurisdictional calibration question, or bug.
2. **Submit Code or Additional Archival Benchmark Cases:**
   - Fork the repository and create a feature branch.
   - Ensure all unit tests pass locally via `pytest -v`.
   - Submit a Pull Request referencing official public post-mortem documentation for any new benchmark case.

## Running Tests Locally
```bash
pip install -e ".[dev]"
pytest -v
```
