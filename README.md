# E-commerce Sales Analysis with Python & SQL

An end-to-end analysis of **~100,000 real orders** from Olist, a Brazilian e-commerce marketplace (2016–2018).
Raw CSV files are cleaned with **pandas**, loaded into a **SQLite** database, analysed with **SQL**, and visualised with **matplotlib**.

**Main business question:** What drives revenue and customer satisfaction, and where should the company focus to improve?

---

## Key findings

| # | Finding |
|---|---------|
| 1 | Monthly revenue grew from ~112K BRL (Jan 2017) to ~900K BRL per month in 2018. **Black Friday (Nov 2017)** was the single best month: +52% vs October. |
| 2 | **Delivery time is the strongest driver of bad reviews.** Orders delivered in 0–7 days average **4.42 / 5**; orders that take 30+ days average **2.25 / 5**, and 63% of them get a 1–2 star review. |
| 3 | Only 6.7% of orders arrive later than the promised date, but **62% of those late orders receive a 1–2 star review** (vs 9% for on-time orders). |
| 4 | São Paulo (SP) accounts for **42% of all orders** and gets the fastest deliveries (8.8 days on average). Northern states such as AM, AL and PA wait **24–26 days**. |
| 5 | **97% of customers ordered only once.** Repeat purchases are almost non-existent, which is a large retention opportunity. |
| 6 | Credit card is used for 74% of payments, with 3.5 installments on average. |

### Recommendations
- **Logistics first:** improving delivery speed to the North/Northeast and setting more realistic delivery estimates would likely protect review scores more than any other single action.
- **Retention:** with 97% one-time buyers, even a small repeat-purchase programme (follow-up emails, discounts on a second order) has large upside.
- **Seasonality:** plan stock and logistics capacity ahead of Black Friday.

> Note: the delivery–review relationship is a correlation found in historical data, not a proven causal effect.

---

## Charts

![Monthly revenue](outputs/charts/01_monthly_revenue.png)
![Delivery time vs review score](outputs/charts/04_delivery_vs_review.png)
![Late delivery impact](outputs/charts/05_late_delivery.png)
![Orders and delivery time by state](outputs/charts/03_states.png)
![Top categories](outputs/charts/02_top_categories.png)

---

## Project structure

```
olist-ecommerce-analysis/
├── src/
│   ├── download_data.py      # 1. downloads the raw CSV files
│   ├── build_database.py     # 2. cleans data with pandas, loads it into SQLite
│   └── run_analysis.py       # 3. runs the SQL queries, saves tables and charts
├── sql/                      # one file per business question
│   ├── 01_monthly_sales.sql
│   ├── 02_top_categories.sql
│   ├── 03_sales_by_state.sql
│   ├── 04_delivery_time_vs_review.sql
│   ├── 05_late_delivery_impact.sql
│   ├── 06_payment_methods.sql
│   └── 07_repeat_customers.sql
├── outputs/
│   ├── charts/               # PNG charts
│   └── tables/               # query results as CSV
├── data/                     # raw CSVs and olist.db (not committed, created by the scripts)
└── requirements.txt
```

## Database schema

Seven tables, linked by `order_id`, `customer_id` and `product_id`:

```
customers ──< orders ──< order_items >── products
                 │  └──< payments
                 └──< reviews
```

## SQL techniques used
- Multi-table `JOIN` and `LEFT JOIN`
- Aggregation with `GROUP BY` / `HAVING`
- Common table expressions (`WITH ...`)
- Window functions: `LAG()` for month-over-month growth, `SUM() OVER ()` for percentage of total
- `CASE WHEN` for bucketing and conditional aggregation
- Date arithmetic with `julianday()` and `strftime()`

## How to run

```bash
python -m pip install -r requirements.txt
python src/download_data.py
python src/build_database.py
python src/run_analysis.py
```

Requires Python 3.10+.

## Data source
[Brazilian E-Commerce Public Dataset by Olist](https://github.com/olist/work-at-olist-data) (also available on Kaggle).
Revenue in this project means the sum of item prices (shipping excluded) for delivered orders, in Brazilian reais (BRL).
