import sys
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("etl.main")

sys.path.insert(0, str(Path(__file__).parent / "src"))

from extract import extract
from transform import transform
from load import load

CSV_PATH = r"E:\Python\sales_etl\data\raw\sales_data.csv"

def run():
    logger.info("=" * 50)
    logger.info("SALES ETL PIPELINE STARTING")
    logger.info("=" * 50)

    logger.info("[1/3] EXTRACT")
    raw_df = extract(CSV_PATH)

    logger.info("[2/3] TRANSFORM")
    clean_df = transform(raw_df)

    out = Path(r"E:\Python\sales_etl\data\processed")
    out.mkdir(exist_ok=True)
    clean_df.to_csv(out / "sales_data_clean.csv", index=False)
    logger.info("Cleaned CSV saved.")

    logger.info("[3/3] LOAD")
    rows = load(clean_df)

    logger.info("=" * 50)
    logger.info("PIPELINE COMPLETE")
    logger.info("  Rows extracted : %d", len(raw_df))
    logger.info("  Rows cleaned   : %d", len(clean_df))
    logger.info("  Rows in MySQL  : %d", rows)
    logger.info("=" * 50)

if __name__ == "__main__":
    run()