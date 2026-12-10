"""Executive AI & Agentic Tool-Calling Adapter for bbs-scj (v2.0.0).

Provides zero-dependency JSON-Schema tool declarations compatible with OpenAI Tools,
Google Gemini Function Calling, and Model Context Protocol (MCP) servers, plus a
deterministic dispatcher and an AI credit-governance audit helper so LLM agents can
run auditable supervisory calculations without arithmetic hallucination.
"""

from __future__ import annotations

from typing import Any, Dict, List
from .engine import (
    VALID_ENTITY_TYPES,
    compute_proxies_from_observables,
    evaluate_institution,
)


def audit_ai_credit_governance(
    system_name: str,
    manual_override_rate_per_quarter: float,
    model_drift_remediation_days: float,
    unresolved_validation_findings_pct: float,
    incident_escalation_latency_days: float,
    true_governance_justifiability: float,
    reported_model_auc_headline: float,
) -> Dict[str, Any]:
    """Audit an AI/ML credit-scoring or algorithmic risk workflow under BBS & SCJ.

    Converts observable AI governance logs (human overrides of AI risk flags,
    drift-remediation lag, open model-validation findings, and incident-to-committee
    latency) into deterministic BBS scores and automated kill-switch protocols.
    """
    proxies = compute_proxies_from_observables(
        limit_overrides_per_quarter=manual_override_rate_per_quarter,
        alco_remediation_delay_days=model_drift_remediation_days,
        unresolved_warning_ratio_pct=unresolved_validation_findings_pct,
        signal_latency_days=incident_escalation_latency_days,
    )
    return evaluate_institution(
        name=system_name,
        loi=proxies["loi"],
        crd=proxies["crd"],
        v_wr=proxies["v_wr"],
        tau_is=proxies["tau_is"],
        scj_score=true_governance_justifiability,
        headline_score=reported_model_auc_headline,
        entity_type="ai_governance",
        cet1_pct=None,
    )


_BASE_TOOL_SPECS: List[Dict[str, Any]] = [
    {
        "name": "compute_bbs_proxies_from_logs",
        "description": (
            "Deterministically convert four observable governance logs (quarterly limit overrides, "
            "ALCO remediation delay in days, unresolved risk-warning percentage, and ground-to-board "
            "signal latency in days) into bounded 0-100 Behavioral Balance Sheet (BBS) proxy scores."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "limit_overrides_per_quarter": {"type": "number", "minimum": 0},
                "alco_remediation_delay_days": {"type": "number", "minimum": 0},
                "unresolved_warning_ratio_pct": {"type": "number", "minimum": 0},
                "signal_latency_days": {"type": "number", "minimum": 0},
            },
            "required": [
                "limit_overrides_per_quarter",
                "alco_remediation_delay_days",
                "unresolved_warning_ratio_pct",
                "signal_latency_days",
            ],
        },
    },
    {
        "name": "evaluate_bbs_scj_institution",
        "description": (
            "Evaluate a commercial bank, central bank, NBFI, or AI governance workflow under the "
            "Behavioral Balance Sheet (BBS), Epistemic Event Horizon (EEH), Proposition P2 Strategic "
            "Continuation Justifiability (SCJ) trap, and ACFE override-weighted checks."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "loi": {"type": "number", "minimum": 0, "maximum": 100},
                "crd": {"type": "number", "minimum": 0, "maximum": 100},
                "v_wr": {"type": "number", "minimum": 0, "maximum": 100},
                "tau_is": {"type": "number", "minimum": 0, "maximum": 100},
                "scj_score": {"type": "number", "minimum": 0, "maximum": 100},
                "headline_score": {"type": "number", "minimum": 0, "maximum": 100},
                "entity_type": {"type": "string", "enum": list(VALID_ENTITY_TYPES)},
                "cet1_pct": {"type": "number", "minimum": 0},
            },
            "required": ["name", "loi", "crd", "v_wr", "tau_is", "scj_score", "headline_score"],
        },
    },
    {
        "name": "audit_ai_credit_governance",
        "description": (
            "Run a deterministic BBS/SCJ governance and kill-switch audit on an AI/ML credit-scoring "
            "or algorithmic risk-management system from its operational override and drift logs."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "system_name": {"type": "string"},
                "manual_override_rate_per_quarter": {"type": "number", "minimum": 0},
                "model_drift_remediation_days": {"type": "number", "minimum": 0},
                "unresolved_validation_findings_pct": {"type": "number", "minimum": 0},
                "incident_escalation_latency_days": {"type": "number", "minimum": 0},
                "true_governance_justifiability": {"type": "number", "minimum": 0, "maximum": 100},
                "reported_model_auc_headline": {"type": "number", "minimum": 0, "maximum": 100},
            },
            "required": [
                "system_name",
                "manual_override_rate_per_quarter",
                "model_drift_remediation_days",
                "unresolved_validation_findings_pct",
                "incident_escalation_latency_days",
                "true_governance_justifiability",
                "reported_model_auc_headline",
            ],
        },
    },
]


def get_tool_schemas(provider: str = "openai") -> List[Dict[str, Any]]:
    """Return JSON-Schema tool declarations formatted for OpenAI, Gemini, or MCP agents."""
    norm = provider.strip().lower()
    if norm == "openai":
        return [{"type": "function", "function": spec} for spec in _BASE_TOOL_SPECS]
    if norm == "gemini":
        return list(_BASE_TOOL_SPECS)
    if norm == "mcp":
        return [
            {
                "name": spec["name"],
                "description": spec["description"],
                "inputSchema": spec["parameters"],
            }
            for spec in _BASE_TOOL_SPECS
        ]
    raise ValueError(f"Unsupported provider {provider!r}. Choose from 'openai', 'gemini', or 'mcp'.")


def dispatch_tool_call(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Safely execute a validated BBS/SCJ tool call from an AI agent runtime."""
    if not isinstance(arguments, dict):
        raise ValueError("'arguments' must be a JSON object (dict).")
    if tool_name == "compute_bbs_proxies_from_logs":
        return compute_proxies_from_observables(**arguments)
    if tool_name == "evaluate_bbs_scj_institution":
        return evaluate_institution(**arguments)
    if tool_name == "audit_ai_credit_governance":
        return audit_ai_credit_governance(**arguments)
    raise ValueError(f"Unknown tool_name {tool_name!r}.")
