# Excel KPI & PivotTable Guide

1. Open `data/processed/blinkit_cleaned.csv` in Excel.
2. Select the data and press **Ctrl + T** to create a Table. Name it `BlinkitData`.
3. Add KPI formulas in a separate Summary sheet:

| KPI | Excel formula |
|---|---|
| Total Sales | `=SUM(BlinkitData[Sales])` |
| Average Sales | `=AVERAGE(BlinkitData[Sales])` |
| Item Records | `=ROWS(BlinkitData[Sales])` |
| Unique Products (Excel 365) | `=COUNTA(UNIQUE(BlinkitData[Item_Identifier]))` |
| Unique Outlets (Excel 365) | `=COUNTA(UNIQUE(BlinkitData[Outlet_Identifier]))` |
| Average Rating | `=AVERAGE(BlinkitData[Rating])` |

## Suggested PivotTables
- Rows: `Item_Type`; Values: Sum of `Sales`, Average of `Rating`
- Rows: `Outlet_Type`; Values: Sum of `Sales`, Count of `Item_Identifier`
- Rows: `Outlet_Location_Type`; Values: Sum of `Sales`
- Rows: `Item_Fat_Content`; Values: Sum of `Sales`
- Rows: `Outlet_Size`; Values: Sum of `Sales`

Add slicers for Outlet Type, Outlet Size, Outlet Location Type and Item Type. Format sales consistently using source units; do not assume INR.
