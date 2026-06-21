from pathlib import Path

from src.load_data import load_all_data
from src.classify_transactions import classify_transactions
from src.vida_controls import apply_controls, attach_invoice_scores
from src.readiness_scoring import readiness_by_entity, readiness_by_country, build_action_plan
from src.export_to_excel import export_review_pack


DATA_DIR = Path("data")
OUTPUT_PATH = Path("outputs/indirect_tax_einvoicing_readiness_pack.xlsx")


def main():
    data = load_all_data(DATA_DIR)

    classified = classify_transactions(data["invoices"])
    findings = apply_controls(classified, data["control_rules"])
    invoice_review = attach_invoice_scores(classified, findings)

    entity_summary = readiness_by_entity(invoice_review, data["entity_vat_profile"])
    country_summary = readiness_by_country(invoice_review)
    action_plan = build_action_plan(findings, data["entity_vat_profile"])

    export_review_pack(
        output_path=OUTPUT_PATH,
        invoice_review=invoice_review,
        findings=findings,
        entity_readiness=entity_summary,
        country_readiness=country_summary,
        action_plan=action_plan,
        source_notes=data["vida_country_timeline"],
    )

    print(f"Done. Review pack created at: {OUTPUT_PATH}")
    print(f"Invoices reviewed: {len(invoice_review)}")
    print(f"Control findings: {len(findings)}")
    print(f"Average readiness score: {invoice_review['readiness_score'].mean():.1f}")


if __name__ == "__main__":
    main()
