import logging
import pandas as pd
from mysql.connector import Error
from db_config import get_connection, create_database_if_not_exists, DB_CONFIG

logger = logging.getLogger(__name__)

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS sales_records (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    order_id        VARCHAR(20),
    order_date      DATE,
    customer_id     VARCHAR(10),
    customer_name   VARCHAR(100),
    product_id      VARCHAR(10),
    product_name    VARCHAR(100),
    category        VARCHAR(50),
    unit_price      DECIMAL(10,2),
    quantity        INT,
    discount        DECIMAL(5,2),
    total_amount    DECIMAL(10,2),
    net_amount      DECIMAL(10,2),
    discount_amount DECIMAL(10,2),
    region          VARCHAR(20),
    sales_rep       VARCHAR(100),
    status          VARCHAR(20),
    year            SMALLINT,
    month           TINYINT,
    quarter         TINYINT,
    month_name      VARCHAR(15),
    loaded_at       DATETIME,
    INDEX idx_order_date  (order_date),
    INDEX idx_customer_id (customer_id),
    INDEX idx_product_id  (product_id),
    INDEX idx_status      (status),
    INDEX idx_region      (region)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
"""

DB_COLUMNS = [
    "order_id","order_date","customer_id","customer_name",
    "product_id","product_name","category",
    "unit_price","quantity","discount","total_amount",
    "net_amount","discount_amount",
    "region","sales_rep","status",
    "year","month","quarter","month_name","loaded_at",
]

INSERT_SQL = f"INSERT INTO sales_records ({', '.join(DB_COLUMNS)}) VALUES ({', '.join(['%s']*len(DB_COLUMNS))})"

def load(df, batch_size=500, truncate=False):
    logger.info("=== LOAD START: %d rows ===", len(df))
    create_database_if_not_exists()
    conn = get_connection(database=DB_CONFIG["database"])
    try:
        cursor = conn.cursor()
        cursor.execute(CREATE_TABLE_SQL)
        conn.commit()
        cursor.close()
        logger.info("Table ready.")

        if truncate:
            c = conn.cursor()
            c.execute("TRUNCATE TABLE sales_records;")
            conn.commit()
            c.close()

        rows_inserted = _bulk_insert(conn, df, batch_size)
    finally:
        conn.close()

    logger.info("=== LOAD END: %d rows inserted ===", rows_inserted)
    return rows_inserted

def _bulk_insert(conn, df, batch_size):
    subset = df[DB_COLUMNS].copy()
    subset = subset.where(pd.notnull(subset), other=None)
    subset["order_date"] = pd.to_datetime(subset["order_date"]).dt.date
    for col in ("year","month","quarter"):
        subset[col] = subset[col].apply(lambda x: int(x) if pd.notna(x) else None)

    records = list(subset.itertuples(index=False, name=None))
    total   = len(records)
    cursor  = conn.cursor()
    inserted = 0
    try:
        for start in range(0, total, batch_size):
            batch = records[start:start+batch_size]
            cursor.executemany(INSERT_SQL, batch)
            conn.commit()
            inserted += len(batch)
            logger.info("  Inserted %d / %d rows", min(start+batch_size, total), total)
    except Error as e:
        conn.rollback()
        logger.error("Insert failed: %s", e)
        raise
    finally:
        cursor.close()
    return inserted