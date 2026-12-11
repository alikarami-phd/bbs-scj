"""Core zero-dependency scoring engine for BBS & SCJ supervisory diagnostics (v2.1.1).

Scale Convention Warning (Interoperability with `bbs-observatory`)
------------------------------------------------------------------
- In `bbs-scj`, `scj_score` (0-100) is a **positive strength score**: HIGHER values mean
  stronger Strategic Continuation Justifiability (better governance justification).
- In `bbs-observatory`, `bbs_scj_score` (0-100) is a **composite governance-weakness score**:
  HIGHER values mean WEAKER governance, combining all 4 BBS dimensions (0-60) plus the
  8-state SCJ deficit (0-40).
Do NOT pass `bbs_scj_score` from `bbs-observatory` directly into `scj_score` here.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from decimal import Decimal, ROUND_HALF_UP
from importlib import resources
import io
import json
import math
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

RED_ZONE_THRESHOLD: float = 70.0
AMBER_ZONE_THRESHOLD: float = 45.0
EEH_BREACH_MIN_PROXIES: int = 2
SCJ_TRAP_GAP_THRESHOLD: float = 20.0
ACFE_OVERRIDE_MULTIPLIER: float = 7.65

VALID_ENTITY_TYPES: Tuple[str, ...] = (
    "commercial_bank",
    "central_bank",
    "nbfi",
    "ai_governance",
)

# Executive-override sensitivity weights giving higher weight to Limit Override Index (LOI).
# Motivated qualitatively by the ACFE (2024) 7.65x owner/executive vs. employee median loss ratio
# ($459k / $60k); this is a sensitivity profile, not an econometric calibration.
OVERRIDE_SENSITIVITY_WEIGHTS: Dict[str, float] = {
    "loi": 0.40,
    "crd": 0.22,
    "v_wr": 0.20,
    "tau_is": 0.18,
}
# Backward-compatible alias retained for v2.0 callers
ACFE_WEIGHTS: Dict[str, float] = OVERRIDE_SENSITIVITY_WEIGHTS


@dataclass(frozen=True)
class DiagnosticResult:
    """Immutable, JSON-serializable supervisory diagnostic record."""

    name: str
    entity_type: str
    statutory_anchor: str
    proxies: Dict[str, float]
    bbs_composite: float
    override_weighted_bbs: float
    acfe_weighted_bbs: float
    acfe_override_multiplier: float
    red_proxy_count: int
    red_proxies: List[str]
    eeh_breached: bool
    scj_score: float
    headline_score: float
    p2_gap: float
    p2_trap: bool
    supervisory_tier: str
    verdict: str
    remediation_protocol: Dict[str, List[str]]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)


def _round2_half_up(value: float) -> float:
    """Deterministic 2-decimal ROUND_HALF_UP matching the canonical JS implementation."""
    # Pre-round to 8 decimal places to eliminate IEEE-754 binary representation noise
    # (e.g. 179.98 / 4 = 44.99499999999999744 -> "44.99500000" -> 45.00).
    d = Decimal(f"{value:.8f}").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return float(d)


def _validate_finite(value: Any, field_name: str) -> float:
    """Ensure a numeric input is a real finite float (rejects bool, NaN, Inf)."""
    if isinstance(value, bool):
        raise ValueError(f"'{field_name}' must be a finite number, not bool.")
    try:
        num = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"'{field_name}' must be a finite number, got {value!r}.") from exc
    if not math.isfinite(num):
        raise ValueError(f"'{field_name}' must be finite (NaN/Inf rejected), got {value!r}.")
    return num


def _validate_non_negative(value: Any, field_name: str) -> float:
    num = _validate_finite(value, field_name)
    if num < 0.0:
        raise ValueError(f"'{field_name}' cannot be negative, got {num}.")
    return num


def _validate_entity_type(entity_type: str) -> str:
    if not isinstance(entity_type, str):
        raise ValueError(
            f"'entity_type' must be one of {VALID_ENTITY_TYPES}, got {entity_type!r}."
        )
    normalized = entity_type.strip().lower()
    if normalized not in VALID_ENTITY_TYPES:
        raise ValueError(
            f"Unsupported entity_type {entity_type!r}. Must be one of {VALID_ENTITY_TYPES}."
        )
    return normalized


def _clamp(value: Any, field_name: str, lo: float = 0.0, hi: float = 100.0) -> float:
    num = _validate_finite(value, field_name)
    return max(lo, min(hi, num))


def compute_proxies_from_observables(
    limit_overrides_per_quarter: float,
    alco_remediation_delay_days: float,
    unresolved_warning_ratio_pct: float,
    signal_latency_days: float,
) -> Dict[str, float]:
    """Deterministically convert observable governance logs into 0-100 BBS proxy scores.

    Parameters
    ----------
    limit_overrides_per_quarter : float
        Count of formal or informal senior-management risk-limit exceptions per quarter (>= 0).
        Calibrated so >= 8 overrides/quarter maps to 100.
    alco_remediation_delay_days : float
        Days elapsed from threshold breach or audit finding to binding ALCO/Board action (>= 0).
        Calibrated so >= 180 days maps to 100.
    unresolved_warning_ratio_pct : float
        Percentage (0-100+) of escalated internal risk/audit warnings left unresolved > 60 days (>= 0).
    signal_latency_days : float
        Days elapsed from ground-level risk detection to unfiltered Board Risk Committee briefing (>= 0).
        Calibrated so >= 90 days maps to 100.
    """
    overrides = _validate_non_negative(limit_overrides_per_quarter, "limit_overrides_per_quarter")
    delay = _validate_non_negative(alco_remediation_delay_days, "alco_remediation_delay_days")
    warnings_pct = _validate_non_negative(unresolved_warning_ratio_pct, "unresolved_warning_ratio_pct")
    latency = _validate_non_negative(signal_latency_days, "signal_latency_days")

    loi = min(100.0, (overrides / 8.0) * 100.0)
    crd = min(100.0, (delay / 180.0) * 100.0)
    v_wr = min(100.0, warnings_pct)
    tau_is = min(100.0, (latency / 90.0) * 100.0)
    return {
        "loi": round(loi, 2),
        "crd": round(crd, 2),
        "v_wr": round(v_wr, 2),
        "tau_is": round(tau_is, 2),
    }


def _remediation_protocol(tier: str, entity_type: str, scj_trap: bool) -> Dict[str, List[str]]:
    if tier == "RED_EEH_BREACHED":
        anchor_map = {
            "commercial_bank": "Statutory CET1/LCR review + binding Pillar 2 SREP capital/liquidity add-on.",
            "central_bank": "Policy-credibility / balance-sheet exit-trigger review (Basel CET1 N/A).",
            "nbfi": "Leverage, collateral-buffer, and liquidity-spiral stress remediation.",
            "ai_governance": "Mandatory AI model-override audit and automated kill-switch governance.",
        }
        return {
            "days_0_30": [
                "Freeze informal risk-limit overrides and require Board Risk Committee sign-off.",
                "Conduct independent unfiltered ALCO / governance-log diagnostic inspection.",
                anchor_map[entity_type],
            ],
            "days_30_90": [
                "Execute formal Strategic Continuation Justifiability (SCJ) reopening / exit protocol."
                if scj_trap
                else "Verify closure of all aged internal audit and risk warnings.",
                "Establish monthly supervisory verification milestones until Red proxies < 2.",
            ],
        }
    if tier == "AMBER_ELEVATED":
        return {
            "days_0_30": [
                "Request targeted 30-day ALCO / Risk Committee explanation of elevated proxies.",
                "Audit recent limit-exception logs and unresolved risk escalations.",
            ],
            "days_30_90": [
                "Track remediation closure rates in next quarterly Pillar 2 supervisory cycle."
            ],
        }
    return {
        "days_0_30": ["Maintain standard risk-based supervisory monitoring cadence."],
        "days_30_90": ["Refresh observable governance logs at next annual SREP cycle."],
    }


def _format_statutory_anchor(entity_type: str, cet1_pct: Optional[float]) -> str:
    if entity_type == "commercial_bank":
        if cet1_pct is not None:
            cet1_val = _validate_non_negative(cet1_pct, "cet1_pct")
            return f"CET1 {cet1_val:.2f}%"
        return "Commercial Bank Statutory Capital Anchor (CET1 not supplied)"
    if entity_type == "central_bank":
        return "N/A (Central Bank Policy-Credibility Statutory Anchor)"
    if entity_type == "nbfi":
        return "NBFI Leverage / Collateral Liquidity Anchor"
    return "AI Model-Governance & Override Kill-Switch Anchor"


def evaluate_institution_typed(
    name: str,
    loi: float,
    crd: float,
    v_wr: float,
    tau_is: float,
    scj_score: float,
    headline_score: float,
    entity_type: str = "commercial_bank",
    cet1_pct: Optional[float] = None,
    red_zone_threshold: float = RED_ZONE_THRESHOLD,
) -> DiagnosticResult:
    """Evaluate a single institution and return an immutable DiagnosticResult dataclass."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("'name' must be a non-empty string.")
    etype = _validate_entity_type(entity_type)
    red_thresh = _clamp(red_zone_threshold, "red_zone_threshold")

    proxies = {
        "loi": _clamp(loi, "loi"),
        "crd": _clamp(crd, "crd"),
        "v_wr": _clamp(v_wr, "v_wr"),
        "tau_is": _clamp(tau_is, "tau_is"),
    }
    bbs_composite = _round2_half_up(sum(proxies.values()) / 4.0)
    override_weighted_bbs = _round2_half_up(sum(proxies[k] * OVERRIDE_SENSITIVITY_WEIGHTS[k] for k in proxies))
    acfe_weighted_bbs = override_weighted_bbs
    red_proxies = [k for k, v in proxies.items() if v >= red_thresh]
    red_count = len(red_proxies)
    eeh_breached = red_count >= EEH_BREACH_MIN_PROXIES

    scj_val = _clamp(scj_score, "scj_score")
    headline_val = _clamp(headline_score, "headline_score")
    p2_gap = _round2_half_up(headline_val - scj_val)
    p2_trap = p2_gap >= SCJ_TRAP_GAP_THRESHOLD

    if eeh_breached:
        tier = "RED_EEH_BREACHED"
        verdict = (
            f"EEH BREACHED | P2 Trap (+{p2_gap:.0f}): Mandatory Reopening / Exit Review"
            if p2_trap
            else "EEH BREACHED | Immediate Pillar 2 Governance Intervention"
        )
    elif bbs_composite >= AMBER_ZONE_THRESHOLD or p2_trap:
        tier = "AMBER_ELEVATED"
        verdict = "AMBER WATCH | Targeted 30-Day ALCO & Governance Review"
    else:
        tier = "GREEN_ALIGNED"
        verdict = "GREEN ZONE | Aligned Governance; Standard Monitoring"

    return DiagnosticResult(
        name=name.strip(),
        entity_type=etype,
        statutory_anchor=_format_statutory_anchor(etype, cet1_pct),
        proxies=proxies,
        bbs_composite=bbs_composite,
        override_weighted_bbs=override_weighted_bbs,
        acfe_weighted_bbs=acfe_weighted_bbs,
        acfe_override_multiplier=ACFE_OVERRIDE_MULTIPLIER,
        red_proxy_count=red_count,
        red_proxies=red_proxies,
        eeh_breached=eeh_breached,
        scj_score=scj_val,
        headline_score=headline_val,
        p2_gap=p2_gap,
        p2_trap=p2_trap,
        supervisory_tier=tier,
        verdict=verdict,
        remediation_protocol=_remediation_protocol(tier, etype, p2_trap),
    )


def evaluate_institution(
    name: str,
    loi: float,
    crd: float,
    v_wr: float,
    tau_is: float,
    scj_score: float,
    headline_score: float,
    entity_type: str = "commercial_bank",
    cet1_pct: Optional[float] = None,
    red_zone_threshold: float = RED_ZONE_THRESHOLD,
) -> Dict[str, Any]:
    """Evaluate a single financial institution under BBS, SCJ (Proposition P2), and ACFE checks."""
    return evaluate_institution_typed(
        name=name,
        loi=loi,
        crd=crd,
        v_wr=v_wr,
        tau_is=tau_is,
        scj_score=scj_score,
        headline_score=headline_score,
        entity_type=entity_type,
        cet1_pct=cet1_pct,
        red_zone_threshold=red_zone_threshold,
    ).to_dict()


def _parse_csv_rows(reader: Iterable[Dict[str, str]], red_zone_threshold: float = RED_ZONE_THRESHOLD) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    for row in reader:
        cet1_raw = (row.get("cet1_pct") or "").strip()
        cet1_val = float(cet1_raw) if cet1_raw and cet1_raw.upper() != "N/A" else None
        res = evaluate_institution(
            name=row["name"],
            loi=float(row["loi"]),
            crd=float(row["crd"]),
            v_wr=float(row["v_wr"]),
            tau_is=float(row["tau_is"]),
            scj_score=float(row["scj_score"]),
            headline_score=float(row["headline_score"]),
            entity_type=(row.get("entity_type") or "commercial_bank").strip() or "commercial_bank",
            cet1_pct=cet1_val,
            red_zone_threshold=red_zone_threshold,
        )
        results.append(res)
    return results


def score_csv_panel(
    csv_path: str | Path,
    red_zone_threshold: float = RED_ZONE_THRESHOLD,
) -> List[Dict[str, Any]]:
    """Batch-score a CSV panel of financial institutions."""
    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return _parse_csv_rows(reader, red_zone_threshold=red_zone_threshold)


def load_benchmark_dataset(scored: bool = True) -> List[Dict[str, Any]]:
    """Load the bundled 12-case Global Behavioral Failure Dataset (GBFD v2.0).

    Parameters
    ----------
    scored : bool, default True
        When True, returns full BBS/SCJ diagnostic dictionaries for all 12 cases.
        When False, returns the raw archival benchmark CSV records.
    """
    csv_text = (
        resources.files("bbs_scj.data")
        .joinpath("global_behavioral_failure_dataset_v2.csv")
        .read_text(encoding="utf-8")
    )
    reader = csv.DictReader(io.StringIO(csv_text))
    if not scored:
        return list(reader)
    return _parse_csv_rows(reader)


def run_threshold_sensitivity(
    csv_path: Optional[str | Path] = None,
    red_thresholds: Sequence[float] = (65.0, 70.0, 75.0),
) -> Dict[str, Any]:
    """Assess stability of EEH breach classifications across Red Zone threshold perturbations.

    Parameters
    ----------
    csv_path : str | Path | None
        Path to a CSV panel. If None, evaluates the bundled 12-case GBFD v2.0 dataset.
    red_thresholds : Sequence[float]
        Candidate Red Zone thresholds to stress-test (default: 65, 70, 75).
    """
    thresholds = [_clamp(t, "red_threshold") for t in red_thresholds]
    if not thresholds:
        raise ValueError("'red_thresholds' must contain at least one threshold.")

    if csv_path is None:
        csv_text = (
            resources.files("bbs_scj.data")
            .joinpath("global_behavioral_failure_dataset_v2.csv")
            .read_text(encoding="utf-8")
        )
        raw_rows = list(csv.DictReader(io.StringIO(csv_text)))
    else:
        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            raw_rows = list(csv.DictReader(f))

    by_threshold: Dict[str, Dict[str, Any]] = {}
    verdict_matrix: Dict[str, List[bool]] = {}

    for t in thresholds:
        scored = _parse_csv_rows(raw_rows, red_zone_threshold=t)
        breach_names = [r["name"] for r in scored if r["eeh_breached"]]
        by_threshold[f"{t:g}"] = {
            "threshold": t,
            "total_institutions": len(scored),
            "eeh_breached_count": len(breach_names),
            "green_count": sum(1 for r in scored if r["supervisory_tier"] == "GREEN_ALIGNED"),
            "mean_bbs_composite": round(
                sum(r["bbs_composite"] for r in scored) / max(1, len(scored)), 2
            ),
            "mean_acfe_weighted_bbs": round(
                sum(r["acfe_weighted_bbs"] for r in scored) / max(1, len(scored)), 2
            ),
        }
        for r in scored:
            verdict_matrix.setdefault(r["name"], []).append(r["eeh_breached"])

    invariant_count = sum(1 for flags in verdict_matrix.values() if len(set(flags)) == 1)
    boundary_sensitive = [
        name for name, flags in verdict_matrix.items() if len(set(flags)) > 1
    ]
    total = len(verdict_matrix)
    stability_pct = round((invariant_count / total) * 100.0, 2) if total else 0.0

    return {
        "thresholds_tested": thresholds,
        "total_institutions": total,
        "invariant_verdict_count": invariant_count,
        "verdict_stability_pct": stability_pct,
        "boundary_sensitive_institutions": boundary_sensitive,
        "by_threshold": by_threshold,
    }
