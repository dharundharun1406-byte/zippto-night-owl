# zippto-night-owl
ZIPTTO Night Owl – Data Analytics and Business Insights
# ZIPTTO NIGHT OWL
### Data Analytics | Business Intelligence | Night Delivery Performance

**Project:** ZIPTTO Night Owl – Intelligent Business Performance Analysis  
**Repository:** `zippto-night-owl`

## 1. Project Overview

ZIPTTO Night Owl is a data analytics project that evaluates the performance, profitability, customer behaviour, and operational efficiency of a late-night food delivery service.

The analysis focuses on night orders placed between **12:00 AM and 4:00 AM IST**, comparing them with daytime orders.

The objective is to provide data-driven business recommendations to improve profitability and operational performance.

## 2. Tools & Technologies

- Python
- Pandas
- NumPy
- Data Cleaning
- Exploratory Data Analysis (EDA)
- Business Analytics
- GitHub

## 3. Dataset Files

The repository includes:

- `analysis.py` – Python analysis script
- `customers.csv` – Customer information
- `stores.csv` – Store information
- `riders.csv` – Rider information
- `experiment_assignment.csv` – Experiment assignment data
- `cost_sheet.json` – Business cost assumptions
- `cost_rider_by_hour.csv` – Hourly rider costs
- `questions.md` – Business questions and requirements

**Note:** The original `orders.csv` dataset is not included in this repository because it exceeds GitHub's 25 MB browser-upload limit. It is required to execute the complete analysis.

## 4. Data Cleaning Methodology

The following cleaning steps were performed:

1. Removed duplicate order records.
2. Standardized city names.
3. Converted UTC timestamps into IST.
4. Removed test orders.
5. Retained delivered and refunded records for relevant calculations.
6. Separated night and day orders.
7. Identified the launch date as 28 September 2026.

**Night definition:** 00:00–04:00 IST.

**Launch period:** 28 September 2026 onwards.

## 5. Key Business Questions & Results

| No. | Business Question | Result |
|---|---|---:|
| 1 | Total delivered orders across 16 weeks | 316,981 |
| 2 | Highest net GMV city since launch | Bengaluru – ₹3.21 Cr |
| 3 | Night order share since launch | 16.89% |
| 4 | Day vs Night Average Order Value | ₹575.30 vs ₹475.08 |
| 5 | Day vs Night On-time Delivery | 66.58% vs 80.31% |
| 6 | Day vs Night Contribution Margin per Order | ₹97.17 vs -₹22.78 |
| 7 | Most negative night contribution margin city | Hyderabad |
| 8 | Night customer repeat rate | 85.72% |
| 9 | Day vs Night Refund Rate | 1.81% vs 2.72% |
| 10 | Duplicate rows removed | 3,702 |
| 11 | Raw UTC timestamp rows | 102,224 |
| 12 | Free delivery experiment lift | +14.85% |

## 6. Business Insights

### Night Delivery Profitability
Night delivery currently has a negative contribution margin of ₹22.78 per order, compared with a positive ₹97.17 for day orders.

### City-Level Performance
Hyderabad has the most negative night contribution margin per order.

### Customer Retention
Night customers show an 85.72% repeat rate, indicating strong repeat-order
