import mysql.connector
from mysql.connector import Error
import logging


logger = logging.getLogger(__name__)

DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "*********", 
    "database": "sales_db",
}

def get_connection(database=None):
    config = {**DB_CONFIG}
    if database is not None:
        config["database"] = database
    else:
        config.pop("database", None)
    try:
        conn = mysql.connector.connect(**config)
        if conn.is_connected():
            return conn
    except Error as e:
        logger.error("MySQL connection failed: %s", e)
        raise

def create_database_if_not_exists():
    conn = get_connection(database=None)
    cursor = conn.cursor()
    db_name = DB_CONFIG["database"]
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`;")
    conn.commit()
    cursor.close()
    conn.close()
    logger.info("Database '%s' is ready.", db_name)
