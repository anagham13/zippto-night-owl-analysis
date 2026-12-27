import pandas as pd

# Load original orders
orders = pd.read_csv("data/orders.csv")

# Remove exact duplicate rows
orders = orders.drop_duplicates()

# Remove test orders
orders = orders[orders["is_test"] == False]

# Convert timestamps into a consistent format
# Separate UTC timestamps from IST timestamps
utc_mask = orders["created_at"].astype(str).str.endswith("Z")

# Create an empty column for converted timestamps
orders["created_at_ist"] = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

# Convert Legacy POS timestamps from UTC to IST
orders.loc[utc_mask, "created_at_ist"] = (
    pd.to_datetime(
        orders.loc[utc_mask, "created_at"],
        utc=True,
        format="mixed"
    ).dt.tz_convert("Asia/Kolkata")
)

# Treat App timestamps as already being in IST
orders.loc[~utc_mask, "created_at_ist"] = (
    pd.to_datetime(
        orders.loc[~utc_mask, "created_at"],
        format="mixed"
    ).dt.tz_localize("Asia/Kolkata")
)

# Display the results
print("\nFirst five converted timestamps:")
print(orders[["source_system", "created_at", "created_at_ist"]].head())

print("\nRows remaining:", len(orders))

# Show cleaning results
print("Original rows:", 340249)
print("Rows after removing exact duplicates and test orders:", len(orders))

print("\nFirst five cleaned timestamps:")
print(orders["created_at"].head())
# Check city names before cleaning
print("\nCity names before cleaning:")
print(orders["city"].value_counts(dropna=False))
# Standardise city names

city_mapping = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

# Remove extra spaces and standardise capitalisation
orders["city"] = orders["city"].str.strip().str.lower()

# Replace different names with standard city names
orders["city"] = orders["city"].map(city_mapping).fillna(orders["city"])

# Display cleaned city names
print("\nCity names after cleaning:")
print(orders["city"].value_counts())
# Find duplicate order IDs
duplicate_orders = orders[
    orders["order_id"].duplicated(keep=False)
]

print("\nNumber of rows with duplicate order IDs:")
print(len(duplicate_orders))

# Display sample duplicate records
print("\nSample duplicate order records:")
print(
    duplicate_orders[
        ["order_id", "status", "gmv", "discount", "city"]
    ].head(15)
)
# Check statuses of duplicate order IDs
print("\nDuplicate order status breakdown:")
print(duplicate_orders["status"].value_counts())

# Show duplicate order examples
print("\nSample duplicate records:")
print(
    duplicate_orders[
        ["order_id", "status", "gmv", "city"]
    ].head(20).to_string(index=False)
)
# Check how many different statuses each order ID has
status_check = orders.groupby("order_id")["status"].nunique()

print("\nOrder IDs with multiple statuses:")
print((status_check > 1).sum())

# Show examples
print("\nExamples of order IDs with multiple statuses:")
print(
    orders[
        orders["order_id"].isin(status_check[status_check > 1].index)
    ][["order_id", "status", "gmv", "city"]].head(20)
)
# Check whether duplicate order IDs have different GMV values
gmv_check = orders.groupby("order_id")["gmv"].nunique()

print("\nOrder IDs with different GMV values:")
print((gmv_check > 1).sum())

# Check repeated order IDs with different delivery times
delivery_check = orders.groupby("order_id")["delivered_minutes"].nunique()

print("\nOrder IDs with different delivery times:")
print((delivery_check > 1).sum())
# Inspect refund records
refunds = orders[orders["status"] == "refunded"]

print("\nTotal refund records:")
print(len(refunds))

print("\nRefund sample:")
print(
    refunds[
        ["order_id", "gmv", "discount", "city"]
    ].head(10).to_string(index=False)
)

# Check exact status names after cleaning
print("\nAll status names:")
print(orders["status"].unique())

print("\nStatus counts:")
print(orders["status"].value_counts(dropna=False))
# Inspect refund records
refunds = orders[orders["status"] == "REFUNDED"]

print("\nTotal refund records:")
print(len(refunds))

print("\nRefund GMV values:")
print(refunds["gmv"].head(10).to_string(index=False))

print("\nNumber of negative GMV values:")
print((refunds["gmv"] < 0).sum())
# Save cleaned working dataset
orders.to_csv("outputs/cleaned_orders.csv", index=False)

print("\nCleaned dataset saved successfully!")
# Check duplicate order IDs in the cleaned dataset
duplicate_ids = orders[
    orders["order_id"].duplicated(keep=False)
]

print("\nRows belonging to duplicate order IDs:")
print(len(duplicate_ids))

print("\nNumber of unique duplicate order IDs:")
print(duplicate_ids["order_id"].nunique())

# Check which columns have different values
print("\nColumns with differences in duplicate records:")

for column in orders.columns:
    differences = duplicate_ids.groupby("order_id")[column].nunique()
    if (differences > 1).any():
        print(column)
        # Inspect duplicate records from different systems
print("\nDuplicate order examples:")

print(
    duplicate_ids[
        [
            "order_id",
            "source_system",
            "status",
            "created_at",
            "gmv",
            "discount",
            "city"
        ]
    ].head(20).to_string(index=False)
)
# Compare converted timestamps for duplicate order IDs

duplicate_time_check = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

print("\nDuplicate timestamp comparison:")

print(
    duplicate_time_check[
        [
            "order_id",
            "source_system",
            "created_at",
            "created_at_ist"
        ]
    ].head(20).to_string(index=False)
)
# Check timestamp differences for each duplicate order ID

timestamp_check = duplicate_ids.groupby("order_id").agg(
    timestamp_count=("created_at_ist", "nunique"),
    source_count=("source_system", "nunique")
)

print("\nDuplicate IDs with different timestamps:")
print((timestamp_check["timestamp_count"] > 1).sum())

print("\nDuplicate IDs with multiple source systems:")
print((timestamp_check["source_count"] > 1).sum())
# Check exact duplicate records, ignoring source system
comparison_columns = [
    col for col in orders.columns
    if col not in ["source_system"]
]

exact_duplicates = orders.duplicated(
    subset=comparison_columns,
    keep="first"
)

print("\nExact duplicate rows ignoring source system:")
print(exact_duplicates.sum())
# Check duplicates using standardised timestamps
comparison_columns = [
    col for col in orders.columns
    if col not in ["source_system", "created_at"]
]

normalised_duplicates = orders.duplicated(
    subset=comparison_columns,
    keep="first"
)

print("\nDuplicates after timestamp standardisation:")
print(normalised_duplicates.sum())
# Check duplicate order IDs after timestamp standardisation

duplicate_orders = orders[
    orders.duplicated(subset=["order_id"], keep=False)
].sort_values("order_id")

print("\nDuplicate order ID records:")
print(duplicate_orders.shape)

print("\nDuplicate records by source system:")
print(duplicate_orders["source_system"].value_counts())

print("\nSample duplicate records:")
print(
    duplicate_orders[
        ["order_id", "source_system", "created_at_ist", "status", "gmv"]
    ].head(10)
)
# Prefer app records when the same order exists in both systems

orders["source_priority"] = orders["source_system"].map({
    "app": 1,
    "legacy_pos": 2
})

orders = orders.sort_values("source_priority")

rows_before_deduplication = len(orders)

orders = orders.drop_duplicates(
    subset=["order_id"],
    keep="first"
)

rows_removed = rows_before_deduplication - len(orders)

orders = orders.drop(columns=["source_priority"])

print("\nDuplicate order rows removed:", rows_removed)
print("Rows remaining after deduplication:", len(orders))
print("Remaining duplicate order IDs:", orders["order_id"].duplicated().sum())
# Final data quality checks

print("\nFinal data quality checks:")

print("\nStatus counts:")
print(orders["status"].value_counts())

print("\nTest orders remaining:")
print(orders["is_test"].sum())

print("\nMissing values:")
print(orders.isnull().sum())

print("\nCity counts:")
print(orders["city"].value_counts())
# Create delivered orders dataset

delivered_orders = orders[
    orders["status"] == "DELIVERED"
].copy()

print("\nDelivered orders dataset:")
print("Total delivered orders:", len(delivered_orders))

delivered_orders.to_csv(
    "outputs/delivered_orders.csv",
    index=False
)

print("Delivered orders file saved successfully!")
# Separate night and day orders

delivered_orders["hour"] = delivered_orders["created_at_ist"].dt.hour

delivered_orders["time_period"] = delivered_orders["hour"].apply(
    lambda x: "Night" if 0 <= x < 4 else "Day"
)

print("\nNight and Day order counts:")
print(delivered_orders["time_period"].value_counts())
# Calculate Average Order Value (AOV)

aov = delivered_orders.groupby("time_period")["gmv"].mean()

print("\nAverage Order Value:")
print(aov)
# Calculate on-time delivery percentage

delivered_orders["on_time"] = (
    delivered_orders["delivered_minutes"]
    <= delivered_orders["promised_minutes"]
)

on_time_rate = delivered_orders.groupby("time_period")["on_time"].mean() * 100

print("\nOn-time delivery percentage:")
print(on_time_rate)
# Contribution margin calculation

# Use orders since launch date
analysis_orders = delivered_orders[
    delivered_orders["created_at_ist"]
    >= pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
].copy()

# Load store information
stores = pd.read_csv("data/stores.csv")

# Add night-enabled information to orders
analysis_orders = analysis_orders.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)

# Add rider cost based on order hour
rider_costs = {
    0: 58, 1: 58, 2: 58, 3: 58,
    4: 42, 5: 42,
    6: 34, 7: 34, 8: 34, 9: 34,
    10: 34, 11: 34, 12: 34, 13: 34,
    14: 34, 15: 34, 16: 34, 17: 34,
    18: 34, 19: 34, 20: 34, 21: 34,
    22: 42, 23: 42
}

analysis_orders["hour"] = analysis_orders["created_at_ist"].dt.hour

analysis_orders["rider_cost"] = (
    analysis_orders["hour"].map(rider_costs)
)

# Identify each store's night orders per date
analysis_orders["order_date"] = (
    analysis_orders["created_at_ist"].dt.date
)

night_store_counts = (
    analysis_orders[
        (analysis_orders["time_period"] == "Night")
        & (analysis_orders["night_enabled"] == True)
    ]
    .groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_orders")
)

analysis_orders = analysis_orders.merge(
    night_store_counts,
    on=["store_id", "order_date"],
    how="left"
)

# Allocate night store cost across that store's night orders
analysis_orders["store_cost"] = 0.0

night_mask = (
    (analysis_orders["time_period"] == "Night")
    & (analysis_orders["night_enabled"] == True)
)

analysis_orders.loc[night_mask, "store_cost"] = (
    2300 / analysis_orders.loc[night_mask, "night_orders"]
)

# Calculate revenue and contribution margin
analysis_orders["net_revenue"] = (
    0.22 * (analysis_orders["gmv"] - analysis_orders["discount"])
    + analysis_orders["delivery_fee"]
)

analysis_orders["contribution_margin"] = (
    analysis_orders["net_revenue"]
    - 7
    - analysis_orders["rider_cost"]
    - analysis_orders["store_cost"]
)

print("\nContribution margin per order:")
print(
    analysis_orders.groupby("time_period")[
        "contribution_margin"
    ].mean()
)

print("\nNight contribution margin by city:")
print(
    analysis_orders[
        analysis_orders["time_period"] == "Night"
    ].groupby("city")["contribution_margin"].mean()
)
# Calculate night repeat customer rate

night_orders = analysis_orders[
    analysis_orders["time_period"] == "Night"
]

night_customer_orders = (
    night_orders.groupby("customer_id")["order_id"].nunique()
)

repeat_customers = (night_customer_orders >= 2).sum()
total_night_customers = night_customer_orders.count()

repeat_rate = (
    repeat_customers / total_night_customers
) * 100

print("\nNight repeat customer analysis:")
print("Total night customers:", total_night_customers)
print("Repeat night customers:", repeat_customers)
print("Night repeat rate:", round(repeat_rate, 2), "%")
# Calculate refund rate for night and day

refunds = orders[
    (orders["status"] == "REFUNDED")
    & (orders["created_at_ist"] >= pd.Timestamp(
        "2026-09-28", tz="Asia/Kolkata"
    ))
].copy()

refunds["hour"] = refunds["created_at_ist"].dt.hour

refunds["time_period"] = refunds["hour"].apply(
    lambda x: "Night" if 0 <= x < 4 else "Day"
)

# Count delivered orders and refunds by time period
delivered_counts = analysis_orders.groupby("time_period")["order_id"].nunique()

refund_counts = refunds.groupby("time_period")["order_id"].nunique()

refund_rate = (
    refund_counts / (delivered_counts + refund_counts)
) * 100

print("\nRefund rate comparison:")
print("Refund records:")
print(refund_counts)

print("\nRefund rate percentage:")
print(refund_rate)
# Calculate net GMV by city since launch

since_launch = orders[
    orders["created_at_ist"] >= pd.Timestamp(
        "2026-09-28", tz="Asia/Kolkata"
    )
].copy()

net_gmv = (
    since_launch.groupby("city")["gmv"].sum()
    - since_launch.groupby("city")["discount"].sum()
)

print("\nNet GMV by city since launch:")
print(net_gmv.round(2))
# Night order share since launch

total_orders = len(analysis_orders)

night_count = (
    analysis_orders["time_period"] == "Night"
).sum()

night_share = (night_count / total_orders) * 100

print("\nNight order share since launch:")
print("Total delivered orders:", total_orders)
print("Night delivered orders:", night_count)
print("Night order share:", round(night_share, 2), "%")
# Free delivery experiment analysis

experiment = pd.read_csv("data/experiment_assignment.csv")

# Count night orders for each customer
night_customer_counts = (
    analysis_orders[
        analysis_orders["time_period"] == "Night"
    ]
    .groupby("customer_id")["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

# Keep every assigned customer, including those with zero orders
experiment_results = experiment.merge(
    night_customer_counts,
    on="customer_id",
    how="left"
)

experiment_results["night_orders"] = (
    experiment_results["night_orders"].fillna(0)
)

# Compare control and free delivery groups
experiment_summary = experiment_results.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    total_night_orders=("night_orders", "sum"),
    avg_night_orders_per_user=("night_orders", "mean")
)

print("\nExperiment results:")
print(experiment_summary)

# Calculate percentage lift
control = experiment_summary.loc[
    "control", "avg_night_orders_per_user"
]

free_delivery = experiment_summary.loc[
    "free_delivery", "avg_night_orders_per_user"
]

lift = ((free_delivery - control) / control) * 100

print("\nNight order lift from free delivery:")
print(round(lift, 2), "%")
# Night order conversion rate

experiment_results["placed_night_order"] = (
    experiment_results["night_orders"] > 0
)

conversion_summary = experiment_results.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    customers_who_ordered=("placed_night_order", "sum")
)

conversion_summary["conversion_rate"] = (
    conversion_summary["customers_who_ordered"]
    / conversion_summary["assigned_users"] * 100
)

print("\nNight order conversion:")
print(conversion_summary.round(2))
# AOV by experiment group

# Night AOV by experiment group

night_experiment_orders = analysis_orders[
    analysis_orders["time_period"] == "Night"
].merge(
    experiment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="inner"
)

aov_summary = night_experiment_orders.groupby(
    "experiment_group"
).agg(
    total_gmv=("gmv", "sum"),
    total_orders=("order_id", "nunique")
)

aov_summary["AOV"] = (
    aov_summary["total_gmv"] / aov_summary["total_orders"]
)

print("\nCorrected Night AOV by experiment group:")
print(aov_summary.round(2))
# Contribution margin by experiment group

night_experiment_orders["experiment_cm"] = (
    night_experiment_orders["net_revenue"]
    - 7
    - night_experiment_orders["rider_cost"]
    - night_experiment_orders["store_cost"]
)

cm_summary = night_experiment_orders.groupby(
    "experiment_group"
).agg(
    total_contribution_margin=("experiment_cm", "sum"),
    total_orders=("order_id", "nunique")
)

cm_summary["CM_per_order"] = (
    cm_summary["total_contribution_margin"]
    / cm_summary["total_orders"]
)

print("\nContribution margin by experiment group:")
print(cm_summary.round(2))
# Statistical significance test for night orders

from scipy.stats import mannwhitneyu

control_orders = experiment_results.loc[
    experiment_results["experiment_group"] == "control",
    "night_orders"
]

free_orders = experiment_results.loc[
    experiment_results["experiment_group"] == "free_delivery",
    "night_orders"
]

test_result = mannwhitneyu(
    control_orders,
    free_orders,
    alternative="two-sided"
)

print("\nStatistical significance test:")
print("P-value:", test_result.pvalue)
# 95% Confidence Interval for experiment lift

import numpy as np

control_values = control_orders.to_numpy()
free_values = free_orders.to_numpy()

difference = free_values.mean() - control_values.mean()

se = np.sqrt(
    free_values.var(ddof=1) / len(free_values)
    + control_values.var(ddof=1) / len(control_values)
)

lower = difference - 1.96 * se
upper = difference + 1.96 * se

print("\n95% Confidence Interval:")
print("Difference:", round(difference, 4))
print("Lower limit:", round(lower, 4))
print("Upper limit:", round(upper, 4))
experiment = pd.read_csv("data/experiment_assignment.csv")

print("\nAssignment dates:")
print(experiment["assigned_at"].value_counts())
# Weekly experiment performance

weekly_orders = night_experiment_orders.copy()

weekly_orders["week"] = (
    weekly_orders["created_at_ist"].dt.to_period("W").astype(str)
)

weekly_summary = weekly_orders.groupby(
    ["week", "experiment_group"]
).agg(
    total_night_orders=("order_id", "nunique"),
    active_customers=("customer_id", "nunique")
)

print("\nWeekly experiment performance:")
print(weekly_summary)
# Weekly orders per assigned customer

weekly_rates = weekly_summary[
    "total_night_orders"
].unstack("experiment_group")

group_sizes = experiment.groupby(
    "experiment_group"
)["customer_id"].nunique()

weekly_rates["control_per_user"] = (
    weekly_rates["control"] / group_sizes["control"]
)

weekly_rates["free_delivery_per_user"] = (
    weekly_rates["free_delivery"] / group_sizes["free_delivery"]
)

weekly_rates["weekly_lift_percent"] = (
    (weekly_rates["free_delivery_per_user"]
     / weekly_rates["control_per_user"] - 1) * 100
)

print("\nWeekly lift:")
print(weekly_rates.round(4))
# Question 2: Net GMV by city since launch

launch_date = pd.Timestamp(
    "2026-09-28", tz="Asia/Kolkata"
)

gmv_data = orders[
    (orders["created_at_ist"] >= launch_date)
    & (orders["status"].isin(["DELIVERED", "REFUNDED"]))
].copy()

net_gmv_city = (
    gmv_data.groupby("city")["gmv"]
    .sum()
    .sort_values(ascending=False)
)

print("\nNet GMV by city since launch:")
print(net_gmv_city.round(2))
# Question 4: AOV for night and day since launch

aov_check = analysis_orders.groupby(
    "time_period"
).agg(
    total_gmv=("gmv", "sum"),
    total_orders=("order_id", "nunique")
)

aov_check["AOV"] = (
    aov_check["total_gmv"] / aov_check["total_orders"]
)

print("\nAOV since launch:")
print(aov_check.round(2))
# Question 5: On-time delivery percentage

analysis_orders["on_time"] = (
    analysis_orders["delivered_minutes"]
    <= analysis_orders["promised_minutes"]
)

ontime_summary = analysis_orders.groupby(
    "time_period"
).agg(
    total_orders=("order_id", "nunique"),
    on_time_orders=("on_time", "sum")
)

ontime_summary["on_time_percentage"] = (
    ontime_summary["on_time_orders"]
    / ontime_summary["total_orders"] * 100
)

print("\nOn-time delivery percentage:")
print(ontime_summary.round(2))

# ==========================================
# ZIPPTО PROJECT - REMAINING ANALYSIS
# QUESTIONS 5 TO 9
# ==========================================

# QUESTION 5: ON-TIME DELIVERY %

analysis_orders["on_time"] = (
    analysis_orders["delivered_minutes"]
    <= analysis_orders["promised_minutes"]
)

ontime_summary = analysis_orders.groupby("time_period").agg(
    total_orders=("order_id", "nunique"),
    on_time_orders=("on_time", "sum")
)

ontime_summary["on_time_percentage"] = (
    ontime_summary["on_time_orders"]
    / ontime_summary["total_orders"] * 100
)

print("\nQUESTION 5 - ON TIME %")
print(ontime_summary.round(2))


# QUESTION 6: CONTRIBUTION MARGIN PER ORDER
# First calculate the store-night fixed cost allocation.
# Include every night-enabled store-night since launch,
# including store-nights with zero orders.

stores = pd.read_csv("data/stores.csv")

night_orders_all = analysis_orders[
    analysis_orders["time_period"] == "Night"
].copy()

night_orders_all = night_orders_all.merge(
    stores[["store_id", "night_enabled"]],
    on="store_id",
    how="left"
)
print("Columns after merge:", night_orders_all.columns.tolist())
night_orders_all["order_date"] = (
    night_orders_all["created_at_ist"].dt.date
)

# Count delivered orders by enabled store and date
night_counts = (
    night_orders_all[
        night_orders_all["store_id"].isin(
    stores.loc[
        stores["night_enabled"].astype(str).str.strip().str.lower().isin(["true", "1", "yes"]),
        "store_id"
    ]
)
    ]
    .groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="night_order_count")
)

night_orders_all = night_orders_all.merge(
    night_counts,
    on=["store_id", "order_date"],
    how="left"
)

# Allocate store cost across delivered night orders
night_orders_all["store_cost"] = 0.0

mask = night_orders_all["store_id"].isin(
    stores.loc[
        stores["night_enabled"].astype(str).str.strip().str.lower().isin(["true", "1", "yes"]),
        "store_id"
    ]
)

night_orders_all.loc[mask, "store_cost"] = (
    2300 / night_orders_all.loc[mask, "night_order_count"]
)

# Calculate rider cost
rider_cost_data = pd.read_csv("data/cost_rider_by_hour.csv")

rider_costs = dict(zip(
    rider_cost_data["hour"],
    rider_cost_data["rider_cost_per_order"]
))

night_orders_all["hour"] = (
    night_orders_all["created_at_ist"].dt.hour
)

night_orders_all["rider_cost"] = (
    night_orders_all["hour"].map(rider_costs)
)

night_orders_all["net_revenue"] = (
    0.22 * (
        night_orders_all["gmv"] -
        night_orders_all["discount"]
    )
    + night_orders_all["delivery_fee"]
)

night_orders_all["contribution_margin"] = (
    night_orders_all["net_revenue"]
    - 7
    - night_orders_all["rider_cost"]
    - night_orders_all["store_cost"]
)

# Day contribution margin
day_orders = analysis_orders[
    analysis_orders["time_period"] == "Day"
].copy()

day_orders["hour"] = day_orders["created_at_ist"].dt.hour

day_orders["rider_cost"] = (
    day_orders["hour"].map(rider_costs)
)

day_orders["net_revenue"] = (
    0.22 * (day_orders["gmv"] - day_orders["discount"])
    + day_orders["delivery_fee"]
)

day_orders["contribution_margin"] = (
    day_orders["net_revenue"]
    - 7
    - day_orders["rider_cost"]
)

print("\nQUESTION 6 - CONTRIBUTION MARGIN")

print("Day CM per order:",
      round(day_orders["contribution_margin"].mean(), 2))

print("Night CM per order:",
      round(night_orders_all["contribution_margin"].mean(), 2))


# QUESTION 7: WORST CITY FOR NIGHT CONTRIBUTION MARGIN

print("\nQUESTION 7 - NIGHT CM BY CITY")

city_night_cm = (
    night_orders_all.groupby("city")["contribution_margin"]
    .mean()
    .sort_values()
)

print(city_night_cm.round(2))


# QUESTION 8: NIGHT REPEAT RATE

night_customer_counts = (
    night_orders_all.groupby("customer_id")["order_id"]
    .nunique()
)

total_night_customers = len(night_customer_counts)

repeat_night_customers = (
    night_customer_counts >= 2
).sum()

repeat_rate = (
    repeat_night_customers / total_night_customers * 100
)

print("\nQUESTION 8 - NIGHT REPEAT RATE")
print("Total customers:", total_night_customers)
print("Repeat customers:", repeat_night_customers)
print("Repeat rate:", round(repeat_rate, 2), "%")


# QUESTION 9: REFUNDED GMV AS % OF GMV

refund_data = orders[
    (orders["created_at_ist"] >= launch_date)
    & (orders["status"] == "REFUNDED")
].copy()

refund_data["hour"] = (
    refund_data["created_at_ist"].dt.hour
)

refund_data["time_period"] = refund_data["hour"].apply(
    lambda x: "Night" if 0 <= x < 4 else "Day"
)

delivered_gmv = analysis_orders.groupby(
    "time_period"
)["gmv"].sum()

refunded_gmv = (
    refund_data.groupby("time_period")["gmv"].sum().abs()
)

refund_summary = pd.DataFrame({
    "delivered_gmv": delivered_gmv,
    "refunded_gmv": refunded_gmv
}).fillna(0)

refund_summary["refund_rate_percentage"] = (
    refund_summary["refunded_gmv"]
    / (
        refund_summary["delivered_gmv"]
        + refund_summary["refunded_gmv"]
    ) * 100
)

print("\nQUESTION 9 - REFUND RATE")
print(refund_summary.round(2))


# EXPERIMENT - RANDOMIZATION CHECK

print("\nEXPERIMENT - ASSIGNED USERS")
print(experiment["experiment_group"].value_counts())


# EXPERIMENT - GROUP CONVERSION AND FREQUENCY

print("\nEXPERIMENT - SUMMARY")
print(experiment_summary.round(4))


# DATA QUALITY FINAL CHECK

print("\nDATA QUALITY CHECK")
print("Cleaned rows:", len(orders))
print("Delivered orders:", len(delivered_orders))
print("Remaining duplicate IDs:", orders["order_id"].duplicated().sum())
print("Remaining test orders:", orders["is_test"].sum())
# QUESTION 6: CONTRIBUTION MARGIN PER ORDER

# Revenue after discounts
analysis_orders["net_revenue"] = (
    0.22 * (analysis_orders["gmv"] - analysis_orders["discount"])
    + analysis_orders["delivery_fee"]
)

# Rider cost by hour
analysis_orders["rider_cost"] = analysis_orders["hour"].map(rider_costs)

# Packaging cost
analysis_orders["packaging_cost"] = 7.0

# Contribution before fixed night store costs
analysis_orders["contribution_before_store"] = (
    analysis_orders["net_revenue"]
    - analysis_orders["rider_cost"]
    - analysis_orders["packaging_cost"]
)

# Number of calendar nights since launch
last_date = analysis_orders["created_at_ist"].max().normalize()
first_date = launch_date.normalize()
total_nights = len(pd.date_range(first_date, last_date, freq="D"))

# Count night-enabled stores
night_enabled_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(["true", "1"])
]

total_night_store_cost = (
    len(night_enabled_stores) * total_nights * 2300
)

# Day contribution margin per order
day_orders = analysis_orders[
    analysis_orders["time_period"] == "Day"
]

day_cm = (
    day_orders["contribution_before_store"].sum()
    / len(day_orders)
)

# Night contribution margin per order
night_orders = analysis_orders[
    analysis_orders["time_period"] == "Night"
]

night_cm = (
    night_orders["contribution_before_store"].sum()
    - total_night_store_cost
) / len(night_orders)

print("\nQUESTION 6: CONTRIBUTION MARGIN")
print("Number of nights:", total_nights)
print("Night-enabled stores:", len(night_enabled_stores))
print("Total night store cost:", total_night_store_cost)
print("Day contribution margin per order:", round(day_cm, 2))
print("Night contribution margin per order:", round(night_cm, 2))
# QUESTION 6: CONTRIBUTION MARGIN

# Calculate net revenue
analysis_orders["net_revenue"] = (
    0.22 * (analysis_orders["gmv"] - analysis_orders["discount"])
    + analysis_orders["delivery_fee"]
)

# Calculate rider cost
analysis_orders["rider_cost"] = analysis_orders["hour"].map(rider_costs)

# Packaging cost
analysis_orders["packaging_cost"] = 7

# Contribution before night store cost
analysis_orders["contribution"] = (
    analysis_orders["net_revenue"]
    - analysis_orders["rider_cost"]
    - analysis_orders["packaging_cost"]
)

# Calculate total calendar nights since launch
last_date = analysis_orders["created_at_ist"].max().date()
first_date = launch_date.date()
total_nights = (last_date - first_date).days + 1

# Count night-enabled stores
night_enabled_stores = stores[
    stores["night_enabled"].astype(str).str.lower().isin(["true", "1"])
]

# Total fixed night store cost
total_store_cost = len(night_enabled_stores) * total_nights * 2300

# Day contribution margin per order
day_data = analysis_orders[
    analysis_orders["time_period"] == "Day"
]

day_cm = day_data["contribution"].sum() / len(day_data)

# Night contribution margin per order
night_data = analysis_orders[
    analysis_orders["time_period"] == "Night"
]

night_cm = (
    night_data["contribution"].sum() - total_store_cost
) / len(night_data)

print("\nQUESTION 6: CONTRIBUTION MARGIN")
print("Total nights:", total_nights)
print("Night-enabled stores:", len(night_enabled_stores))
print("Total night store cost: ₹", total_store_cost)
print("Day contribution margin per order: ₹", round(day_cm, 2))
print("Night contribution margin per order: ₹", round(night_cm, 2))
print("Stores columns:", stores.columns.tolist())
print("Night orders columns:", night_orders_all.columns.tolist())
# QUESTION 7: CITY WITH LOWEST NIGHT CONTRIBUTION MARGIN

night_data = analysis_orders[
    analysis_orders["time_period"] == "Night"
].copy()

city_contribution = night_data.groupby("city").agg(
    total_contribution=("contribution", "sum"),
    night_orders=("order_id", "nunique")
)

city_store_counts = night_enabled_stores.groupby("city").size()

city_contribution["night_store_cost"] = (
    city_store_counts * total_nights * 2300
)

city_contribution["contribution_margin_per_order"] = (
    city_contribution["total_contribution"]
    - city_contribution["night_store_cost"]
) / city_contribution["night_orders"]

city_contribution = city_contribution.sort_values(
    "contribution_margin_per_order"
)

print("\nQUESTION 7: CITY WITH LOWEST NIGHT CONTRIBUTION MARGIN")
print(city_contribution.round(2))
# QUESTION 8: NIGHT REPEAT RATE

night_customer_orders = night_data.groupby("customer_id")["order_id"].nunique()

total_night_customers = len(night_customer_orders)

repeat_night_customers = (
    night_customer_orders >= 2
).sum()

night_repeat_rate = (
    repeat_night_customers / total_night_customers
) * 100

print("\nQUESTION 8: NIGHT REPEAT RATE")
print("Total night customers:", total_night_customers)
print("Repeat night customers:", repeat_night_customers)
print("Night repeat rate:", round(night_repeat_rate, 2), "%")
# QUESTION 9: REFUND RATE - NIGHT VS DAY

refund_data = orders[
    (orders["created_at_ist"] >= launch_date)
    & (orders["status"] == "REFUNDED")
].copy()

refund_data["hour"] = refund_data["created_at_ist"].dt.hour

refund_data["time_period"] = refund_data["hour"].apply(
    lambda x: "Night" if 0 <= x < 4 else "Day"
)

refund_summary = refund_data.groupby("time_period")["gmv"].sum().abs()

delivered_gmv = analysis_orders.groupby("time_period")["gmv"].sum()

refund_rate = (
    refund_summary / delivered_gmv
) * 100

print("\nQUESTION 9: REFUND RATE")
print("Refunded GMV:")
print(refund_summary)
print("\nDelivered GMV:")
print(delivered_gmv)
print("\nRefund rate (%):")
print(refund_rate.round(2))
print("\nQUESTION 12: EXPERIMENT RESULT")
print(experiment_summary)
print("Percentage lift:",
      round((0.746706 / 0.650129 - 1) * 100, 2), "%")