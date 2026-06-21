from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from src.load_data import load_all_data
from src.classify_transactions import classify_transactions
from src.vida_controls import apply_controls, attach_invoice_scores


def test_control_engine_finds_expected_gaps():
    data = load_all_data(PROJECT_ROOT / "data")
    classified = classify_transactions(data["invoices"])
    findings = apply_controls(classified, data["control_rules"])
    invoice_review = attach_invoice_scores(classified, findings)

    assert len(classified) == 30
    assert len(findings) > 0
    assert "VDR-004" in set(findings["control_id"])
    assert invoice_review["readiness_score"].between(0, 100).all()
