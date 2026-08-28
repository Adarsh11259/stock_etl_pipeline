from extract import extract
from transform import transform
from load import load
from queries import run_queries

def main():
    print("=" * 40)
    print("  Stock Data Pipeline")
    print("=" * 40)
    raw_df = extract()
    clean_df = transform(raw_df)
    load(clean_df)
    run_queries()
    print("\nDone. Check stocks.db for the full table.")

if __name__ == "__main__":
    main()