from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def create_app() -> AppTest:
    return AppTest.from_file(str(APP_PATH)).run(timeout=30)


def test_github_pages_landing_page_has_share_metadata() -> None:
    docs_path = APP_PATH.parent / "docs"
    landing_page = (docs_path / "index.html").read_text(encoding="utf-8")

    assert 'name="description"' in landing_page
    assert 'property="og:title"' in landing_page
    assert 'property="og:description"' in landing_page
    assert 'href="https://martinminart.github.io/procurely-spend-analytics/"' in landing_page
    assert 'href="https://procurely-spend-analytics.streamlit.app/"' in landing_page
    assert 'rel="noopener noreferrer"' in landing_page
    assert (docs_path / "assets" / "procurely-favicon.svg").is_file()


def test_dashboard_renders_in_russian_and_english() -> None:
    app = create_app()

    assert not app.exception
    assert app.title[0].value == "Аналитика закупок"

    app.segmented_control(key="language").set_value("English").run(timeout=30)

    assert not app.exception
    assert app.title[0].value == "Purchasing analytics"


def test_russian_dataset_labels_and_search() -> None:
    app = create_app()
    detail_table = app.dataframe[2].value

    assert "Сумма, ₽" in detail_table.columns
    assert "Статус" in detail_table.columns
    assert "Подразделение" in detail_table.columns

    app.text_input(key="data_search").set_value("Финансы").run(timeout=30)
    detail_table = app.dataframe[2].value

    assert not detail_table.empty
    assert set(detail_table["Подразделение"]) == {"Финансы"}


def test_sql_playground_returns_query_results() -> None:
    app = create_app()
    app.text_area(key="sql_editor").set_value(
        "SELECT COUNT(*) AS order_count FROM filtered_df"
    )
    app.button(key="execute_sql").click().run(timeout=30)

    assert not app.exception
    result = app.session_state["sql_result"]
    assert isinstance(result, pd.DataFrame)
    assert result.loc[0, "order_count"] == 1200


def test_all_sample_sql_queries_execute() -> None:
    app = create_app()

    for preset in ["monthly", "suppliers", "category_savings", "risk", "high_value"]:
        app.selectbox(key="sql_preset").set_value(preset).run(timeout=30)
        app.button(key="execute_sql").click().run(timeout=30)

        assert not app.exception
        assert "sql_error" not in app.session_state
        assert isinstance(app.session_state["sql_result"], pd.DataFrame)


def test_sql_result_can_be_filtered_and_sorted() -> None:
    app = create_app()
    app.text_area(key="sql_editor").set_value(
        "SELECT Vendor, Amount FROM filtered_df"
    )
    app.button(key="execute_sql").click().run(timeout=30)

    app.text_input(key="sql_filter_Vendor|Amount").set_value(
        "Acme Solutions"
    ).run(timeout=30)
    app.selectbox(key="sql_sort_Vendor|Amount").set_value("Amount").run(timeout=30)
    app.toggle(key="sql_descending_Vendor|Amount").set_value(True).run(timeout=30)

    assert not app.exception
    result = app.dataframe[-1].value
    assert not result.empty
    assert set(result["Vendor"]) == {"Acme Solutions"}
    assert result["Amount"].is_monotonic_decreasing


@pytest.mark.parametrize(
    ("query", "expected_error"),
    [
        ("CREATE TABLE example (value INTEGER)", "Разрешены только запросы"),
        ("SELECT 1; SELECT 2", "Разрешён только один SQL-запрос"),
    ],
)
def test_sql_playground_rejects_non_select_or_multiple_statements(
    query: str, expected_error: str
) -> None:
    app = create_app()
    app.text_area(key="sql_editor").set_value(query)
    app.button(key="execute_sql").click().run(timeout=30)

    assert not app.exception
    assert expected_error in app.session_state["sql_error"]
