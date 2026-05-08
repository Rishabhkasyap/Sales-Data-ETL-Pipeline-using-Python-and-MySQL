import logging
import pandas as pd
from pathlib import Path

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {
    "order_id", "order_date", "customer_id", "customer_name",
    "product_id", "product_name", "category",
    "unit_price", "quantity", "discount", "total_amount",
    "region", "sales_rep", "status",
}

def extract(csv_path):
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {path.resolve()}")

    logger.info("Extracting data from: %s", path.resolve())
    df = pd.read_csv(path, dtype=str)

    missing_cols = REQUIRED_COLUMNS - set(df.columns)
    if missing_cols:
        raise ValueError(f"CSV missing columns: {missing_cols}")

    logger.info("Extracted %d rows x %d columns.", len(df), len(df.columns))

    null_counts = df.isnull().sum()
    null_cols = null_counts[null_counts > 0]
    if not null_cols.empty:
        logger.warning("Null values found:\n%s", null_cols.to_string())

    return df