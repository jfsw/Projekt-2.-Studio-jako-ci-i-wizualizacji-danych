from pathlib import Path

import pandas as pd
import pytest

from src.session import DataSession


DATA_DIR = Path(__file__).parent / "data"


@pytest.mark.parametrize(
    ("filename", "expected_columns", "expected_rows"),
    [
        ("comma_issues.csv", ["price", "rooms", "zone"], 5),
        ("semicolon_range.csv", ["value", "group", "label"], 4),
        ("text_missing.csv", ["category", "score"], 4),
    ],
)
def test_loads_representative_csv_files(filename, expected_columns, expected_rows):
    session = DataSession.from_csv(DATA_DIR / filename)

    assert session.current.columns.tolist() == expected_columns
    assert len(session.current) == expected_rows


def test_profile_reports_missing_types_unique_and_descriptive_stats():
    df = pd.DataFrame({"A": [1, 2, None, 2], "B": ["x", "y", "x", "x"]})
    session = DataSession(df)
    profile = session.profile()

    assert profile.loc["A", "missing"] == 1
    assert profile.loc["A", "missing_pct"] == 25
    assert profile.loc["B", "dtype"] == "object"
    assert profile.loc["B", "unique"] == 2
    assert session.summary_stats().loc["A", "mean"] == pytest.approx(5 / 3)


def test_drop_duplicates():
    df = pd.DataFrame({"A": [1, 1, 2], "B": [10, 10, 20]})
    session = DataSession(df)
    removed = session.drop_exact_duplicates()

    assert removed == 1
    assert len(session.current) == 2


def test_missing_value_drop_and_imputation_strategies():
    df = pd.DataFrame({"number": [10.0, None, 30.0], "category": ["a", None, "a"]})
    session = DataSession(df)

    assert session.handle_missing("number", strategy="mean") == 1
    assert session.current.loc[1, "number"] == 20
    assert session.handle_missing("category", strategy="most_frequent") == 1
    assert session.current.loc[1, "category"] == "a"
    assert session.handle_missing("number", strategy="drop") == 0
    assert session.raw.isna().sum().sum() == 2


def test_invalid_numeric_values_must_be_explicitly_marked_before_range_checks():
    session = DataSession(pd.DataFrame({"value": ["1", "bad", "3"], "untouched": [1, 2, 3]}))

    with pytest.raises(ValueError, match="niepoprawnych wartości"):
        session.check_range_violations("value", min_val=0)

    assert session.coerce_invalid_numeric("value") == 1
    assert session.current["value"].isna().sum() == 1
    assert session.current["untouched"].tolist() == [1, 2, 3]
    assert session.handle_missing("value", strategy="median") == 1
    assert session.current["value"].tolist() == [1.0, 2.0, 3.0]


def test_range_flags_without_changing_rows_and_outliers_are_audited():
    session = DataSession(pd.DataFrame({"value": [1, 2, 3, 100]}))

    assert session.apply_range_rule("value", min_val=0, max_val=10, action="flag") == 1
    assert len(session.current) == 4
    assert session.current["value_out_of_range"].tolist() == [False, False, False, True]
    assert session.handle_outliers_iqr("value", action="flag", justification="retain for review") == 1
    assert any("retain for review" in item and "przed: 4, po: 4" in item for item in session.audit_log)


def test_reset_restores_raw_data_and_logs_operation():
    session = DataSession(pd.DataFrame({"value": [1, 1, 2]}))
    session.drop_exact_duplicates()

    session.reset()

    assert len(session.current) == 3
    assert len(session.audit_log) == 2


def test_malformed_csv_fails_with_controlled_error(tmp_path):
    malformed = tmp_path / "malformed.csv"
    malformed.write_text("name,value\nok,1\nbad,2,3\n", encoding="utf-8")

    with pytest.raises(ValueError, match="Błąd parsowania"):
        DataSession.from_csv(malformed)