"""Unified reproducible SVB (GBFD-01, 2023) audit script matching GBFD CSV & HTML preset."""

from bbs_scj.engine import compute_proxies_from_observables, evaluate_institution


def main() -> None:
    proxies = compute_proxies_from_observables(
        limit_overrides_per_quarter=6.56,
        alco_remediation_delay_days=158.4,
        unresolved_warning_ratio_pct=79.0,
        signal_latency_days=76.5,
    )
    result = evaluate_institution(
        name="Silicon Valley Bank (SVB, 2023)",
        loi=proxies["loi"],
        crd=proxies["crd"],
        v_wr=proxies["v_wr"],
        tau_is=proxies["tau_is"],
        scj_score=30.0,
        headline_score=86.0,
        entity_type="commercial_bank",
        cet1_pct=12.05,
    )
    print("Computed proxies:", proxies)
    print("BBS Composite:", result["bbs_composite"])
    print("Override-Weighted BBS:", result["override_weighted_bbs"])
    print("P2 Gap / Trap:", result["p2_gap"], "/", result["p2_trap"])
    print("Supervisory Tier:", result["supervisory_tier"])
    print("Verdict:", result["verdict"])


if __name__ == "__main__":
    main()
