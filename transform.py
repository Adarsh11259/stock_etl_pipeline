import pandas as pd

def transform(df: pd.DataFrame) -> pd.DataFrame:
    # Handle yfinance MultiIndex + standardize names
    if isinstance(df.columns, pd.MultiIndex):
        df = df.loc[:, ~df.columns.get_level_values(0).duplicated(keep='first')]
        df.columns = df.columns.get_level_values(0)
    
    # Standardize column names to lowercase
    df.columns = [str(col).lower().strip() for col in df.columns]
    
    # Make a copy to avoid assignment issues
    df = df.copy()
    
    # Rename columns to match expected names
    df = df.rename(columns={
        'date': 'date',
        'open': 'open',
        'high': 'high',
        'low': 'low',
        'close': 'close',
        'volume': 'volume',
        'adj close': 'adj_close'
    })
    
    # Convert date to datetime
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values(['ticker', 'date']).reset_index(drop=True)

    # Daily return (%) 
    # Use transform (safer alignment than apply)
    df['daily_return_pct'] = (
        df.groupby('ticker', group_keys=False)['close']
        .transform(lambda x: x.pct_change(fill_method=None) * 100)
        .round(4)
    )

    # 7-day and 20-day moving averages
    df['ma_7'] = (
        df.groupby('ticker')['close']
        .transform(lambda x: x.rolling(7).mean())
        .round(4)
    )
    df['ma_20'] = (
        df.groupby('ticker')['close']
        .transform(lambda x: x.rolling(20).mean())
        .round(4)
    )

    # High-volume flag: top 10% for that ticker
    df['is_high_volume'] = df.groupby('ticker')['volume'].transform(
        lambda x: (x > x.quantile(0.90)).astype(int)
    )

    # Drop the first 6 rows per ticker — not enough history for ma_7 yet
    df = df.dropna(subset=['ma_7']).reset_index(drop=True)

    print(f"[transform] {len(df)} rows after cleaning")
    return df
