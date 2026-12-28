import pandas as pd

stores = pd.read_csv("dark_stores.csv")
orders = pd.read_csv("orders_raw.csv")

print("Stores:", stores.shape)
print("Orders:", orders.shape)

print("\nFirst 5 orders:")
print(orders.head())

####A1
import pandas as pd
# 1. Read both datasets
orders = pd.read_csv("orders_raw.csv")
stores = pd.read_csv("dark_stores.csv")

raw_rows = len(orders)

# 2. Remove exact duplicates
orders = orders.drop_duplicates()
duplicates_removed = raw_rows - len(orders)

# 3. Remove test records
test_records = (orders["customer_id"] == "test_01").sum()
orders = orders[orders["customer_id"] != "test_01"].copy()

# 4. Replace city using the store master
orders = orders.drop(columns=["city"])

orders = orders.merge(
    stores[["store_id", "city", "cluster"]],
    on="store_id",
    how="left"
)

# 5. Convert columns to correct data types
orders["order_ts"] = pd.to_datetime(orders["order_ts"])
orders["delivery_minutes"] = pd.to_numeric(
    orders["delivery_minutes"], errors="coerce"
)

# 6. Save cleaned data
orders.to_csv("orders_clean.csv", index=False)

# 7. Reconciliation table
cancelled = (orders["status"] == "cancelled").sum()
delivered = (orders["status"] == "delivered").sum()

reconciliation = pd.DataFrame({
    "Metric": [
        "Raw rows",
        "Duplicates removed",
        "Test records removed",
        "Clean rows",
        "Cancelled",
        "Delivered"
    ],
    "Count": [
        raw_rows,
        duplicates_removed,
        test_records,
        len(orders),
        cancelled,
        delivered
    ]
})

print(reconciliation.to_string(index=False))

