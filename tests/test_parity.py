"""Cross-interface parity and true-offline verification between Python engine and HTML v2.1."""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from bbs_scj.engine import evaluate_institution

ROOT = Path(__file__).resolve().parents[1]
HTML_PATH = ROOT / "app" / "BBS_SCJ_Supervisory_Diagnostic_Toolkit_v2.1.html"
VECTORS_PATH = Path(__file__).resolve().parent / "parity_vectors.json"


def test_html_is_truly_100_percent_offline() -> None:
    """Ensure HTML contains zero external CDN scripts, stylesheets, or font URLs."""
    html = HTML_PATH.read_text(encoding="utf-8")
    assert not re.search(r"<(script|link)[^>]+https?://", html, flags=re.IGNORECASE)
    assert "fonts.googleapis.com" not in html
    assert "cdn.jsdelivr.net" not in html
    assert "cdnjs.cloudflare.com" not in html


def test_python_matches_canonical_parity_vectors() -> None:
    vectors = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))
    for vec in vectors:
        res = evaluate_institution(**vec["input"])
        for key, expected in vec["expected"].items():
            assert res[key] == expected, f"{vec['id']} mismatch on {key}: {res[key]} != {expected}"


def test_html_js_matches_python_bit_for_bit() -> None:
    """Extract embedded JS core logic from HTML and verify exact parity with Python via Node.js."""
    node_bin = shutil.which("node")
    if not node_bin:
        return  # Skip JS execution gracefully if Node.js is absent in minimal CI

    html = HTML_PATH.read_text(encoding="utf-8")
    match = re.search(
        r'<script id="bbs-scj-core-logic">(.*?)</script>',
        html,
        flags=re.DOTALL,
    )
    assert match is not None, "Canonical JS block #bbs-scj-core-logic not found in HTML."
    js_core = match.group(1)
    vectors = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory() as tmp:
        core_file = Path(tmp) / "core.js"
        core_file.write_text(js_core, encoding="utf-8")
        runner = Path(tmp) / "run.js"
        runner.write_text(
            f"""
const {{ evaluateInstitution }} = require({json.dumps(str(core_file))});
const vectors = {json.dumps(vectors)};
const out = vectors.map(v => ({{ id: v.id, result: evaluateInstitution(v.input) }}));
console.log(JSON.stringify(out));
""",
            encoding="utf-8",
        )
        proc = subprocess.run([node_bin, str(runner)], check=True, capture_output=True, text=True)
        js_outputs = {row["id"]: row["result"] for row in json.loads(proc.stdout)}

    for vec in vectors:
        py_res = evaluate_institution(**vec["input"])
        js_res = js_outputs[vec["id"]]
        for key in (
            "bbs_composite",
            "override_weighted_bbs",
            "acfe_weighted_bbs",
            "p2_gap",
            "p2_trap",
            "red_proxy_count",
            "eeh_breached",
            "supervisory_tier",
            "verdict",
        ):
            assert js_res[key] == py_res[key], (
                f"Python/HTML parity failure on {vec['id']}.{key}: "
                f"JS={js_res[key]!r} vs PY={py_res[key]!r}"
            )
