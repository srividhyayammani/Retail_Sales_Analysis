"""Reusable data preparation and descriptive analysis for the Rossmann store-sales data."""
from pathlib import Path

import pandas as pd

TRAIN_COLUMNS = {"Store", "Date", "Sales", "Customers", "Open", "Promo", "DayOfWeek"}
STORE_COLUMNS = {"Store", "StoreType", "Assortment", "CompetitionDistance", "Promo2"}


def _check_columns(frame: pd.DataFrame, required: set[str], label: str) -> None:
    missing = sorted(required.difference(frame.columns))
    if missing:
        raise ValueError(f"{label} data is missing required columns: {missing}")


def prepare_sales_data(train: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    """Validate, join store metadata and add calendar fields without mutating inputs."""
    _check_columns(train, TRAIN_COLUMNS, "Sales")
    _check_columns(stores, STORE_COLUMNS, "Store")

    if stores["Store"].duplicated().any():
        raise ValueError("Store metadata must contain one row per Store.")

    sales = train.copy()
    metadata = stores.copy()
    sales["Date"] = pd.to_datetime(sales["Date"], errors="coerce")
    if sales["Date"].isna().any():
        raise ValueError("Sales data contains missing or invalid Date values.")

    for column in ("Store", "Sales", "Customers", "Open", "Promo", "DayOfWeek"):
        sales[column] = pd.to_numeric(sales[column], errors="coerce")
    if sales[["Store", "Sales", "DayOfWeek"]].isna().any().any():
        raise ValueError("Store, Sales and DayOfWeek must contain numeric values.")

    merged = sales.merge(
        metadata, on="Store", how="left", validate="many_to_one", indicator=True
    )
    unmatched = int((merged["_merge"] != "both").sum())
    if unmatched:
        missing_stores = sorted(merged.loc[merged["_merge"] != "both", "Store"].unique())
        raise ValueError(f"Sales rows reference unknown stores: {missing_stores[:10]}")

    merged = merged.drop(columns="_merge")
    merged["Year"] = merged["Date"].dt.year
    merged["Month"] = merged["Date"].dt.month
    merged["Day"] = merged["Date"].dt.day
    merged["WeekOfYear"] = merged["Date"].dt.isocalendar().week.astype("int64")
    return merged.sort_values(["Date", "Store"]).reset_index(drop=True)


def load_sales_data(
    train_path: str | Path = "train.csv.zip",
    store_path: str | Path = "store.csv",
) -> pd.DataFrame:
    """Read the committed Rossmann train archive and store metadata."""
    train_path, store_path = Path(train_path), Path(store_path)
    if not train_path.exists():
        raise FileNotFoundError(f"Training data not found: {train_path}")
    if not store_path.exists():
        raise FileNotFoundError(f"Store metadata not found: {store_path}")
    train = pd.read_csv(train_path)
    stores = pd.read_csv(store_path)
    return prepare_sales_data(train, stores)


def sales_summary(data: pd.DataFrame) -> dict:
    """Return descriptive KPIs for open stores; these are not causal estimates."""
    _check_columns(data, {"Sales", "Customers", "Open", "Store"}, "Prepared sales")
    open_rows = data.loc[data["Open"].eq(1)].copy()
    if open_rows.empty:
        raise ValueError("No open-store records are available for the selected data.")

    return {
        "open_store_days": int(len(open_rows)),
        "stores": int(open_rows["Store"].nunique()),
        "total_sales": float(open_rows["Sales"].sum()),
        "average_daily_sales_per_store": float(
            open_rows.groupby("Store")["Sales"].mean().mean()
        ),
        "total_customers": int(open_rows["Customers"].fillna(0).sum()),
    }


def grouped_sales(data: pd.DataFrame, group_column: str) -> pd.DataFrame:
    """Aggregate open-store sales by an approved dimension."""
    allowed = {"Date", "Year", "Month", "DayOfWeek", "Promo", "Store", "StoreType"}
    if group_column not in allowed:
        raise ValueError(f"Unsupported grouping column: {group_column}")
    _check_columns(data, {"Sales", "Open", group_column}, "Prepared sales")
    return (
        data.loc[data["Open"].eq(1)]
        .groupby(group_column, dropna=False)
        .agg(
            sales=("Sales", "sum"),
            average_sales=("Sales", "mean"),
            store_days=("Sales", "size"),
        )
        .reset_index()
        .sort_values(group_column)
        .reset_index(drop=True)
    )


def main() -> None:
    data = load_sales_data()
    print("Prepared rows:", f"{len(data):,}")
    for key, value in sales_summary(data).items():
        print(f"{key}: {value:,.2f}" if isinstance(value, float) else f"{key}: {value:,}")
    output = Path("data/processed")
    output.mkdir(parents=True, exist_ok=True)
    data.to_csv(output / "retail_sales_prepared.csv", index=False)
    print(f"Saved: {output / 'retail_sales_prepared.csv'}")


if __name__ == "__main__":
    main()
