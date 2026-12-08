# Excel Inventory Analysis

## Project overview

This project explores a sample inventory dataset using Microsoft Excel. It uses a structured Excel Table, calculated columns, a PivotTable, and a dashboard chart to summarize stock value and replenishment needs.

## Dataset

The workbook contains 120 product records across four categories: Electronics, Kitchen, Personal Care, and Stationery. The data includes product names and IDs, current stock, units sold in the last 30 days, reorder levels, suppliers, unit costs, inventory values, and reorder status.

## Key findings

- **Total inventory value:** $218,921.88
- **Products analysed:** 120
- **Products flagged for reorder:** 33 (27.5%)
- **Units sold in the last 30 days:** 9,283
- **Highest-value category:** Electronics, with $117,904.14 (53.9% of total inventory value)
- **Top-selling products by units sold:** Mug Premium and Marker Set Plus, with 189 units each

### Inventory value by category

| Category | Inventory value | Share |
|---|---:|---:|
| Electronics | $117,904.14 | 53.9% |
| Kitchen | $48,718.04 | 22.3% |
| Personal Care | $37,005.39 | 16.9% |
| Stationery | $15,294.31 | 7.0% |

### Reorder flags by category

| Category | Products flagged for reorder |
|---|---:|
| Electronics | 7 |
| Kitchen | 12 |
| Personal Care | 6 |
| Stationery | 8 |

## Methodology

1. Reviewed the source table and its 120 product records.
2. Used the Excel Table structure to organize the inventory data.
3. Calculated **Inventory Value** as Current Stock multiplied by Unit Cost.
4. Calculated **Reorder Status** by checking whether Current Stock is less than or equal to Reorder Level.
5. Summarized inventory value by category with a PivotTable.
6. Built a bar chart to compare total inventory value across categories.
7. Reviewed reorder flags and recent unit sales to identify inventory items that may need attention.

## Recommendations

- Prioritize a review of the 33 products flagged for reorder.
- Review Kitchen first for replenishment planning because it has the largest number of reorder flags (12).
- Monitor Electronics inventory value concentration, as it represents 53.9% of total inventory value.
- Compare recent sales with stock levels when setting future reorder priorities.

## Tools

- Microsoft Excel
- Excel Tables and formulas
- PivotTables
- Bar chart / dashboard

## Files

- `Inventory Practice Data.xlsx` — original Excel workbook containing the source data and dashboard.

## Notes

The workbook displays monetary values with a dollar sign, but the source does not specify the currency. Findings above use the workbook's displayed formatting. This is a practice analysis and should not be treated as live inventory or financial reporting.

## Author

Shifa Al Nakhli

## Excel dashboard

![Screenshot of the Excel dashboard showing four KPIs, category PivotTable and chart](inventory-dashboard.png)

This capture is from Microsoft Excel. Excel recalculated all 240 inventory formulas, refreshed the category PivotTable, and confirmed the four published totals.
