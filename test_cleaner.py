import pandas as pd
from cleaner import apply_plan


def make_data():
    return pd.DataFrame({
        "Name": ["A", "B", "C", "D"],
        "Age": [20, None, 30, None],
        "Cabin": [None, None, None, "C85"],
        "Port": ["S", "S", "C", None],
    })


def test_median_fills_number_column():
    cleaned, report = apply_plan(make_data(), {"Age": "fill_median"}, [])
    assert cleaned["Age"].isna().sum() == 0
    assert cleaned["Age"].iloc[1] == 25


def test_mode_fills_with_most_common():
    cleaned, report = apply_plan(make_data(), {"Port": "fill_mode"}, [])
    assert cleaned["Port"].iloc[3] == "S"
    assert len(report) == 1


def test_mode_refused_on_completely_empty_column():
    data = make_data()
    data["Empty"] = None
    cleaned, report = apply_plan(data, {"Empty": "fill_mode"}, [])
    assert "REFUSED" in report[0]
    assert len(report) == 1


def test_median_refused_on_text_column():
    data = make_data()
    data.loc[0, "Name"] = None
    cleaned, report = apply_plan(data, {"Name": "fill_median"}, [])
    assert cleaned["Name"].isna().sum() == 1
    assert "REFUSED" in report[0]


def test_drop_when_mostly_empty():
    cleaned, report = apply_plan(make_data(), {"Cabin": "drop_column"}, [])
    assert "Cabin" not in cleaned.columns


def test_drop_refused_when_mostly_full():
    cleaned, report = apply_plan(make_data(), {"Port": "drop_column"}, [])
    assert "Port" in cleaned.columns
    assert "REFUSED" in report[0]


def test_protected_column_is_not_dropped():
    cleaned, report = apply_plan(make_data(), {"Cabin": "drop_column"}, ["Cabin"])
    assert "Cabin" in cleaned.columns
    assert cleaned["Cabin"].isna().sum() == 0
    assert "PROTECTED" in report[0]


def test_column_made_up_by_ai_is_ignored():
    cleaned, report = apply_plan(make_data(), {"Ghost": "fill_median"}, [])
    assert list(cleaned.columns) == list(make_data().columns)
    assert report == []


def test_unknown_action_is_skipped():
    cleaned, report = apply_plan(make_data(), {"Age": "delete_everything"}, [])
    assert cleaned["Age"].isna().sum() == 2
    assert "skipped" in report[0]


def test_original_table_is_not_changed():
    data = make_data()
    apply_plan(data, {"Age": "fill_median"}, [])
    assert data["Age"].isna().sum() == 2