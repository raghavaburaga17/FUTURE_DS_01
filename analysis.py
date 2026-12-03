"""Task 1 - Business Sales Performance Analytics (UCI Online Retail, UK gift e-commerce, Dec 2010 - Dec 2011)."""
import re, pandas as pd, numpy as np, matplotlib.pyplot as plt, seaborn as sns
from matplotlib.ticker import FuncFormatter
sns.set_theme(style="whitegrid"); OUT = "outputs/"
K = FuncFormatter(lambda v, _: f"£{v/1e3:,.0f}K")

# ------------------------------------------------------------------ 1. LOAD & CLEAN
raw = pd.read_csv("data/online_retail.csv.gz", encoding="latin-1", parse_dates=["InvoiceDate"])
log = [("Raw rows", len(raw))]
df = raw.drop_duplicates(); log.append(("After removing exact duplicate rows", len(df)))
df = df.assign(InvoiceNo=df.InvoiceNo.astype(str), StockCode=df.StockCode.astype(str).str.upper())
df["is_cancel"] = df.InvoiceNo.str.startswith("C")
df["is_product"] = df.StockCode.str.match(r"^\d{5}")          # drops POST, DOT, BANK CHARGES, AMAZONFEE, gift vouchers...
returns = df[df.is_cancel & df.is_product & (df.Quantity < 0)].copy()
df = df[~df.is_cancel & df.is_product & (df.Quantity > 0) & (df.UnitPrice > 0)]
log.append(("After removing cancellations, non-product codes, zero/negative qty or price", len(df)))
big = df.Quantity > 10000                                       # two one-off bulk lines (later cancelled) distort rankings
log.append((f"Outlier lines removed (qty > 10,000): {int(big.sum())}", len(df) - int(big.sum()))); df = df[~big].copy()
df["Revenue"] = df.Quantity * df.UnitPrice; returns["Revenue"] = returns.Quantity * returns.UnitPrice
# canonical product name = most frequent description per stock code
names = df.dropna(subset=["Description"]).groupby("StockCode").Description.agg(lambda s: s.str.strip().mode().iat[0])
df["Product"] = df.StockCode.map(names).fillna("UNKNOWN")
df["Month"] = df.InvoiceDate.dt.to_period("M"); df["Hour"] = df.InvoiceDate.dt.hour; df["Weekday"] = df.InvoiceDate.dt.day_name()
last_month = df.Month.max()                                     # data stops 9 Dec 2011 -> partial month
partial_note = f"{last_month} is a partial month (data ends {raw.InvoiceDate.max():%d %b %Y}) and is excluded from peak/growth statements."

# keyword-based category (the dataset has no category column - approximate, documented)
RULES = [("Seasonal & Gifting", r"CHRISTMAS|XMAS|SANTA|EASTER|ADVENT|SNOWFLAKE|REINDEER|GIFT"),
         ("Lighting & Candles", r"LIGHT|LANTERN|CANDLE|LAMP"),
         ("Kitchen & Dining", r"MUG|CUP|TEA|PLATE|BOWL|CAKE|SPOON|KITCHEN|JUG|COASTER|GLASS|CUTLERY|BAKING|APRON|LUNCH|DISH|BOTTLE|NAPKIN|PANTRY|JAM"),
         ("Bags & Storage", r"BAG|BOX|TIN|JAR|BASKET|STORAGE|CASE|TRUNK|CRATE|HOLDER|ORGANISER|DRAWER"),
         ("Stationery & Crafts", r"CARD|PAPER|NOTEBOOK|PENCIL|PEN |STICKER|WRAP|RIBBON|TAPE|CRAFT|BOOK|ENVELOPE|STAMP|BUNTING"),
         ("Toys & Games", r"TOY|GAME|DOLL|PUZZLE|SKITTLES|PLAYING|SPACEBOY|DOLLY|CHILDREN|KIDS|ROBOT"),
         ("Home Decor", r"FRAME|CLOCK|SIGN|CUSHION|MIRROR|DOORMAT|HEART|HANGING|DECORATION|WREATH|VASE|WALL|HOOK|GARLAND|ORNAMENT|CURTAIN|DOOR|FLOWER|BIRD|BUTTERFLY")]
def cat(name):
    for c, pat in RULES:
        if re.search(pat, name): return c
    return "Other"
df["Category"] = df.Product.map({p: cat(p) for p in df.Product.unique()})

# ------------------------------------------------------------------ 2. KPIs
rev = df.Revenue.sum(); orders = df.InvoiceNo.nunique(); cust = df.CustomerID.nunique(); aov = rev / orders
ret_rate = -returns.Revenue.sum() / rev
monthly = df.groupby("Month").Revenue.sum(); complete = monthly.drop(last_month)
peak = complete.idxmax(); trough = complete.idxmin()
q4 = complete[complete.index.month.isin([9, 10, 11])].sum() / complete.sum()
prod = df.groupby(["StockCode", "Product"]).agg(Revenue=("Revenue", "sum"), Units=("Quantity", "sum")).reset_index()
top_rev = prod.nlargest(10, "Revenue"); top_units = prod.nlargest(10, "Units")
cats = df.groupby("Category").agg(Revenue=("Revenue", "sum"), Units=("Quantity", "sum"), Orders=("InvoiceNo", "nunique"))
cats["Share"] = cats.Revenue / rev; cats["Rev_per_unit"] = cats.Revenue / cats.Units; cats = cats.sort_values("Revenue", ascending=False)
ctry = df.groupby("Country").agg(Revenue=("Revenue", "sum"), Orders=("InvoiceNo", "nunique"), Customers=("CustomerID", "nunique")).sort_values("Revenue", ascending=False)
ctry["AOV"] = ctry.Revenue / ctry.Orders; uk_share = ctry.loc["United Kingdom", "Revenue"] / rev
intl = ctry.drop("United Kingdom"); intl_big = intl[intl.Orders >= 20]
known = df.dropna(subset=["CustomerID"]); cr = known.groupby("CustomerID").Revenue.sum().sort_values(ascending=False)
top10_share = cr.head(int(len(cr) * .10)).sum() / cr.sum(); repeat = (known.groupby("CustomerID").InvoiceNo.nunique() > 1).mean()
hour = df.groupby("Hour").Revenue.sum(); wd = df.groupby("Weekday").Revenue.sum().reindex(["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
unk_share = df.CustomerID.isna().mul(df.Revenue).sum() / rev

# ------------------------------------------------------------------ 3. CHARTS
fig, ax = plt.subplots(figsize=(11, 4.5)); lab = monthly.index.astype(str)
ax.plot(lab[:-1], monthly.values[:-1], marker="o", color="#4f6bed"); ax.scatter(lab[-1:], monthly.values[-1:], color="#e4572e", zorder=3)
ax.annotate("partial month\n(data ends 9 Dec)", (lab[-1], monthly.values[-1]), textcoords="offset points", xytext=(-10, 18), ha="center", color="#e4572e", fontsize=9)
ax.set_ylim(0, None); ax.yaxis.set_major_formatter(K); ax.set_title("Monthly Revenue (GBP)"); plt.xticks(rotation=45); plt.tight_layout(); plt.savefig(OUT + "revenue_trend.png", dpi=150); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(15, 5))
top_rev.iloc[::-1].plot.barh(x="Product", y="Revenue", legend=False, ax=ax[0], color="#4f6bed", title="Top 10 Products by Revenue"); ax[0].xaxis.set_major_formatter(K); ax[0].set_ylabel("")
top_units.iloc[::-1].plot.barh(x="Product", y="Units", legend=False, ax=ax[1], color="#2a9d8f", title="Top 10 Products by Units Sold"); ax[1].set_ylabel("")
plt.tight_layout(); plt.savefig(OUT + "top_products.png", dpi=150); plt.close()
fig, ax = plt.subplots(figsize=(8, 4.5)); cats.Revenue.sort_values().plot.barh(ax=ax, color="#4f6bed"); ax.xaxis.set_major_formatter(K)
ax.set_title("Revenue by Product Category (keyword-based)"); ax.set_ylabel(""); plt.tight_layout(); plt.savefig(OUT + "category_revenue.png", dpi=150); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(15, 5)); ctry.head(10).Revenue.iloc[::-1].plot.barh(ax=ax[0], color="#4f6bed", title="Top 10 Countries by Revenue"); ax[0].xaxis.set_major_formatter(K)
intl.head(10).Revenue.iloc[::-1].plot.barh(ax=ax[1], color="#2a9d8f", title="Top 10 International Markets (excl. UK)"); ax[1].xaxis.set_major_formatter(K)
for a in ax: a.set_ylabel("")
plt.tight_layout(); plt.savefig(OUT + "country_performance.png", dpi=150); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(14, 4)); hour.plot.bar(ax=ax[0], color="#4f6bed", title="Revenue by Hour of Day"); ax[0].yaxis.set_major_formatter(K)
wd.plot.bar(ax=ax[1], color="#2a9d8f", title="Revenue by Weekday", rot=30); ax[1].yaxis.set_major_formatter(K); plt.tight_layout(); plt.savefig(OUT + "time_patterns.png", dpi=150); plt.close()
x = np.arange(1, len(cr) + 1) / len(cr); y = cr.cumsum() / cr.sum()
fig, ax = plt.subplots(figsize=(6, 4.5)); ax.plot(x, y.values, color="#4f6bed"); ax.plot([0, 1], [0, 1], "--", color="grey")
ax.set_xlabel("Share of customers (ranked by spend)"); ax.set_ylabel("Share of revenue"); ax.set_title("Customer Revenue Concentration"); plt.tight_layout(); plt.savefig(OUT + "customer_concentration.png", dpi=150); plt.close()

# tables for Power BI / Tableau
monthly.rename("Revenue").to_csv(OUT + "tables/monthly_revenue.csv"); prod.sort_values("Revenue", ascending=False).to_csv(OUT + "tables/product_performance.csv", index=False)
cats.to_csv(OUT + "tables/category_performance.csv"); ctry.to_csv(OUT + "tables/country_performance.csv"); cr.rename("Revenue").to_csv(OUT + "tables/customer_revenue.csv")

# ------------------------------------------------------------------ 4. REPORT
L = "\n".join(f"| {a} | {b:,} |" for a, b in log)
md = f"""# Business Sales Performance - Insights (Online Retail, UK gift wholesaler/e-commerce)

**Data:** {raw.InvoiceDate.min():%d %b %Y} - {raw.InvoiceDate.max():%d %b %Y}. All amounts in GBP. {partial_note}

## Data cleaning log
| Step | Rows |
|---|---|
{L}

Also: {unk_share:.0%} of revenue has no CustomerID (kept for product/country/time analysis, excluded from customer analysis); cancellations (invoices starting with "C") are analysed separately as returns.

## KPIs
| Metric | Value |
|---|---|
| Sales revenue (before returns) | £{rev:,.0f} |
| Invoices (orders) | {orders:,} |
| Identified customers | {cust:,} |
| Average order value | £{aov:,.2f} |
| Value of returned goods (as % of sales) | {ret_rate:.1%} |
| UK share of revenue | {uk_share:.1%} |

## Findings
- **Revenue trend:** strong seasonality. Best complete month is **{peak}** (£{complete.max():,.0f}) and weakest is **{trough}** (£{complete.min():,.0f}); Sep-Nov alone delivers **{q4:.0%}** of revenue in the 12 complete months, consistent with wholesale buyers stocking up for Christmas.
- **Top products:** **{top_rev.Product.iloc[0].title()}** leads on revenue (£{top_rev.Revenue.iloc[0]:,.0f}); **{top_units.Product.iloc[0].title()}** leads on units ({top_units.Units.iloc[0]:,}). Only {len(set(top_rev.StockCode) & set(top_units.StockCode))} of the top-10 lists overlap, so high-volume items are not the same as high-revenue items.
- **Categories (keyword-based):** **{cats.index[0]}** is the largest group ({cats.Share.iloc[0]:.0%} of revenue); the highest revenue per unit among the main groups is **{cats[cats.Share > .05].Rev_per_unit.idxmax()}** (£{cats[cats.Share > .05].Rev_per_unit.max():.2f}/unit). "Other" holds {cats.Share.get('Other', 0):.0%} of revenue.
- **Regions:** the **United Kingdom** produces {uk_share:.0%} of revenue. Among international markets the top three are {', '.join(intl.index[:3])}. Highest AOV among markets with 20+ orders: **{intl_big.AOV.idxmax()}** (£{intl_big.AOV.max():,.0f}) vs UK £{ctry.loc['United Kingdom','AOV']:,.0f}.
- **Customers:** the top 10% of identified customers generate **{top10_share:.0%}** of identified revenue; {repeat:.0%} of customers ordered more than once.
- **Timing:** trading peaks around **{hour.idxmax()}:00**; there are no Saturday transactions in the data; best weekday is **{wd.idxmax()}**.

## Recommendations
1. **Plan inventory and cash around Sep-Nov.** Pre-buy best sellers by August and schedule marketing from September; use Jan-Feb for clearance and trade promotions.
2. **Protect the top 10% of customers** with account management, volume rebates and early access to new lines, since the business depends on a small group of wholesale buyers.
3. **Grow international revenue selectively.** Most international markets are small; target the highest-AOV markets with minimum-order and shipping offers rather than broad expansion.
4. **Lift repeat purchase:** {1-repeat:.0%} of identified customers ordered only once. Trigger follow-up offers and replenishment reminders after the first order to convert them into repeat buyers.
5. **Manage the range:** review slow movers outside the top revenue and unit lists, and bundle high-volume low-price items with high-revenue products to lift AOV.
6. **Fix data capture:** {unk_share:.0%} of revenue has no CustomerID, which limits retention and lifetime-value analysis.
"""
open(OUT + "insights.md", "w").write(md); print(md)
