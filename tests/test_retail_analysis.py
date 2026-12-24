import pandas as pd
import pytest

from retail_analysis import grouped_sales, prepare_sales_data, sales_summary


@pytest.fixture
def source_frames():
    train = pd.DataFrame({
        "Store": [1, 1, 2, 2],
        "Date": ["2015-01-01", "2015-01-02", "2015-01-01", "2015-01-02"],
        "Sales": [100, 120, 200, 0],
        "Customers": [10, 12, 20, 0],
        "Open": [1, 1, 1, 0],
        "Promo": [0, 1, 0, 1],
        "DayOfWeek": [3, 4, 3, 4],
    })
    stores = pd.DataFrame({
        "Store": [1, 2],
        "StoreType": ["a", "b"],
        "Assortment": ["a", "c"],
        "CompetitionDistance": [100, 200],
        "Promo2": [0, 1],
    })
    return train, stores


def test_prepare_sales_data_joins_metadata_and_creates_calendar(source_frames):
    train, stores = source_frames
    result = prepare_sales_data(train, stores)
    assert len(result) == len(train)
    assert result["StoreType"].notna().all()
    assert result["Year"].tolist() == [2015, 2015, 2015, 2015]
    assert result["Month"].tolist() == [1, 1, 1, 1]


def test_prepare_rejects_missing_columns(source_frames):
    train, stores = source_frames
    with pytest.raises(ValueError, match="missing required columns"):
        prepare_sales_data(train.drop(columns=["Sales"]), stores)


def test_prepare_rejects_duplicate_store_metadata(source_frames):
    train, stores = source_frames
    stores = pd.concat([stores, stores.iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="one row per Store"):
        prepare_sales_data(train, stores)


def test_prepare_rejects_unknown_store(source_frames):
    train, stores = source_frames
    stores = stores.loc[stores["Store"] != 2]
    with pytest.raises(ValueError, match="unknown stores"):
        prepare_sales_data(train, stores)


def test_prepare_rejects_invalid_dates(source_frames):
    train, stores = source_frames
    train.loc[0, "Date"] = "not-a-date"
    with pytest.raises(ValueError, match="invalid Date"):
        prepare_sales_data(train, stores)


def test_sales_summary_uses_open_store_days(source_frames):
    train, stores = source_frames
    data = prepare_sales_data(train, stores)
    summary = sales_summary(data)
    assert summary["open_store_days"] == 3
    assert summary["stores"] == 2
    assert summary["total_sales"] == 420
    assert summary["total_customers"] == 42


def test_grouped_sales_aggregates_open_store_sales(source_frames):
    train, stores = source_frames
    data = prepare_sales_data(train, stores)
    by_promo = grouped_sales(data, "Promo").set_index("Promo")
    assert by_promo.loc[0, "sales"] == 300
    assert by_promo.loc[1, "sales"] == 120


def test_grouped_sales_rejects_arbitrary_column(source_frames):
    train, stores = source_frames
    data = prepare_sales_data(train, stores)
    with pytest.raises(ValueError, match="Unsupported grouping"):
        grouped_sales(data, "Customers")
