import sqlite3
import pandas as pd

# Load orders_clean.csv into SQLite
con = sqlite3.connect("qc.db")
df = pd.read_csv("orders_clean.csv")
df.to_sql("orders_clean", con, if_exists="replace", index=False)

# --- A2 Boundary Check ---
delivered = df[df["status"] == "delivered"].copy()
exact_10 = int((delivered["delivery_minutes"] == 10.0).sum())
on_time_lte = int((delivered["delivery_minutes"] <= 10.0).sum())
on_time_lt = int((delivered["delivery_minutes"] < 10.0).sum())
total_del = len(delivered)

print("=== A2: KPI BOUNDARY CHECK ===")
print(f"Delivered orders (total):        {total_del}")
print(f"Orders at exactly 10.0 minutes:  {exact_10}")
print(f"On-time orders (<= 10.0 min):    {on_time_lte} -> {on_time_lte / total_del * 100:.2f}%")
print(f"On-time orders (< 10.0 min):     {on_time_lt} -> {on_time_lt / total_del * 100:.2f}%")
print()

# --- A3 SQL vs. Pandas Agreement ---
sql_overall = pd.read_sql("""
    SELECT COUNT(*) AS delivered_orders,
           SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) AS on_time_orders,
           ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
    FROM orders_clean WHERE status = 'delivered'
""", con)

sql_city = pd.read_sql("""
    SELECT city, COUNT(*) AS delivered_orders,
           SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) AS on_time_orders,
           ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
    FROM orders_clean WHERE status = 'delivered' GROUP BY city ORDER BY compliance_pct DESC
""", con)

sql_week = pd.read_sql("""
    SELECT 'Week ' || (CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43) AS week,
           COUNT(*) AS delivered_orders,
           SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) AS on_time_orders,
           ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
    FROM orders_clean WHERE status = 'delivered' GROUP BY week ORDER BY week
""", con)

delivered["on_time"] = (delivered["delivery_minutes"] <= 10.0).astype(int)
pd_overall_pct = round(delivered["on_time"].mean() * 100, 2)
pd_city = (
    delivered.groupby("city", as_index=False)
    .agg(delivered_orders=("order_id", "count"), on_time_orders=("on_time", "sum"))
)
pd_city["compliance_pct"] = (pd_city["on_time_orders"] / pd_city["delivered_orders"] * 100).round(2)
pd_city = pd_city.sort_values("compliance_pct", ascending=False)

print("=== A3: SQL BASELINE ===")
print(sql_overall.to_string(index=False))
print()
print(sql_city.to_string(index=False))
print()
print(sql_week.to_string(index=False))
print()
print("=== A3: PANDAS VERIFICATION ===")
print(f"Pandas Overall Compliance: {pd_overall_pct:.2f}% (Matches SQL: {pd_overall_pct == sql_overall['compliance_pct'].iloc[0]})")
print(pd_city.to_string(index=False))
import math
import sqlite3
import pandas as pd

# Load cleaned orders into SQLite
con = sqlite3.connect("qc.db")
df = pd.read_csv("orders_clean.csv")
df.to_sql("orders_clean", con, if_exists="replace", index=False)

delivered = df[df["status"] == "delivered"].copy()
delivered["on_time"] = (delivered["delivery_minutes"] <= 10.0).astype(int)
delivered["is_late"] = (delivered["delivery_minutes"] > 10.0).astype(int)
delivered["hour"] = pd.to_datetime(delivered["order_ts"]).dt.hour

def get_day_part(h):
    if 7 <= h <= 10:
        return "Morning (07-10)"
    elif 11 <= h <= 14:
        return "Midday (11-14)"
    elif 15 <= h <= 18:
        return "Afternoon (15-18)"
    elif 19 <= h <= 21:
        return "Evening (19-21)"
    else:
        return "Night (22-23)"

delivered["day_part"] = delivered["hour"].apply(get_day_part)
delivered["city_category"] = delivered["city"] + " - " + delivered["category"]

# ==========================================
# A2: KPI BOUNDARY CHECK
# ==========================================
exact_10 = int((delivered["delivery_minutes"] == 10.0).sum())
on_time_lte = int((delivered["delivery_minutes"] <= 10.0).sum())
on_time_lt = int((delivered["delivery_minutes"] < 10.0).sum())
total_del = len(delivered)

print("=== A2: KPI BOUNDARY CHECK ===")
print(f"Delivered orders (total):        {total_del}")
print(f"Orders at exactly 10.0 minutes:  {exact_10}")
print(f"On-time orders (<= 10.0 min):    {on_time_lte} -> {on_time_lte / total_del * 100:.2f}%")
print(f"On-time orders (< 10.0 min):     {on_time_lt} -> {on_time_lt / total_del * 100:.2f}%")
print()

# ==========================================
# A3: SQL vs. PANDAS BASELINE
# ==========================================
sql_overall = pd.read_sql(
    """
    SELECT COUNT(*) AS delivered_orders,
           SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) AS on_time_orders,
           ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
    FROM orders_clean WHERE status = 'delivered'
    """,
    con,
)
sql_city = pd.read_sql(
    """
    SELECT city, COUNT(*) AS delivered_orders,
           SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) AS on_time_orders,
           ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
    FROM orders_clean WHERE status = 'delivered' GROUP BY city ORDER BY compliance_pct DESC
    """,
    con,
)
sql_week = pd.read_sql(
    """
    SELECT 'Week ' || (CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43) AS week,
           COUNT(*) AS delivered_orders,
           SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) AS on_time_orders,
           ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
    FROM orders_clean WHERE status = 'delivered' GROUP BY week ORDER BY week
    """,
    con,
)

pd_overall_pct = round(delivered["on_time"].mean() * 100, 2)
pd_city = (
    delivered.groupby("city", as_index=False)
    .agg(delivered_orders=("order_id", "count"), on_time_orders=("on_time", "sum"))
)
pd_city["compliance_pct"] = (pd_city["on_time_orders"] / pd_city["delivered_orders"] * 100).round(2)
pd_city = pd_city.sort_values("compliance_pct", ascending=False)

print("=== A3: SQL BASELINE ===")
print(sql_overall.to_string(index=False))
print()
print(sql_city.to_string(index=False))
print()
print(sql_week.to_string(index=False))
print()
print("=== A3: PANDAS VERIFICATION ===")
print(f"Pandas Overall Compliance: {pd_overall_pct:.2f}% (Matches SQL: {pd_overall_pct == sql_overall['compliance_pct'].iloc[0]})")
print(pd_city.to_string(index=False))
print()

# ==========================================
# B1 & B2: SQL SEGMENTATION
# ==========================================
with open("sql/b1_dayparts.sql") as f:
    b1_df = pd.read_sql(f.read(), con)
print("=== B1: COMPLIANCE BY DAY-PART (SQL) ===")
print(b1_df.to_string(index=False))
print()

with open("sql/b2_clusters.sql") as f:
    b2_df = pd.read_sql(f.read(), con)
print("=== B2: COMPLIANCE BY CLUSTER (SQL) ===")
print(b2_df.to_string(index=False))
print()

# ==========================================
# B3: CATEGORY & WEAKEST-2 SPLIT (PANDAS)
# ==========================================
b3_cat = (
    delivered.groupby("category", as_index=False)
    .agg(
        orders=("order_id", "count"),
        late_orders=("is_late", "sum"),
        compliance_pct=("on_time", lambda s: round(s.mean() * 100, 2)),
    )
    .sort_values("compliance_pct", ascending=True)
)
print("=== B3: COMPLIANCE BY CATEGORY (PANDAS) ===")
print(b3_cat.to_string(index=False))
print()

weak2 = b3_cat["category"].head(2).tolist()
delivered["time_window"] = delivered["day_part"].apply(
    lambda x: "Evening (19-21)" if x == "Evening (19-21)" else "Other Hours"
)
b3_split = (
    delivered[delivered["category"].isin(weak2)]
    .groupby(["category", "city", "time_window"], as_index=False)
    .agg(
        orders=("order_id", "count"),
        late_orders=("is_late", "sum"),
        compliance_pct=("on_time", lambda s: round(s.mean() * 100, 2)),
    )
)
print("=== B3: WEAKEST TWO CATEGORIES SPLIT BY CITY & EVENING VS OTHER HOURS ===")
print(b3_split.to_string(index=False))
print()

# ==========================================
# B4: TOP 3 BOTTLENECK PATTERNS
# ==========================================
overall_late_rate = delivered["is_late"].mean()

def top_bottleneck(data, group_col, family_name):
    agg = data.groupby(group_col, as_index=False).agg(
        orders=("order_id", "count"),
        late_orders=("is_late", "sum"),
    )
    agg["compliance_pct"] = (1 - agg["late_orders"] / agg["orders"]) * 100
    agg["excess_late"] = agg["late_orders"] - (agg["orders"] * overall_late_rate)
    top = agg.sort_values("excess_late", ascending=False).iloc[0]
    return {
        "Family": family_name,
        "Segment": top[group_col],
        "Orders": int(top["orders"]),
        "Compliance (%)": round(top["compliance_pct"], 2),
        "Excess Late Orders": round(top["excess_late"], 1),
    }

b4_results = pd.DataFrame(
    [
        top_bottleneck(delivered, "day_part", "Day-Part"),
        top_bottleneck(delivered, "cluster", "Cluster"),
        top_bottleneck(delivered, "city_category", "City x Category"),
    ]
).sort_values("Excess Late Orders", ascending=False)

print("=== B4: TOP 3 BOTTLENECK PATTERNS ===")
print(b4_results.to_string(index=False))
print()

# ==========================================
# B5: EVIDENCE CHECK (95% CONFIDENCE INTERVALS)
# ==========================================
def compare_groups(label, seg_series, comp_series):
    n1, n2 = len(seg_series), len(comp_series)
    m1, m2 = seg_series.mean(), comp_series.mean()
    s1, s2 = seg_series.std(ddof=1), comp_series.std(ddof=1)

    gap = m1 - m2
    se = math.sqrt((s1**2 / n1) + (s2**2 / n2))
    ci_low = gap - 1.96 * se
    ci_high = gap + 1.96 * se
    includes_zero = "Yes" if (ci_low <= 0 <= ci_high) else "No"

    return {
        "Comparison": label,
        "Seg Mean": round(m1, 2),
        "Comp Mean": round(m2, 2),
        "Gap (min)": round(gap, 2),
        "SE": round(se, 3),
        "95% CI": f"[{ci_low:+.2f}, {ci_high:+.2f}]",
        "Includes 0?": includes_zero,
    }

b5_results = pd.DataFrame(
    [
        compare_groups(
            "Evening vs. Other Day-Parts",
            delivered.loc[delivered["day_part"] == "Evening (19-21)", "delivery_minutes"],
            delivered.loc[delivered["day_part"] != "Evening (19-21)", "delivery_minutes"],
        ),
        compare_groups(
            "Whitefield vs. Other Clusters",
            delivered.loc[delivered["cluster"] == "Whitefield", "delivery_minutes"],
            delivered.loc[delivered["cluster"] != "Whitefield", "delivery_minutes"],
        ),
        compare_groups(
            "Mumbai F&V vs. Other Mumbai Cats",
            delivered.loc[(delivered["city"] == "Mumbai") & (delivered["category"] == "Fruits & Vegetables"), "delivery_minutes"],
            delivered.loc[(delivered["city"] == "Mumbai") & (delivered["category"] != "Fruits & Vegetables"), "delivery_minutes"],
        ),
        compare_groups(
            "Ice Cream vs. Grocery (All Hours)",
            delivered.loc[delivered["category"] == "Ice Cream & Frozen", "delivery_minutes"],
            delivered.loc[delivered["category"] == "Grocery & Staples", "delivery_minutes"],
        ),
        compare_groups(
            "Ice Cream vs. Grocery (Non-Evening)",
            delivered.loc[(delivered["category"] == "Ice Cream & Frozen") & (delivered["day_part"] != "Evening (19-21)"), "delivery_minutes"],
            delivered.loc[(delivered["category"] == "Grocery & Staples") & (delivered["day_part"] != "Evening (19-21)"), "delivery_minutes"],
        ),
    ]
)

print("=== B5: EVIDENCE CHECK (95% CONFIDENCE INTERVALS) ===")
print(b5_results.to_string(index=False))
print()

# ==========================================
# E3 (X1): DISTANCE BUCKETS
# ==========================================
with open("sql/e3_distance.sql") as f:
    e3_df = pd.read_sql(f.read(), con)
print("=== E3 (X1): DISTANCE BUCKET ANALYSIS ===")
print(e3_df.to_string(index=False))
