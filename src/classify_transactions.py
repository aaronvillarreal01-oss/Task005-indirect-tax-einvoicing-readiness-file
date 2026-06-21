import pandas as pd


EU_COUNTRIES = {
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR",
    "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL",
    "PL", "PT", "RO", "SK", "SI", "ES", "SE",
}


STRUCTURED_FORMATS = {
    "STRUCTURED XML",
    "PEPPOL BIS 3.0",
    "EDI",
    "FACTURAE XML",
    "FATTURAPA XML",
    "KSEF XML",
}


DRR_READY_CHANNELS = {
    "VIDA DRR-READY",
}


def _upper_clean(value: object) -> str:
    return str(value).strip().upper()


def classify_transactions(invoices: pd.DataFrame) -> pd.DataFrame:
    """Add derived classification fields used by the control engine."""
    df = invoices.copy()

    df["seller_country"] = df["seller_country"].map(_upper_clean)
    df["buyer_country"] = df["buyer_country"].map(_upper_clean)

    df["is_eu_seller"] = df["seller_country"].isin(EU_COUNTRIES)
    df["is_eu_buyer"] = df["buyer_country"].isin(EU_COUNTRIES)
    df["is_cross_border"] = df["seller_country"].ne(df["buyer_country"])
    df["is_b2b"] = df["buyer_type"].str.upper().eq("B2B")
    df["is_b2c"] = df["buyer_type"].str.upper().eq("B2C")

    df["is_eu_cross_border_b2b"] = (
        df["is_eu_seller"]
        & df["is_eu_buyer"]
        & df["is_cross_border"]
        & df["is_b2b"]
    )

    df["is_structured_invoice"] = (
        df["invoice_format"].map(_upper_clean).isin(STRUCTURED_FORMATS)
    )
    df["is_drr_channel_ready"] = (
        df["reporting_channel"].map(_upper_clean).isin(DRR_READY_CHANNELS)
    )

    df["reporting_scope"] = "Out of core ViDA demo scope"
    df.loc[df["is_eu_cross_border_b2b"], "reporting_scope"] = (
        "EU cross-border B2B DRR scope"
    )
    df.loc[
        df["transaction_type"].str.upper().eq("B2C E-COMMERCE"),
        "reporting_scope",
    ] = "B2C OSS/IOSS review scope"
    df.loc[
        df["transaction_type"].str.upper().eq("PLATFORM FACILITATION"),
        "reporting_scope",
    ] = "Platform economy review scope"

    df["amount_bucket"] = pd.cut(
        df["net_amount"],
        bins=[-1, 10000, 50000, 100000, float("inf")],
        labels=["Low", "Medium", "High", "Very high"],
    ).astype(str)

    return df
