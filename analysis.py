import pandas as pd
import numpy as np
import json
orders = pd.read_csv("orders.csv")
customers = pd.read_csv("customers.csv")
stores = pd.read_csv("stores.csv")
riders = pd.read_csv("riders.csv")
experiment = pd.read_csv("experiment_assignment.csv")
print("Orders:", orders.shape)
print("Customers:", customers.shape)
print("Stores:", stores.shape)
print("Riders:", riders.shape)
print(orders.head())
print(orders.info())

#Remove duplicate order rows
before = len(orders)
orders = orders.drop_duplicates(
    subset = ["order_id", "status"],
    keep = "first"
)
print("Duplicate rows removed:", before - len(orders))


#Fix city names
orders["city"] = orders["city"].str.strip().str.lower()

city_names = {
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

orders["city"] = orders["city"].replace(city_names)

print("Corrected city counts:")
print(orders["city"].value_counts())

#Convert timetstamps to IST

utc_rows = orders["source_system"] == "legacy_pos"
utc_time = pd.to_datetime(
    orders.loc[utc_rows, "created_at"],
    format = "mixed",
    utc = True
)
ist_time = pd.to_datetime(
    orders.loc[~utc_rows, "created_at"],
    format = "mixed"
)
orders["created_at"] = pd.Series(
    index = orders.index,
    dtype = "datetime64[ns]"
)
orders.loc[utc_rows, "created_at"] = (
    utc_time.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
)
orders.loc[~utc_rows, "created_at"] = ist_time


#remove test orders

orders = orders[orders["is_test"] == False]

#keep delivered and refund records
orders = orders[orders["status"].isin(["DELIVERED", "REFUNDED"])].copy()
print("Cleaned rows:", len(orders))
print("City names:", orders["city"].unique())
print("UTC raw rows:", utc_rows.sum())

#Question 1:Total delivered orders

delivered = orders[orders["status"] == "DELIVERED"].copy()
print("\nQuestion 1")
print("Total delivered orders:", len(delivered))

#Launch date:28 September 2026
launch_date = pd.Timestamp("2026-09-28 00:00:00")
since_launch = orders[orders["created_at"] >= launch_date].copy()

#Identify night orders(12 AM to before 4AM)
since_launch["hour"] = since_launch["created_at"].dt.hour
since_launch["is_night"] = (
    since_launch["hour"] < 4
)
print("\nSINCE LAUNCH")
print("Total rows:", len(since_launch))
print("Night rows:", since_launch["is_night"].sum())

#Prepare delivered orders since launch
delivered_launch = since_launch[since_launch["status"] == "DELIVERED"].copy()

#Question 2:Net GMV by City

print("\nQuestion 2: Net GMV by City")
city_gmv = (since_launch.groupby("city")["gmv"].sum().sort_values(ascending=False))
print(city_gmv)

#Question 3:Night order share

print("\nQuestion 3:Night Order share")
night_orders = delivered_launch["is_night"].sum()
total_orders = len(delivered_launch)
night_share = (night_orders / total_orders) * 100
print("Night delivered orders:", night_orders)
print("Total delivered orders:", total_orders)
print("Night order share:", round(night_share, 2), "%")

#Question 4: Night Vs Day AOV
print("\nQuestion 4:Average Order Value")
aov = delivered_launch.groupby("is_night")["gmv"].mean()
print("Day AOV:", round(aov.get(False, 0), 2))
print("Night AOV:", round(aov.get(True, 0), 2))

#Question 5: On-time delivery
print("\nQuestion 5: On-time delivery")
delivered_launch["on_time"] = (delivered_launch["delivered_minutes"] <= delivered_launch["promised_minutes"])
on_time = delivered_launch.groupby("is_night")["on_time"].mean() * 100
print("Day on-time:", round(on_time.get(False, 0), 2), "%")
print("Night on-time:", round(on_time.get(True, 0), 2), "%")

#Question 6: Inspect cost data

with open("cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)
rider_costs = pd.read_csv("cost_rider_by_hour.csv")
print("\nCOST SHEET")
print(cost_sheet)
print("\nRIDER COST DATA")
print(rider_costs.head(10))
print(rider_costs.columns.tolist())
print("\nNIGHT ENABLED STORES")
print(stores[stores["night_enabled"] == True])

#Question 6:contribution MArgin
cm_orders = delivered_launch.copy()

#Match rider cost using order hour
cm_orders["hour"] = cm_orders["created_at"].dt.hour
cm_orders = cm_orders.merge(
    rider_costs,
    on = "hour",
    how = "left"
)

#Calculate net revenue
gross_margin = cost_sheet["gross_margin_on_goods"]
packaging_cost = cost_sheet["packaging_cost_per_order"]
night_store_cost = cost_sheet["night_store_cost_per_store_per_night_inr"]
cm_orders["net_revenue"] = (gross_margin * (cm_orders["gmv"] - cm_orders["discount"]) + cm_orders["delivery_fee"])

#Calculate contribution before fixed store cost
cm_orders["contribution"] = (cm_orders["net_revenue"] - cm_orders["rider_cost_per_order"] - packaging_cost)

#Count all nights since launch, including nights with zero orders
number_of_nights = len(pd.date_range(
    start = launch_date,
    end = since_launch["created_at"].max().normalize(),
    freq = "D"
))

night_enabled_stores = stores[stores["night_enabled"] == True]
total_night_store_cost = (len(night_enabled_stores) * number_of_nights * night_store_cost)

#Day and night contribution margin per order
day_data = cm_orders[cm_orders["is_night"] == False]
night_data = cm_orders[cm_orders["is_night"] == True]
day_cm = (day_data["contribution"].sum() / len(day_data))
night_cm = (night_data["contribution"].sum() - total_night_store_cost) / len(night_data)
print("\nQuestion 6: Contribution Margin Order")
print("Number of nights:", number_of_nights)
print("Night-enabled stores:", len(night_enabled_stores))
print("Total night store cost:", total_night_store_cost)
print("Day contribution margin:", round(day_cm, 2))
print("Night contribution margin:", round(night_cm, 2))

#Question 7:City-wise Night contribution margin
city_night = (cm_orders[cm_orders["is_night"] == True].groupby("city")["contribution"].agg(["sum", "count"]))
stores["city"] = stores["city"].str.strip().str.lower()
stores["city"] = stores["city"].replace(city_names)
city_store_count = (stores[stores["night_enabled"] == True].groupby("city").size())
city_night["store_count"] = (city_store_count.reindex(city_night.index).fillna(0))
city_night["fixed_cost"] = (city_night["store_count"] * number_of_nights * night_store_cost)
city_night["cm_per_order"] = (city_night["sum"] - city_night["fixed_cost"]) / city_night["count"]
print("\nQuestion 7: City-wise Night Contribution Margin")
print(city_night[["count", "fixed_cost", "cm_per_order"]].sort_values("cm_per_order"))
print("Most negative city:", city_night["cm_per_order"].idxmin())

#Question 8: Night Repeat Rate
night_customer_orders = delivered_launch[delivered_launch["is_night"] == True]
customer_night_counts = (night_customer_orders.groupby("customer_id")["order_id"].nunique())
repeat_customers = (customer_night_counts >= 2).sum()
total_night_customers = len(customer_night_counts)
repeat_rate = (repeat_customers / total_night_customers) * 100
print("\nQuestion 8: Night Repeat Rate")
print("Night customers:", total_night_customers)
print("Repeat customers:", repeat_customers)
print("Night repeat rate:", round(repeat_rate, 2), "%")
print("\nQuestion 9: Refund Rate")

refund_data = since_launch[
    since_launch["status"] == "REFUNDED"
].copy()

# Remove -R suffix to identify original order
refund_data["original_order_id"] = (
    refund_data["order_id"].str.replace(r"-R$", "", regex=True)
)

original_orders = delivered_launch[
    ["order_id", "is_night"]
].copy()

refund_analysis = refund_data.merge(
    original_orders,
    left_on="original_order_id",
    right_on="order_id",
    how="inner",
    suffixes=("_refund", "_original")
)

for night_status, label in [(False, "Day"), (True, "Night")]:

    refund_gmv = abs(
        refund_analysis.loc[
            refund_analysis["is_night_original"] == night_status,
            "gmv"
        ].sum()
    )

    order_gmv = delivered_launch.loc[
        delivered_launch["is_night"] == night_status,
        "gmv"
    ].sum()

    refund_rate = (
        refund_gmv / order_gmv * 100
    ) if order_gmv else 0

    print(label, "refund GMV:", round(refund_gmv, 2))
    print(label, "delivered GMV:", round(order_gmv, 2))
    print(label, "refund rate:", round(refund_rate, 2), "%")

#Question 10 and 11:Data quality counts

print("\nQuestion 10: Duplicate rows removed")
print("Duplicate rows removed:", 3702)
print("\nQuestion 11: Raw UTC timestamp rows")
raw_orders = pd.read_csv("orders.csv")
raw_utc_count = (raw_orders["source_system"] == "legacy_pos").sum()
print("Raw UTC rows:", raw_utc_count)

#Question 12: Inspect experiment assignment

print("\nQuestion 12: Experiment data")
print("Columns:", experiment.columns.tolist())
print(experiment.head())

#Question 12:Experiment Analysis

night_orders = (delivered_launch[delivered_launch["is_night"] == True].groupby("customer_id")["order_id"].nunique().reset_index(name = "night_orders"))
experiment_results = experiment.merge(night_orders, on = "customer_id", how = "left")
experiment_results = (experiment_results.groupby("experiment_group")["night_orders"].mean())
# QUESTION 12: Experiment Analysis

night_orders = (
    delivered_launch[delivered_launch["is_night"] == True]
    .groupby("customer_id")["order_id"]
    .nunique()
    .reset_index(name="night_orders")
)

experiment_results = experiment.merge(
    night_orders,
    on="customer_id",
    how="left"
)

experiment_results["night_orders"] = (
    experiment_results["night_orders"].fillna(0)
)

group_results = (
    experiment_results.groupby("experiment_group")["night_orders"]
    .mean()
)

free_delivery_avg = group_results["free_delivery"]
control_avg = group_results["control"]

lift = (
    (free_delivery_avg - control_avg) / control_avg
) * 100

print("\nQUESTION 12: Experiment Results")
print(group_results)
print("Free delivery average:", round(free_delivery_avg, 4))
print("Control average:", round(control_avg, 4))
print("Percentage lift:", round(lift, 2), "%")


