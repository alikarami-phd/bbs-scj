"""Open Behavioral Balance Sheet (BBS) & Strategic Continuation Justifiability (SCJ) Engine."""

from .ai_tools import (
    audit_ai_credit_governance,
    dispatch_tool_call,
    get_tool_schemas,
)
from .engine import (
    ACFE_OVERRIDE_MULTIPLIER,
    OVERRIDE_SENSITIVITY_WEIGHTS,
    AMBER_ZONE_THRESHOLD,
    EEH_BREACH_MIN_PROXIES,
    RED_ZONE_THRESHOLD,
    SCJ_TRAP_GAP_THRESHOLD,
    VALID_ENTITY_TYPES,
    DiagnosticResult,
    compute_proxies_from_observables,
    evaluate_institution,
    evaluate_institution_typed,
    load_benchmark_dataset,
    run_threshold_sensitivity,
    score_csv_panel,
)

__version__ = "2.1.0"
__all__ = [
    "ACFE_OVERRIDE_MULTIPLIER",
    "OVERRIDE_SENSITIVITY_WEIGHTS",
    "AMBER_ZONE_THRESHOLD",
    "EEH_BREACH_MIN_PROXIES",
    "RED_ZONE_THRESHOLD",
    "SCJ_TRAP_GAP_THRESHOLD",
    "VALID_ENTITY_TYPES",
    "DiagnosticResult",
    "audit_ai_credit_governance",
    "compute_proxies_from_observables",
    "dispatch_tool_call",
    "evaluate_institution",
    "evaluate_institution_typed",
    "get_tool_schemas",
    "load_benchmark_dataset",
    "run_threshold_sensitivity",
    "score_csv_panel",
    "__version__",
]
