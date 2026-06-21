from pathlib import Path
import pandas as pd


REQUIRED_FILES = {
    "invoices": "invoices.csv",
    "customer_master": "customer_master.csv",
    "entity_vat_profile": "entity_vat_profile.csv",
    "vida_country_timeline": "vida_country_timeline.csv",
    "control_rules": "control_rules.csv",
}


def load_csv(data_dir: str | Path, file_name: str) -> pd.DataFrame:
    """Load one CSV file and normalize blank values."""
    path = Path(data_dir) / file_name
    if not path.exists():
        raise FileNotFoundError(f"Missing input file: {path}")

    df = pd.read_csv(path, keep_default_na=False)
    df.columns = [col.strip() for col in df.columns]
    return df


def load_all_data(data_dir: str | Path = "data") -> dict[str, pd.DataFrame]:
    """Load all project input files into a dictionary of DataFrames."""
    data_dir = Path(data_dir)

    data = {
        key: load_csv(data_dir, file_name)
        for key, file_name in REQUIRED_FILES.items()
    }

    if "invoice_date" in data["invoices"].columns:
        data["invoices"]["invoice_date"] = pd.to_datetime(
            data["invoices"]["invoice_date"], errors="coerce"
        )

    amount_columns = ["net_amount", "vat_rate", "vat_amount"]
    for column in amount_columns:
        if column in data["invoices"].columns:
            data["invoices"][column] = pd.to_numeric(
                data["invoices"][column], errors="coerce"
            ).fillna(0)

    return data
