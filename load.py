# import os # for the airflow stuff
# from sqlalchemy import create_engine
# import pandas as pd


# DB_URL = os.getenv("STOCK_DB_URL", "postgresql://postgres:yourpassword@localhost:5432/postgres")

# def load(df: pd.DataFrame, db_url=DB_URL) -> None:
#     engine = create_engine(db_url)
#     df.to_sql("stock_prices", engine, if_exists="replace", index=False)
#     print(f"[load] {len(df)} rows written to Postgres")

import os
from sqlalchemy import create_engine, text, inspect
import pandas as pd
from dotenv import load_dotenv
load_dotenv()

DB_URL = os.getenv("STOCK_DB_URL")

def load(df: pd.DataFrame, db_url=DB_URL) -> None:
    engine = create_engine(db_url)
    inspector = inspect(engine)

    with engine.begin() as conn:
        if inspector.has_table("stock_prices"):
            tickers = df["ticker"].unique().tolist()
            dates = df["date"].unique().tolist()
            conn.execute(
                text("""
                    DELETE FROM stock_prices
                    WHERE ticker = ANY(:tickers) AND date = ANY(:dates)
                """),
                {"tickers": tickers, "dates": dates}
            )

        df.to_sql("stock_prices", conn, if_exists="append", index=False)

    print(f"[load] {len(df)} rows written to Postgres (idempotent)")