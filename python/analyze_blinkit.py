from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "blinkit_data.csv"
PROCESSED = ROOT / "data" / "processed"
OUT = ROOT / "outputs"
PROCESSED.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

if not RAW.exists():
    raise FileNotFoundError(
        f"Dataset not found: {RAW}\nDownload blinkit_data.csv from "
        "https://github.com/MalukiMorris/Blinkit-Analysis and place it in data/raw/"
    )

df = pd.read_csv(RAW)
df.columns = [c.strip().replace(" ", "_").replace("/", "_") for c in df.columns]
required = {
    "Item_Fat_Content", "Item_Identifier", "Item_Type",
    "Outlet_Establishment_Year", "Outlet_Identifier",
    "Outlet_Location_Type", "Outlet_Size", "Outlet_Type",
    "Item_Visibility", "Item_Weight", "Sales", "Rating"
}
missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing required columns: {sorted(missing)}")

df = df.drop_duplicates().copy()
for col in ["Item_Visibility", "Item_Weight", "Sales", "Rating",
            "Outlet_Establishment_Year"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

fat_map = {
    "low fat": "Low Fat", "lf": "Low Fat",
    "regular": "Regular", "reg": "Regular"
}
df["Item_Fat_Content"] = (
    df["Item_Fat_Content"].astype("string").str.strip().str.lower()
      .map(fat_map).fillna(df["Item_Fat_Content"])
)
df["Item_Type"] = df["Item_Type"].astype("string").str.strip()
df["Outlet_Type"] = df["Outlet_Type"].astype("string").str.strip()
df["Outlet_Size"] = df["Outlet_Size"].astype("string").str.strip()
df["Outlet_Location_Type"] = df["Outlet_Location_Type"].astype("string").str.strip()

# Keep missing weights as null; do not fabricate values.
df.to_csv(PROCESSED / "blinkit_cleaned.csv", index=False)

def grouped(col):
    result = (df.groupby(col, dropna=False)
                .agg(Total_Sales=("Sales", "sum"),
                     Average_Sales=("Sales", "mean"),
                     Item_Records=("Sales", "size"),
                     Average_Rating=("Rating", "mean"))
                .reset_index())
    result["Sales_Contribution_Pct"] = (
        result["Total_Sales"] / df["Sales"].sum() * 100
    )
    return result.sort_values("Total_Sales", ascending=False)

kpis = pd.DataFrame([
    ("Total Sales", df["Sales"].sum()),
    ("Average Sales per Record", df["Sales"].mean()),
    ("Item Records", len(df)),
    ("Unique Products", df["Item_Identifier"].nunique()),
    ("Unique Outlets", df["Outlet_Identifier"].nunique()),
    ("Average Rating", df["Rating"].mean()),
    ("Missing Item Weight", df["Item_Weight"].isna().sum()),
    ("Exact Duplicate Rows Removed", 0), # duplicate count is reported below
], columns=["KPI", "Value"])
kpis.loc[kpis["KPI"] == "Exact Duplicate Rows Removed", "Value"] = (
    len(pd.read_csv(RAW)) - len(df)
)
kpis.to_csv(OUT / "kpi_summary.csv", index=False)

for col, filename in [
    ("Item_Type", "sales_by_item_type.csv"),
    ("Outlet_Type", "sales_by_outlet_type.csv"),
    ("Outlet_Location_Type", "sales_by_location.csv"),
    ("Item_Fat_Content", "sales_by_fat_content.csv"),
    ("Outlet_Size", "sales_by_outlet_size.csv"),
    ("Outlet_Establishment_Year", "sales_by_establishment_year.csv"),
]:
    grouped(col).to_csv(OUT / filename, index=False)

# Simple reproducible charts
chart_specs = [
    ("Item_Type", "Sales by Item Type", "sales_by_item_type.png", 12),
    ("Outlet_Type", "Sales by Outlet Type", "sales_by_outlet_type.png", 8),
    ("Outlet_Location_Type", "Sales by Location Tier", "sales_by_location.png", 8),
    ("Item_Fat_Content", "Sales by Fat Content", "sales_by_fat_content.png", 8),
    ("Outlet_Size", "Sales by Outlet Size", "sales_by_outlet_size.png", 8),
]
for col, title, filename, height in chart_specs:
    data = grouped(col).sort_values("Total_Sales")
    fig, ax = plt.subplots(figsize=(10, height))
    ax.barh(data[col].astype(str), data["Total_Sales"])
    ax.set_title(title)
    ax.set_xlabel("Sales (source dataset units)")
    ax.set_ylabel(col.replace("_", " "))
    fig.tight_layout()
    fig.savefig(OUT / filename, dpi=160)
    plt.close(fig)

print("Analysis complete.")
print(kpis.to_string(index=False))
print(f"\nCleaned data: {PROCESSED / 'blinkit_cleaned.csv'}")
print(f"Outputs: {OUT}")
