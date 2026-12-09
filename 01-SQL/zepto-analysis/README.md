# Zepto Inventory Analysis

This project analyses a catalog snapshot using PostgreSQL. It checks stock flags, listed discounts, price per gram, inventory weight, and the value of available stock at listed selling prices.

![Zepto inventory inventory review comparing category stock values and stock-out rates](zepto-dashboard.png)

The cleaned snapshot has **3,731 priced SKU rows** across 14 categories, with **453 rows flagged out of stock**. Available stock is valued at **INR 2,243,081** at the listed sale prices, rounded to the nearest rupee. See [business insights](business-insights.md) and [query results](query-results.json).

## Run the SQL

Use Node.js and npm. The runner uses PostgreSQL via PGlite and loads the original CSV into an isolated in-memory database.

```sh
npm install
npm run analysis
```

The runner imports the raw data before the analysis statements run, executes all 18 statements, and exports the results as JSON. The SQL removes zero-MRP rows and converts paise to rupees. Multiple rows may carry the same product name. The Q3 alias `total_revenue` represents available quantity times selling price. Transaction data is required to calculate realized revenue.

From the repository root, run `python verify_portfolio_analytics.py` to reconcile the category totals against the CSV, then run `python render_analyst_previews.py` with pandas, NumPy and Matplotlib installed to rebuild the preview.
