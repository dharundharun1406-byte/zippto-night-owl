# ZIPTTO NIGHT OWL – Final Analysis Report

## Project Overview
ZIPTTO Night Owl is a data analytics project that evaluates night delivery performance, customer behaviour, refunds, operational costs, and business profitability.

**Analysis period:** 16 weeks  
**Night definition:** 00:00–04:00 IST  
**Launch date:** 28 September 2026  
**Tools:** Python, Pandas, NumPy

## Data Cleaning
- Removed duplicate order records using `order_id` and `status`.
- Standardized city names.
- Converted legacy POS UTC timestamps to IST.
- Removed test orders.
- Retained delivered and refunded records for financial analysis.
- Matched refund records to their original orders using the `-R` suffix.

## 12 Business Questions – Answers and Queries

### Q1. How many delivered orders were recorded across all 16 weeks?
**Answer:** 316,981 delivered orders.

**Query:**
```python
delivered = orders[orders["status"] == "DELIVERED"]
delivered_count = len(delivered)
```

### Q2. What is the net GMV by city since launch?
**Answer:**
1. Bengaluru – ₹32,119,888.75
2. Mumbai – ₹29,161,024.59
3. Gurugram – ₹17,013,914.02
4. Hyderabad – ₹16,812,980.89

**Query:**
```python
city_gmv = since_launch.groupby("city")["gmv"].sum().sort_values(ascending=False)
```
Refund rows carry negative GMV and are included in the net GMV calculation.

### Q3. What percentage of orders since launch were night orders?
**Answer:** 16.89%.

**Query:**
```python
night_share = (
    delivered_launch["is_night"].sum()
    / len(delivered_launch) * 100
)
```

### Q4. What is the average order value for night and day orders?
**Answer:**
- Day: ₹575.30
- Night: ₹475.08

**Query:**
```python
aov = delivered_launch.groupby("is_night")["gmv"].mean()
```

### Q5. What is the on-time delivery percentage for night and day?
**Answer:**
- Day: 66.58%
- Night: 80.31%

**Query:**
```python
delivered_launch["on_time"] = (
    delivered_launch["delivered_minutes"]
    <= delivered_launch["promised_minutes"]
)
on_time = delivered_launch.groupby("is_night")["on_time"].mean() * 100
```

### Q6. What is the contribution margin per order for night and day?
**Answer:**
- Day: ₹97.17
- Night: -₹22.78

**Calculation query:**
```python
net_revenue = 0.22 * (gmv - discount) + delivery_fee
contribution = net_revenue - rider_cost - packaging_cost
```
Night contribution additionally includes the total night store operating cost of ₹2,097,600, allocated across night delivered orders. Store-nights with zero orders are included.

### Q7. Which city has the most negative contribution margin per night order?
**Answer:** Hyderabad, approximately -₹53.96 per night order.

**Query:**
```python
city_night_cm = night_orders.groupby("city")["contribution"].sum()
city_cm_per_order = city_night_cm / night_orders.groupby("city")["order_id"].nunique()
```
The city calculation includes its allocated night store operating cost.

### Q8. What is the night repeat customer rate?
**Answer:** 85.72%.

- Customers with at least one night order: 8,968
- Customers with at least two night orders: 7,687

**Query:**
```python
customer_night_orders = night_orders.groupby("customer_id")["order_id"].nunique()
repeat_rate = (customer_night_orders >= 2).sum() / (customer_night_orders >= 1).sum() * 100
```

### Q9. What is the refund rate for night and day orders?
**Answer:**
- Day: 1.81%
- Night: 2.72%

**Calculation query:**
```python
refund_rate = abs(refund_gmv) / delivered_gmv * 100
```
Refund rows are matched to their original delivered orders using the original order ID, so the refund is assigned to the correct day/night category.

### Q10. How many duplicate order rows were removed?
**Answer:** 3,702 duplicate rows.

**Query:**
```python
before = len(orders)
orders = orders.drop_duplicates(
    subset=["order_id", "status"],
    keep="first"
)
duplicates_removed = before - len(orders)
```

### Q11. How many raw rows had timestamps stamped in UTC?
**Answer:** 102,224 rows.

**Query:**
```python
raw_orders = pd.read_csv("orders.csv")
utc_count = (raw_orders["source_system"] == "legacy_pos").sum()
```

### Q12. What was the impact of the free-delivery experiment?
**Answer:**
- Control: 0.6501 night orders per assigned user
- Free delivery: 0.7467 night orders per assigned user
- Lift: +14.85%

**Query:**
```python
group_results = experiment_results.groupby(
    "experiment_group"
)["night_orders"].mean()

lift = (
    (group_results["free_delivery"] - group_results["control"])
    / group_results["control"]
) * 100
```

## Key Business Insights

1. Night delivery has a negative contribution margin of ₹22.78 per order.
2. Hyderabad has the most negative night contribution margin.
3. Night customers show a strong repeat rate of 85.72%.
4. Night refund rate (2.72%) is higher than day refund rate (1.81%).
5. Free delivery is associated with a 14.85% lift in night orders per assigned user.

## Conclusion
ZIPTTO Night Owl analysis highlights strong customer repeat behaviour and better night on-time performance, but night operations currently face profitability and refund challenges. City-level cost optimization and targeted operational improvements can help improve night delivery sustainability.

**Repository:** https://github.com/dharundharun1406-byte/zippto-night-owl