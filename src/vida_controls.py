import pandas as pd


SEVERITY_WEIGHT = {
    "Critical": 25,
    "High": 15,
    "Medium": 8,
    "Low": 3,
}


def _is_blank(value: object) -> bool:
    return str(value).strip() == ""


def _add_finding(findings: list[dict], row: pd.Series, control_id: str, control_map: dict):
    rule = control_map[control_id]
    findings.append(
        {
            "invoice_id": row["invoice_id"],
            "invoice_date": row["invoice_date"],
            "seller_entity_id": row["seller_entity_id"],
            "seller_country": row["seller_country"],
            "buyer_name": row["buyer_name"],
            "buyer_country": row["buyer_country"],
            "net_amount": row["net_amount"],
            "reporting_scope": row["reporting_scope"],
            "control_id": control_id,
            "control_name": rule["control_name"],
            "risk_area": rule["risk_area"],
            "severity": rule["severity"],
            "recommended_action": rule["recommended_action"],
        }
    )


def apply_controls(invoices: pd.DataFrame, control_rules: pd.DataFrame) -> pd.DataFrame:
    """Return one row per invoice/control failure."""
    control_map = control_rules.set_index("control_id").to_dict("index")
    findings: list[dict] = []

    for _, row in invoices.iterrows():
        if row["is_eu_cross_border_b2b"] and _is_blank(row["buyer_vat_id"]):
            _add_finding(findings, row, "VDR-001", control_map)

        if _is_blank(row["seller_country"]) or _is_blank(row["buyer_country"]):
            _add_finding(findings, row, "VDR-002", control_map)

        if row["is_eu_cross_border_b2b"] and not row["is_drr_channel_ready"]:
            _add_finding(findings, row, "VDR-003", control_map)

        if row["is_eu_cross_border_b2b"]:
            wrong_treatment = str(row["vat_treatment"]).strip().upper() != "REVERSE CHARGE"
            vat_charged = float(row["vat_amount"]) != 0
            if wrong_treatment or vat_charged:
                _add_finding(findings, row, "VDR-004", control_map)

        if str(row["mandatory_fields_complete"]).strip().upper() != "YES":
            _add_finding(findings, row, "VDR-005", control_map)

        if str(row["customer_master_match"]).strip().upper() != "YES":
            _add_finding(findings, row, "VDR-006", control_map)

        if row["is_eu_cross_border_b2b"] and not row["is_structured_invoice"]:
            _add_finding(findings, row, "VDR-007", control_map)

        is_oss_like = str(row["vat_treatment"]).strip().upper() in {"OSS", "IOSS"}
        is_b2c_ecommerce = str(row["transaction_type"]).strip().upper() == "B2C E-COMMERCE"
        if (is_oss_like or is_b2c_ecommerce) and _is_blank(row["oss_ioss_scheme_id"]):
            _add_finding(findings, row, "VDR-008", control_map)

        if str(row["platform_indicator"]).strip().upper() == "YES":
            _add_finding(findings, row, "VDR-009", control_map)

        high_value = float(row["net_amount"]) > 100000
        incomplete_key_data = (
            str(row["mandatory_fields_complete"]).strip().upper() != "YES"
            or _is_blank(row["buyer_vat_id"])
            or str(row["customer_master_match"]).strip().upper() != "YES"
        )
        if high_value and incomplete_key_data:
            _add_finding(findings, row, "VDR-010", control_map)

        goods_flow = str(row["transaction_type"]).strip().upper() == "GOODS"
        if goods_flow and (_is_blank(row["ship_from_country"]) or _is_blank(row["ship_to_country"])):
            _add_finding(findings, row, "VDR-011", control_map)

    return pd.DataFrame(findings)


def attach_invoice_scores(invoices: pd.DataFrame, findings: pd.DataFrame) -> pd.DataFrame:
    """Attach count of findings and score per invoice."""
    df = invoices.copy()

    if findings.empty:
        df["finding_count"] = 0
        df["critical_or_high_findings"] = 0
        df["penalty_points"] = 0
        df["readiness_score"] = 100
        df["readiness_band"] = "Ready"
        return df

    penalties = findings.copy()
    penalties["penalty_points"] = penalties["severity"].map(SEVERITY_WEIGHT).fillna(5)

    by_invoice = penalties.groupby("invoice_id").agg(
        finding_count=("control_id", "count"),
        critical_or_high_findings=(
            "severity",
            lambda x: int(x.isin(["Critical", "High"]).sum()),
        ),
        penalty_points=("penalty_points", "sum"),
    ).reset_index()

    df = df.merge(by_invoice, on="invoice_id", how="left")
    df[["finding_count", "critical_or_high_findings", "penalty_points"]] = (
        df[["finding_count", "critical_or_high_findings", "penalty_points"]]
        .fillna(0)
        .astype(int)
    )

    df["readiness_score"] = (100 - df["penalty_points"]).clip(lower=0)
    df["readiness_band"] = pd.cut(
        df["readiness_score"],
        bins=[-1, 49, 69, 84, 100],
        labels=["Not ready", "At risk", "Mostly ready", "Ready"],
    ).astype(str)

    return df
