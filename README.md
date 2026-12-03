# FUTURE_DS_01 - Business Sales Performance Analytics

Future Interns - Data Science & Analytics Track, Task 1.

## Objective
Analyse sales data to identify revenue trends, top-selling products, high-value categories and regional performance, with actionable recommendations.

## Dataset
UCI Online Retail dataset (UK-based online gift retailer, 541,909 transaction lines, 1 Dec 2010 - 9 Dec 2011). Source: Chen, Sain & Guo (2012), UCI Machine Learning Repository. Stored compressed as `data/online_retail.csv.gz`.

## Approach
1. **Clean & validate** the raw data (every step is logged in the report below).
2. **Compute KPIs** and segment the data.
3. **Visualise** the findings (charts in `outputs/`; summary tables in `outputs/tables/` are ready to load into Power BI or Tableau).
4. **Turn findings into recommendations.**

## Repository structure
```
FUTURE_DS_01/
├── data/            # raw dataset (unmodified)
├── src/analysis.py  # full pipeline: cleaning -> KPIs -> charts -> insights.md
├── push_all.sh      # publishes this folder as a public GitHub repo
├── outputs/         # charts, insights.md, tables/*.csv
└── requirements.txt
```

## How to run
```bash
pip install -r requirements.txt
python src/analysis.py
```
Running it regenerates every chart, table and `outputs/insights.md`.

## Results
**Data:** 01 Dec 2010 - 09 Dec 2011. All amounts in GBP. 2011-12 is a partial month (data ends 09 Dec 2011) and is excluded from peak/growth statements.

### Data cleaning log
| Step | Rows |
|---|---|
| Raw rows | 541,909 |
| After removing exact duplicate rows | 536,641 |
| After removing cancellations, non-product codes, zero/negative qty or price | 522,504 |
| Outlier lines removed (qty > 10,000): 2 | 522,502 |

Also: 15% of revenue has no CustomerID (kept for product/country/time analysis, excluded from customer analysis); cancellations (invoices starting with "C") are analysed separately as returns.

### KPIs
| Metric | Value |
|---|---|
| Sales revenue (before returns) | £10,001,168 |
| Invoices (orders) | 19,771 |
| Identified customers | 4,333 |
| Average order value | £505.85 |
| Value of returned goods (as % of sales) | 4.8% |
| UK share of revenue | 84.8% |

### Findings
- **Revenue trend:** strong seasonality. Best complete month is **2011-11** (£1,452,113) and weakest is **2011-02** (£507,783); Sep-Nov alone delivers **38%** of revenue in the 12 complete months, consistent with wholesale buyers stocking up for Christmas.
- **Top products:** **Regency Cakestand 3 Tier** leads on revenue (£174,157); **Popcorn Holder** leads on units (56,898). Only 5 of the top-10 lists overlap, so high-volume items are not the same as high-revenue items.
- **Categories (keyword-based):** **Kitchen & Dining** is the largest group (25% of revenue); the highest revenue per unit among the main groups is **Kitchen & Dining** (£2.17/unit). "Other" holds 13% of revenue.
- **Regions:** the **United Kingdom** produces 85% of revenue. Among international markets the top three are Netherlands, EIRE, Germany. Highest AOV among markets with 20+ orders: **Netherlands** (£3,053) vs UK £474.
- **Customers:** the top 10% of identified customers generate **60%** of identified revenue; 65% of customers ordered more than once.
- **Timing:** trading peaks around **12:00**; there are no Saturday transactions in the data; best weekday is **Thursday**.

### Recommendations
1. **Plan inventory and cash around Sep-Nov.** Pre-buy best sellers by August and schedule marketing from September; use Jan-Feb for clearance and trade promotions.
2. **Protect the top 10% of customers** with account management, volume rebates and early access to new lines, since the business depends on a small group of wholesale buyers.
3. **Grow international revenue selectively.** Most international markets are small; target the highest-AOV markets with minimum-order and shipping offers rather than broad expansion.
4. **Lift repeat purchase:** 35% of identified customers ordered only once. Trigger follow-up offers and replenishment reminders after the first order to convert them into repeat buyers.
5. **Manage the range:** review slow movers outside the top revenue and unit lists, and bundle high-volume low-price items with high-revenue products to lift AOV.
6. **Fix data capture:** 15% of revenue has no CustomerID, which limits retention and lifetime-value analysis.

## Charts
**Monthly revenue**

![Monthly revenue](outputs/revenue_trend.png)

**Top products**

![Top products](outputs/top_products.png)

**Category revenue**

![Category revenue](outputs/category_revenue.png)

**Country performance**

![Country performance](outputs/country_performance.png)

**Hour / weekday patterns**

![Hour / weekday patterns](outputs/time_patterns.png)

**Customer concentration**

![Customer concentration](outputs/customer_concentration.png)

## Tools
Python 3 - pandas, NumPy, Matplotlib, Seaborn.
