import pandas as pd

RAW_FILE = "orders_raw.csv"
STORES_FILE = "dark_stores.csv"

def clean(raw: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    df = raw.drop_duplicates().copy()
    df = df[df["customer_id"] != "test_01"].copy()
    df = df.drop(columns=["city"]).merge(
        stores[["store_id", "city", "cluster"]],
        on="store_id",
        how="left",
    )
    return df

def check(raw: pd.DataFrame, clean_df: pd.DataFrame) -> None:
    raw_rows = len(raw)
    dups_removed = int(raw.duplicated().sum())
    deduped = raw.drop_duplicates()
    tests_removed = int((deduped["customer_id"] == "test_01").sum())
    clean_rows = len(clean_df)
    cancelled_rows = int((clean_df["status"] == "cancelled").sum())
    delivered_rows = int((clean_df["status"] == "delivered").sum())

    reconciliation = pd.DataFrame(
        [
            {"Metric": "Raw rows", "Count": raw_rows},
            {"Metric": "Exact duplicate rows removed", "Count": dups_removed},
            {"Metric": "Test records removed (test_01)", "Count": tests_removed},
            {"Metric": "Clean rows", "Count": clean_rows},
            {"Metric": "Cancelled orders", "Count": cancelled_rows},
            {"Metric": "Delivered orders", "Count": delivered_rows},
        ]
    )
    print("=== A1 RECONCILIATION ===")
    print(reconciliation.to_string(index=False))
    print()

def summarize(clean_df: pd.DataFrame) -> None:
    delivered = clean_df[clean_df["status"] == "delivered"].copy()
    delivered["on_time"] = (delivered["delivery_minutes"] <= 10.0).astype(int)

    overall_comp = delivered["on_time"].mean() * 100
    print("=== A3 BASELINE SUMMARY ===")
    print(f"Overall SLA Compliance: {overall_comp:.2f}% ({delivered['on_time'].sum()}/{len(delivered)})")
    print()

    by_city = (
        delivered.groupby("city", as_index=False)
        .agg(
            delivered_orders=("order_id", "count"),
            on_time_orders=("on_time", "sum"),
            compliance_pct=("on_time", lambda s: round(s.mean() * 100, 2)),
        )
        .sort_values("compliance_pct", ascending=False)
    )
    print("Compliance by City:")
    print(by_city.to_string(index=False))
    print()

    by_cluster = (
        delivered.groupby(["city", "cluster"], as_index=False)
        .agg(
            delivered_orders=("order_id", "count"),
            on_time_orders=("on_time", "sum"),
            compliance_pct=("on_time", lambda s: round(s.mean() * 100, 2)),
        )
        .sort_values("compliance_pct", ascending=True)
    )
    worst = by_cluster.iloc[0]
    print(
        f"Worst Cluster: {worst['cluster']} ({worst['city']}) — "
        f"{worst['compliance_pct']:.2f}% compliance ({worst['on_time_orders']}/{worst['delivered_orders']})"
    )

if __name__ == "__main__":
    raw_df = pd.read_csv(RAW_FILE)
    stores_df = pd.read_csv(STORES_FILE)
    cleaned_df = clean(raw_df, stores_df)
    check(raw_df, cleaned_df)
    summarize(cleaned_df)
