import sqlite3
import pandas as pd

DB_PATH = "stocks.db"

def run_queries(db_path=DB_PATH) -> None:
    conn = sqlite3.connect(db_path)

    # Q1 — aggregate returns per ticker
    q1 = """
    SELECT
        ticker,
        ROUND(AVG(daily_return_pct), 3) AS avg_return,
        ROUND(MAX(daily_return_pct), 3) AS best_day,
        ROUND(MIN(daily_return_pct), 3) AS worst_day
    FROM stock_prices
    GROUP BY ticker
    ORDER BY avg_return DESC
    """
    print("\n=== Average Returns by Ticker ===")
    print(pd.read_sql(q1, conn).to_string(index=False))

    # Q2 — best single day per ticker using window function
    q2 = """
    SELECT ticker, date, ROUND(daily_return_pct, 3) AS return_pct, day_rank
    FROM (
        SELECT *,
               RANK() OVER (PARTITION BY ticker ORDER BY daily_return_pct DESC) AS day_rank
        FROM stock_prices
    )
    WHERE day_rank = 1
    ORDER BY return_pct DESC
    """
    print("\n=== Best Single Day Per Ticker ===")
    print(pd.read_sql(q2, conn).to_string(index=False))

    # Q3 — top 10 highest volume days across all tickers
    q3 = """
    SELECT ticker, date, volume, ROUND(close, 2) AS close
    FROM stock_prices
    WHERE is_high_volume = 1
    ORDER BY volume DESC
    LIMIT 10
    """
    print("\n=== Top 10 High-Volume Days ===")
    print(pd.read_sql(q3, conn).to_string(index=False))

    conn.close()