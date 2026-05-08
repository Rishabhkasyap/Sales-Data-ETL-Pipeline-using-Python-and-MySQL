import logging
import pandas as pd
import numpy as np
from datetime import datetime

logger = logging.getLogger(__name__)

VALID_STATUSES = {"Completed", "Pending", "Refunded"}
VALID_REGIONS  = {"North", "South", "East", "West"}

def transform(df):
    original_count = len(df)
    logger.info("=== TRANSFORM START: %d rows ===", original_count)
    df = df.copy()
    df = _cast_types(df)
    df = _standardise_strings(df)
    df = _remove_duplicates(df)
    df = _handle_nulls(df)
    df = _fix_invalid_values(df)
    df = _derive_columns(df)
    df = _validate_categoricals(df)
    logger.info("=== TRANSFORM END: %d rows ===", len(df))
    return df

def _cast_types(df):
    logger.info("Step 1 - Casting types...")
    df["order_date"]   = pd.to_datetime(df["order_date"],  errors="coerce")
    df["unit_price"]   = pd.to_numeric(df["unit_price"],   errors="coerce")
    df["quantity"]     = pd.to_numeric(df["quantity"],     errors="coerce")
    df["discount"]     = pd.to_numeric(df["discount"],     errors="coerce")
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce")
    df["discount"]     = df["discount"].fillna(0.0)
    return df

def _standardise_strings(df):
    logger.info("Step 2 - Standardising strings...")
    str_cols = ["order_id","customer_id","customer_name","product_id",
                "product_name","category","region","sales_rep","status"]
    for col in str_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
            df[col] = df[col].replace({"nan": np.nan, "None": np.nan, "": np.nan})
    for col in ("customer_name","sales_rep","product_name","category"):
        if col in df.columns:
            df[col] = df[col].str.title()
    for col in ("order_id","customer_id","product_id","region","status"):
        if col in df.columns:
            df[col] = df[col].str.upper()
    return df

def _remove_duplicates(df):
    logger.info("Step 3 - Removing duplicates...")
    before = len(df)
    df = df.drop_duplicates()
    removed = before - len(df)
    if removed:
        logger.warning("  Dropped %d duplicate rows.", removed)
    return df

def _handle_nulls(df):
    logger.info("Step 4 - Handling nulls...")
    before = len(df)
    df = df.dropna(subset=["order_id","order_date","customer_id","product_id"])
    dropped = before - len(df)
    if dropped:
        logger.warning("  Dropped %d rows with null keys.", dropped)
    df["customer_name"] = df["customer_name"].fillna("Unknown Customer")
    df["product_name"]  = df["product_name"].fillna("Unknown Product")
    df["sales_rep"]     = df["sales_rep"].fillna("Unknown Rep")
    df["region"]        = df["region"].fillna("Unknown")
    df["status"]        = df["status"].fillna("Pending")
    qty_median = df["quantity"].median()
    df["quantity"] = df["quantity"].fillna(qty_median)
    price_median = df["unit_price"].median()
    df["unit_price"] = df["unit_price"].fillna(price_median)
    mask = df["total_amount"].isna()
    df.loc[mask, "total_amount"] = (
        df.loc[mask,"unit_price"] *
        df.loc[mask,"quantity"] *
        (1 - df.loc[mask,"discount"])
    ).round(2)
    return df

def _fix_invalid_values(df):
    logger.info("Step 5 - Fixing invalid values...")
    df["unit_price"] = df["unit_price"].abs()
    df.loc[df["quantity"] <= 0, "quantity"] = 1
    df["discount"] = df["discount"].clip(0.0, 1.0)
    mask = df["total_amount"] < 0
    df.loc[mask, "total_amount"] = (
        df.loc[mask,"unit_price"] *
        df.loc[mask,"quantity"] *
        (1 - df.loc[mask,"discount"])
    ).round(2)
    df["unit_price"]   = df["unit_price"].round(2)
    df["total_amount"] = df["total_amount"].round(2)
    df["quantity"]     = df["quantity"].astype(int)
    return df

def _derive_columns(df):
    logger.info("Step 6 - Deriving new columns...")
    df["year"]     = df["order_date"].dt.year.astype("Int64")
    df["month"]    = df["order_date"].dt.month.astype("Int64")
    df["quarter"]  = df["order_date"].dt.quarter.astype("Int64")
    df["month_name"]      = df["order_date"].dt.strftime("%B")
    df["net_amount"]      = (df["unit_price"] * df["quantity"] * (1 - df["discount"])).round(2)
    df["discount_amount"] = (df["unit_price"] * df["quantity"] * df["discount"]).round(2)
    df["loaded_at"]       = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    return df

def _validate_categoricals(df):
    logger.info("Step 7 - Validating categories...")
    invalid_status = ~df["status"].isin(VALID_STATUSES)
    if invalid_status.any():
        df.loc[invalid_status, "status"] = "Pending"
    invalid_region = ~df["region"].isin(VALID_REGIONS)
    if invalid_region.any():
        df.loc[invalid_region, "region"] = "Unknown"
    return df