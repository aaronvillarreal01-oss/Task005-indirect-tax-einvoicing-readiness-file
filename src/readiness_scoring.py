import pandas as pd


def readiness_by_entity(invoice_review: pd.DataFrame, entity_profile: pd.DataFrame) -> pd.DataFrame:
    """Summarize readiness by seller entity."""
    summary = invoice_review.groupby("seller_entity_id").agg(
        invoices=("invoice_id", "count"),
        scoped_invoices=("is_eu_cross_border_b2b", "sum"),
        total_net_amount=("net_amount", "sum"),
        avg_readiness_score=("readiness_score", "mean"),
        total_findings=("finding_count", "sum"),
        critical_or_high_findings=("critical_or_high_findings", "sum"),
    ).reset_index()

    summary["avg_readiness_score"] = summary["avg_readiness_score"].round(1)

    summary = summary.merge(
        entity_profile,
        left_on="seller_entity_id",
        right_on="entity_id",
        how="left",
    )

    summary["readiness_band"] = pd.cut(
        summary["avg_readiness_score"],
        bins=[-1, 49, 69, 84, 100],
        labels=["Not ready", "At risk", "Mostly ready", "Ready"],
    ).astype(str)

    columns = [
        "seller_entity_id",
        "entity_name",
        "country",
        "invoices",
        "scoped_invoices",
        "total_net_amount",
        "avg_readiness_score",
        "readiness_band",
        "total_findings",
        "critical_or_high_findings",
        "e_invoicing_status",
        "default_reporting_model",
        "tax_owner",
        "priority",
    ]

    return summary[columns].sort_values(
        ["avg_readiness_score", "critical_or_high_findings"],
        ascending=[True, False],
    )


def readiness_by_country(invoice_review: pd.DataFrame) -> pd.DataFrame:
    """Summarize readiness by seller country."""
    country = invoice_review.groupby("seller_country").agg(
        invoices=("invoice_id", "count"),
        scoped_invoices=("is_eu_cross_border_b2b", "sum"),
        total_net_amount=("net_amount", "sum"),
        avg_readiness_score=("readiness_score", "mean"),
        total_findings=("finding_count", "sum"),
        critical_or_high_findings=("critical_or_high_findings", "sum"),
    ).reset_index()

    country["avg_readiness_score"] = country["avg_readiness_score"].round(1)
    country["readiness_band"] = pd.cut(
        country["avg_readiness_score"],
        bins=[-1, 49, 69, 84, 100],
        labels=["Not ready", "At risk", "Mostly ready", "Ready"],
    ).astype(str)

    return country.sort_values(
        ["avg_readiness_score", "critical_or_high_findings"],
        ascending=[True, False],
    )


def build_action_plan(findings: pd.DataFrame, entity_profile: pd.DataFrame) -> pd.DataFrame:
    """Aggregate findings into practical remediation actions."""
    if findings.empty:
        return pd.DataFrame(
            columns=[
                "seller_entity_id",
                "control_id",
                "control_name",
                "severity",
                "open_items",
                "net_amount_impacted",
                "recommended_action",
                "tax_owner",
                "priority",
            ]
        )

    action_plan = findings.groupby(
        [
            "seller_entity_id",
            "control_id",
            "control_name",
            "severity",
            "recommended_action",
        ]
    ).agg(
        open_items=("invoice_id", "nunique"),
        net_amount_impacted=("net_amount", "sum"),
    ).reset_index()

    action_plan = action_plan.merge(
        entity_profile[["entity_id", "tax_owner", "priority"]],
        left_on="seller_entity_id",
        right_on="entity_id",
        how="left",
    ).drop(columns=["entity_id"])

    severity_order = {"Critical": 1, "High": 2, "Medium": 3, "Low": 4}
    action_plan["severity_order"] = action_plan["severity"].map(severity_order)
    action_plan = action_plan.sort_values(
        ["severity_order", "net_amount_impacted", "open_items"],
        ascending=[True, False, False],
    ).drop(columns=["severity_order"])

    return action_plan
