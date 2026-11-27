import os
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from dotenv import load_dotenv

load_dotenv("../.env")

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME")

connection_url = URL.create(
    drivername="mysql+pymysql",
    username=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT,
    database=DB_NAME
)

engine = create_engine(connection_url)

def get_banks():
    query = """
        SELECT id, user_id, name, balance, transactions
        FROM banks
    """
    return pd.read_sql(query, engine)

if __name__ == "__main__":
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("MySQL connection successful!")

        banks_df = get_banks()

        print("\nBank records:")
        print(banks_df[["id", "name", "balance"]].to_string(index=False))
        print("\nTotal bank records:", len(banks_df))

    except Exception as error:
        print("Database connection failed:", error)
