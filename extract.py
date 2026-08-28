import yfinance as yf
import pandas as pd

TICKERS = ["NVDA", "MSFT", "AMD", "PLTR"]

def extract(tickers=TICKERS, period="3mo"):
    frames = []
    for ticker in tickers:
        df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
        # Normalize columns immediately (yfinance uses MultiIndex)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.reset_index()
        df["ticker"] = ticker
        # Standardize date column
        if 'Date' in df.columns:
            df = df.rename(columns={'Date': 'date'})
        elif 'index' in df.columns and 'date' not in df.columns:
            df = df.rename(columns={'index': 'date'})
        frames.append(df)
    raw = pd.concat(frames, ignore_index=True)
    print(f"[extract] {len(raw)} rows fetched")
    return raw