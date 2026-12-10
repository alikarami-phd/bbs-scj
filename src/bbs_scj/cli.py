"""Command-line interface for the BBS & SCJ Supervisory Diagnostic Engine."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Optional

from . import __version__
from .ai_tools import get_tool_schemas
from .engine import load_benchmark_dataset, run_threshold_sensitivity, score_csv_panel


def _format_table(results: List[Dict[str, Any]]) -> str:
    lines = []
    for r in results:
        lines.append(
            f"{r['name']:<40} | BBS={r['bbs_composite']:5.1f} | ACFE-W={r['acfe_weighted_bbs']:5.1f} "
            f"| Red={r['red_proxy_count']}/4 | P2Gap={r['p2_gap']:+5.1f} | {r['supervisory_tier']}"
        )
    return "\n".join(lines)


def _format_markdown(results: List[Dict[str, Any]]) -> str:
    header = "| Institution | Entity | BBS | ACFE-W | Red | P2 Gap | Tier |"
    sep = "| --- | --- | ---: | ---: | :---: | ---: | --- |"
    rows = [
        f"| {r['name']} | {r['entity_type']} | {r['bbs_composite']:.1f} | "
        f"{r['acfe_weighted_bbs']:.1f} | {r['red_proxy_count']}/4 | "
        f"{r['p2_gap']:+.1f} | {r['supervisory_tier']} |"
        for r in results
    ]
    return "\n".join([header, sep, *rows])


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="bbs-scj",
        description="Open Behavioral Balance Sheet (BBS) & SCJ Supervisory Batch Scorer (v2.0.0)",
    )
    parser.add_argument("csv_file", nargs="?", type=Path, help="Path to CSV panel file to score")
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Score the bundled 12-case Global Behavioral Failure Dataset (GBFD v2.0)",
    )
    parser.add_argument(
        "--format",
        choices=("table", "json", "markdown"),
        default="table",
        help="Console output format (default: table)",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Optional path to write JSON diagnostics output",
    )
    parser.add_argument(
        "--sensitivity",
        action="store_true",
        help="Run Red Zone threshold sensitivity check (65 / 70 / 75) on the selected panel",
    )
    parser.add_argument(
        "--export-ai-schemas",
        choices=("openai", "gemini", "mcp"),
        default=None,
        help="Print JSON-Schema tool declarations for executive AI / agentic frameworks and exit",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    args = parser.parse_args(argv)

    if args.export_ai_schemas:
        print(json.dumps(get_tool_schemas(args.export_ai_schemas), indent=2))
        return 0

    if not args.benchmark and args.csv_file is None:
        parser.error("Provide a CSV file path or pass --benchmark (or --export-ai-schemas).")

    if args.csv_file is not None and not args.csv_file.is_file():
        print(f"Error: CSV file not found: {args.csv_file}", file=sys.stderr)
        return 2

    if args.sensitivity:
        summary = run_threshold_sensitivity(None if args.benchmark else args.csv_file)
        if args.json_out:
            args.json_out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
            print(f"Wrote threshold sensitivity report to {args.json_out}")
        else:
            print(json.dumps(summary, indent=2))
        return 0

    results = load_benchmark_dataset(scored=True) if args.benchmark else score_csv_panel(args.csv_file)

    if args.json_out:
        args.json_out.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"Wrote {len(results)} institutional diagnostics to {args.json_out}")
        return 0

    if args.format == "json":
        print(json.dumps(results, indent=2))
    elif args.format == "markdown":
        print(_format_markdown(results))
    else:
        print(_format_table(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
