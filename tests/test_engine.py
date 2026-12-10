"""Comprehensive automated test suite for bbs-scj (v2.0.0) — JOSS & Enterprise AI standard."""

import io
import json
import math
from pathlib import Path
import tempfile
from contextlib import redirect_stdout

from bbs_scj import (
    ACFE_OVERRIDE_MULTIPLIER,
    DiagnosticResult,
    audit_ai_credit_governance,
    compute_proxies_from_observables,
    dispatch_tool_call,
    evaluate_institution,
    evaluate_institution_typed,
    get_tool_schemas,
    load_benchmark_dataset,
    run_threshold_sensitivity,
    score_csv_panel,
)
from bbs_scj.cli import main as cli_main

DATA_CSV = Path(__file__).resolve().parent.parent / "data" / "global_behavioral_failure_dataset_v2.csv"


def _assert_raises_value_error(fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError:
        return
    raise AssertionError(f"Expected ValueError from {fn.__name__}, but none was raised.")


def test_observable_proxy_calculator_bounds():
    low = compute_proxies_from_observables(0, 0, 0, 0)
    assert all(v == 0.0 for v in low.values())

    high = compute_proxies_from_observables(20, 360, 150, 200)
    assert all(v == 100.0 for v in high.values())

    mid = compute_proxies_from_observables(4, 90, 50, 45)
    assert mid == {"loi": 50.0, "crd": 50.0, "v_wr": 50.0, "tau_is": 50.0}


def test_observable_rejects_negative_and_non_finite():
    _assert_raises_value_error(compute_proxies_from_observables, -1, 10, 10, 10)
    _assert_raises_value_error(compute_proxies_from_observables, 1, -5, 10, 10)
    _assert_raises_value_error(compute_proxies_from_observables, float("nan"), 10, 10, 10)
    _assert_raises_value_error(compute_proxies_from_observables, 1, float("inf"), 10, 10)
    _assert_raises_value_error(compute_proxies_from_observables, True, 10, 10, 10)


def test_evaluate_rejects_nan_inf_and_invalid_entity_type():
    _assert_raises_value_error(evaluate_institution, "Bad NaN", float("nan"), 50, 50, 50, 50, 50)
    _assert_raises_value_error(evaluate_institution, "Bad Inf", 50, float("inf"), 50, 50, 50, 50)
    _assert_raises_value_error(evaluate_institution, "Bad Entity", 50, 50, 50, 50, 50, 50, entity_type="unknown_bank")
    _assert_raises_value_error(evaluate_institution, "   ", 50, 50, 50, 50, 50, 50)


def test_commercial_bank_without_cet1_does_not_fallback_to_ai():
    res = evaluate_institution("Bank No CET1", 30, 30, 30, 30, 75, 78, entity_type="commercial_bank", cet1_pct=None)
    assert "Commercial Bank" in res["statutory_anchor"]
    assert "AI" not in res["statutory_anchor"]


def test_eeh_breach_and_p2_trap_detection():
    res = evaluate_institution(
        name="Test Duration Shock Bank",
        loi=82,
        crd=88,
        v_wr=79,
        tau_is=85,
        scj_score=30,
        headline_score=86,
        entity_type="commercial_bank",
        cet1_pct=12.05,
    )
    assert res["eeh_breached"] is True
    assert res["red_proxy_count"] == 4
    assert res["p2_trap"] is True
    assert res["p2_gap"] == 56.0
    assert res["supervisory_tier"] == "RED_EEH_BREACHED"
    assert "CET1 12.05%" in res["statutory_anchor"]


def test_amber_watch_via_composite_and_via_p2_trap():
    amber_comp = evaluate_institution("Amber Composite", 55, 50, 48, 45, 65, 70)
    assert amber_comp["supervisory_tier"] == "AMBER_ELEVATED"
    assert amber_comp["eeh_breached"] is False

    amber_trap = evaluate_institution("Amber P2 Trap", 25, 25, 25, 25, 40, 75)
    assert amber_trap["p2_trap"] is True
    assert amber_trap["supervisory_tier"] == "AMBER_ELEVATED"


def test_healthy_control_remains_green():
    res = evaluate_institution(
        name="Healthy Peer",
        loi=16,
        crd=21,
        v_wr=18,
        tau_is=20,
        scj_score=84,
        headline_score=78,
        entity_type="commercial_bank",
        cet1_pct=14.20,
    )
    assert res["eeh_breached"] is False
    assert res["p2_trap"] is False
    assert res["supervisory_tier"] == "GREEN_ALIGNED"


def test_entity_agnostic_anchor_separation_all_four_types():
    cb = evaluate_institution("Central Bank", 38, 76, 62, 75, 34, 80, entity_type="central_bank")
    nbfi = evaluate_institution("Leveraged NBFI", 64, 84, 72, 82, 29, 77, entity_type="nbfi")
    ai = evaluate_institution("Credit AI", 80, 75, 60, 50, 35, 85, entity_type="ai_governance")
    assert "Central Bank" in cb["statutory_anchor"]
    assert "NBFI" in nbfi["statutory_anchor"]
    assert "AI Model-Governance" in ai["statutory_anchor"]
    assert cb["eeh_breached"] is True
    assert nbfi["eeh_breached"] is True
    assert ai["eeh_breached"] is True


def test_typed_dataclass_result_serialization():
    typed = evaluate_institution_typed("Typed Bank", 72, 74, 40, 45, 35, 80, cet1_pct=11.5)
    assert isinstance(typed, DiagnosticResult)
    parsed = json.loads(typed.to_json())
    assert parsed["name"] == "Typed Bank"
    assert parsed["eeh_breached"] is True


def test_acfe_override_weighting_sensitivity():
    high_override = evaluate_institution("High Override", 95, 40, 40, 40, 50, 60)
    assert high_override["acfe_weighted_bbs"] > high_override["bbs_composite"]
    assert high_override["acfe_override_multiplier"] == ACFE_OVERRIDE_MULTIPLIER


def test_global_12_case_dataset_panel_scoring_and_bundled_loader():
    from_file = score_csv_panel(DATA_CSV)
    from_pkg = load_benchmark_dataset(scored=True)
    raw_pkg = load_benchmark_dataset(scored=False)
    assert len(from_file) == 12
    assert len(from_pkg) == 12
    assert len(raw_pkg) == 12
    assert from_file == from_pkg
    breached = [r for r in from_pkg if r["eeh_breached"]]
    green = [r for r in from_pkg if r["supervisory_tier"] == "GREEN_ALIGNED"]
    assert len(breached) == 11
    assert len(green) == 1
    assert green[0]["name"] == "Healthy Pillar 2 SREP Peer (Control)"


def test_threshold_sensitivity_analysis():
    report = run_threshold_sensitivity(None, red_thresholds=(65.0, 70.0, 75.0))
    assert report["total_institutions"] == 12
    assert report["thresholds_tested"] == [65.0, 70.0, 75.0]
    assert report["by_threshold"]["70"]["eeh_breached_count"] == 11
    assert report["verdict_stability_pct"] >= 80.0
    assert math.isfinite(report["verdict_stability_pct"])


def test_ai_credit_governance_audit():
    res = audit_ai_credit_governance(
        system_name="Retail Credit Scoring LLM v4",
        manual_override_rate_per_quarter=7.0,
        model_drift_remediation_days=140,
        unresolved_validation_findings_pct=74,
        incident_escalation_latency_days=65,
        true_governance_justifiability=31,
        reported_model_auc_headline=89,
    )
    assert res["entity_type"] == "ai_governance"
    assert res["eeh_breached"] is True
    assert res["p2_trap"] is True
    assert any("kill-switch" in step for step in res["remediation_protocol"]["days_0_30"])


def test_ai_tool_schemas_and_dispatcher():
    openai_schemas = get_tool_schemas("openai")
    gemini_schemas = get_tool_schemas("gemini")
    mcp_schemas = get_tool_schemas("mcp")
    assert len(openai_schemas) == 3
    assert openai_schemas[0]["type"] == "function"
    assert gemini_schemas[0]["name"] == "compute_bbs_proxies_from_logs"
    assert "inputSchema" in mcp_schemas[0]
    _assert_raises_value_error(get_tool_schemas, "invalid_provider")

    proxies = dispatch_tool_call(
        "compute_bbs_proxies_from_logs",
        {
            "limit_overrides_per_quarter": 6,
            "alco_remediation_delay_days": 135,
            "unresolved_warning_ratio_pct": 70,
            "signal_latency_days": 67.5,
        },
    )
    assert proxies == {"loi": 75.0, "crd": 75.0, "v_wr": 70.0, "tau_is": 75.0}

    eval_out = dispatch_tool_call(
        "evaluate_bbs_scj_institution",
        {
            "name": "Agentic Eval Bank",
            **proxies,
            "scj_score": 30,
            "headline_score": 82,
            "entity_type": "commercial_bank",
            "cet1_pct": 12.1,
        },
    )
    assert eval_out["eeh_breached"] is True
    _assert_raises_value_error(dispatch_tool_call, "nonexistent_tool", {})


def test_cli_benchmark_markdown_json_sensitivity_and_schemas():
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = cli_main(["--benchmark", "--format", "markdown"])
    assert rc == 0
    assert "| Institution |" in buf.getvalue()
    assert "Silicon Valley Bank" in buf.getvalue()

    buf2 = io.StringIO()
    with redirect_stdout(buf2):
        rc2 = cli_main(["--benchmark", "--sensitivity"])
    assert rc2 == 0
    sens = json.loads(buf2.getvalue())
    assert sens["total_institutions"] == 12

    buf3 = io.StringIO()
    with redirect_stdout(buf3):
        rc3 = cli_main(["--export-ai-schemas", "gemini"])
    assert rc3 == 0
    schemas = json.loads(buf3.getvalue())
    assert len(schemas) == 3

    with tempfile.TemporaryDirectory() as tmpdir:
        out_json = Path(tmpdir) / "out.json"
        rc4 = cli_main(["--benchmark", "--json-out", str(out_json)])
        assert rc4 == 0
        loaded = json.loads(out_json.read_text(encoding="utf-8"))
        assert len(loaded) == 12
