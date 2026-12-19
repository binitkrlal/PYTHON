# Retail returns and discount analysis

**Binit Kumar Lal · Final-year CSE portfolio · Python, Pandas, SQLite and Power BI**

Which promotions leave enough money to cover product costs and shipping? I studied 12,000 synthetic orders from a fictional Indian store in 2025. Each order contains one item. All values are in INR.

![Dashboard showing the return rate and average contribution at each discount](results/dashboard.svg)

## Findings

- Audio generated the highest contribution (₹507,587). At 30% off, all 302 audio orders lost money, averaging a loss of ₹90.11 each. Even a kept item sold for ₹1,120 against ₹1,130 product cost before freight.
- Footwear had the highest return rate (611 of 3,032 orders, 20.15%). Collect reason codes and size information before deciding why customers returned items.
- All four categories averaged a loss at 30% off. Test a lower discount against a control and track contribution per visitor, including people who never buy. This dataset contains orders only, so it cannot estimate conversion or the sales impact of changing prices.

## Reproduce

Use Python 3.11 or 3.12. From the data-project directory run:

```sh
python -m pip install -r requirements.txt
python generate.py
python run.py
python preview.py
python build_report.py
```

The generator recreates data/raw.csv using seed 27 and overwrites that sample. Create the data directory first if absent. To analyse your own compatible file, skip generation. The sample uses whole-rupee prices after discount. Run without Python's -O flag to keep checks active.

1. Pandas removes 60 exact duplicates and rejects conflicting order IDs. It normalises city names and keeps 25 missing cities as Unknown.
2. SQLite builds four views in memory. The economics view applies the return rules. Pandas independently recalculates and checks paid amount, revenue and contribution for every ID before exporting data/orders.csv.
3. Inspect [category totals](results/category_summary.csv), [discount rankings](results/promo_review.csv) and [monthly changes](results/monthly.csv). DENSE_RANK compares mean contribution within each category. LAG subtracts the previous observed month's amount. January has no prior value.
4. The preview is a static Matplotlib chart. The Power BI builder embeds the clean CSV in Power Query. Rebuild after changing data.

## Power BI walkthrough

Open powerbi/Retail.pbip in Power BI Desktop on Windows and refresh. Keep both sibling directories together. The project source was generated programmatically and has not been tested in Desktop. If import fails, import data/orders.csv as Orders, create the six measures individually from powerbi/measures.dax and format Return Rate and Contribution Margin as percentages.

Use cards for Order Count, Net Sales, Total Contribution and Return Rate. Add category bars for Total Contribution and Return Rate, a column chart of Per Order by Discount and slicers for City and Category. Discount stores percentage points, so 30 means 30% off. Check the unfiltered totals against 12,000 orders, ₹9,920,745 sales, ₹1,539,593 contribution and 14.45% returns. Select Audio and inspect the 30 discount column for −₹90.11.

## Data definitions and limitations

OrderID is unique after cleaning. Date is the order day. City and Category describe destination and product group. Price is list price, Cost is merchandise cost, Freight is one-way shipping and Returned is 1 for a full return or 0 for kept. Paid is the initial discounted price. Revenue excludes refunds. Contribution deducts merchandise and shipping costs, excluding fixed overhead, taxes and marketing. Margin divides total contribution by total revenue.

Returned goods are assumed fully resalable, with equal outbound and return shipping. The generator fixes category prices and costs and increases return probability with discounts. Observed patterns reflect those assumptions. No real merchant results or causal effects are claimed.
