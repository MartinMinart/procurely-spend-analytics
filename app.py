from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import streamlit as st


CURRENCY_FORMAT = "₽ %,.0f"
APP_DESCRIPTION = (
    "Procurely — демонстрационный BI-дашборд закупок: KPI, фильтры, "
    "аналитика поставщиков и SQL-песочница на синтетических данных."
)

st.set_page_config(
    page_title="Procurely | Purchasing analytics",
    page_icon=(
        Path(__file__).resolve().parent
        / "docs"
        / "assets"
        / "procurely-favicon.svg"
    ),
    layout="wide",
    menu_items={
        "About": f"## Procurely\n\n{APP_DESCRIPTION}",
    },
)

COPY = {
    "ru": {
        "sidebar_title": "Аналитика закупок",
        "sidebar_caption": "Демонстрационный контроль закупок",
        "departments": "Подразделения",
        "categories": "Категории",
        "statuses": "Статусы",
        "period": "Период создания заявки",
        "reset": "Сбросить фильтры",
        "title": "Аналитика закупок",
        "caption": "Демонстрационный набор данных | 2025 год | Синтетические данные",
        "intro": "Используйте вкладки «Обзор», «Процесс закупки», «Поставщики» и «Данные и SQL». Фильтры слева меняют срезы; таблицы можно сортировать по заголовкам, а результат SQL — дополнительно фильтровать и сортировать.",
        "orders": "заявок",
        "departments_count": "подразделений",
        "vendors_count": "поставщиков",
        "export": "Экспорт CSV",
        "no_data": "По выбранным фильтрам заявок не найдено.",
        "spend": "Общий объём закупок",
        "po_count": "заявок",
        "savings": "Экономия",
        "spend_share": "от суммы закупок",
        "lead_time": "Средний срок закупки",
        "day_unit": "дн.",
        "overdue": "с просрочкой",
        "at_risk": "Заявки под риском",
        "pipeline_share": "от всех заявок",
        "overview": "Обзор",
        "process": "Процесс закупки",
        "supplier_performance": "Поставщики",
        "data_explorer": "Данные и SQL",
        "monthly": "Закупки и экономия по месяцам",
        "spend_category": "Закупки по категориям",
        "pipeline_status": "Заявки по статусам",
        "top_departments": "Закупки по подразделениям",
        "concentration": "Крупнейшие поставщики",
        "approval_lead": "Срок закупки по статусам",
        "process_health": "Показатели процесса",
        "completion": "Доля завершённых заявок",
        "on_track": "Заявки без просрочки",
        "health_note": "Просрочка рассчитывается по модельному сроку и статусу заявки.",
        "attention_queue": "Заявки, требующие внимания",
        "scorecard": "Сводная оценка поставщиков",
        "inspect_supplier": "Выберите поставщика",
        "supplier_spend": "Объём закупок у поставщика",
        "supplier_lead": "Средний срок поставки",
        "supplier_savings": "Экономия по поставщику",
        "supplier_ontime": "Заявки без просрочки, %",
        "search": "Поиск по номеру, поставщику или подразделению",
        "search_placeholder": "Например, PO-2025, Acme Solutions или Финансы",
        "query_presets": "Готовый аналитический запрос",
        "sql_label": "SQL-запрос",
        "sql_help": "Запрос выполняется в DuckDB по таблицам filtered_df (текущие фильтры) и purchase_orders (весь набор). Доступны только SELECT-запросы; при изменении фильтров результат сбрасывается.",
        "run_query": "Выполнить запрос",
        "query_result": "Результат SQL-запроса",
        "query_error": "Не удалось выполнить SQL-запрос",
        "sql_empty": "Введите SQL-запрос.",
        "sql_single": "Разрешён только один SQL-запрос за раз.",
        "sql_select_only": "Разрешены только запросы SELECT или WITH ... SELECT.",
        "sql_too_long": "Запрос слишком длинный (максимум 10 000 символов).",
        "rows": "строк",
        "records": "Строки набора данных",
        "filter_rows": "Фильтр строк результата",
        "filter_rows_placeholder": "Поиск значения в любой колонке",
        "sort_by": "Сортировать по",
        "sort_descending": "По убыванию",
        "preset_warning": "Не удалось распознать сохранённый SQL-шаблон. Выбран первый шаблон.",
        "unknown": "Неизвестный запрос",
        "reset_done": "Фильтры сброшены",
        "spend_axis": "Сумма, ₽",
        "days_axis": "Дни",
        "month_label": "Месяц",
        "spend_label": "Закупки, ₽",
        "savings_label": "Экономия, ₽",
        "orders_label": "Количество заявок",
        "department_label": "Подразделение",
        "status_label": "Статус",
        "lead_label": "Срок закупки, дни",
    },
    "en": {
        "sidebar_title": "Purchasing analytics",
        "sidebar_caption": "Demonstration purchasing control tower",
        "departments": "Departments",
        "categories": "Categories",
        "statuses": "Statuses",
        "period": "Created date range",
        "reset": "Reset filters",
        "title": "Purchasing analytics",
        "caption": "Demonstration dataset | 2025 | Synthetic data",
        "intro": "Use the Overview, Procurement process, Suppliers, and Data & SQL tabs. Filters on the left update the current slice; sort tables by column headers, and filter or sort SQL results below.",
        "orders": "purchase orders",
        "departments_count": "departments",
        "vendors_count": "suppliers",
        "export": "Export CSV",
        "no_data": "No purchase orders match the selected filters.",
        "spend": "Total spend",
        "po_count": "purchase orders",
        "savings": "Negotiated savings",
        "spend_share": "of total spend",
        "lead_time": "Average lead time",
        "day_unit": "days",
        "overdue": "overdue",
        "at_risk": "Orders at risk",
        "pipeline_share": "of all orders",
        "overview": "Overview",
        "process": "Procurement process",
        "supplier_performance": "Suppliers",
        "data_explorer": "Data & SQL",
        "monthly": "Monthly spend and savings",
        "spend_category": "Spend by category",
        "pipeline_status": "Orders by status",
        "top_departments": "Spend by department",
        "concentration": "Largest suppliers",
        "approval_lead": "Lead time by status",
        "process_health": "Process health",
        "completion": "Completed orders",
        "on_track": "Orders without overdue",
        "health_note": "Overdue status is derived from the simulated lead-time baseline and order status.",
        "attention_queue": "Orders requiring attention",
        "scorecard": "Supplier scorecard",
        "inspect_supplier": "Select a supplier",
        "supplier_spend": "Supplier spend",
        "supplier_lead": "Average lead time",
        "supplier_savings": "Supplier savings",
        "supplier_ontime": "Orders on time, %",
        "search": "Search by PO number, supplier, or department",
        "search_placeholder": "For example, PO-2025, Acme Solutions, or Finance",
        "query_presets": "Sample analytical query",
        "sql_label": "SQL query",
        "sql_help": "Queries run in DuckDB against filtered_df (current filters) and purchase_orders (full dataset). SELECT queries only; results clear when filters change.",
        "run_query": "Run query",
        "query_result": "SQL query result",
        "query_error": "Could not execute SQL query",
        "sql_empty": "Enter a SQL query.",
        "sql_single": "Only one SQL statement can be run at a time.",
        "sql_select_only": "Only SELECT or WITH ... SELECT queries are allowed.",
        "sql_too_long": "Query is too long (maximum 10,000 characters).",
        "rows": "rows",
        "records": "Dataset records",
        "filter_rows": "Filter result rows",
        "filter_rows_placeholder": "Search values across all columns",
        "sort_by": "Sort by",
        "sort_descending": "Descending",
        "preset_warning": "The saved SQL preset was not recognized. The first preset was selected.",
        "unknown": "Unknown query",
        "reset_done": "Filters have been reset",
        "spend_axis": "Amount, RUB",
        "days_axis": "Days",
        "month_label": "Month",
        "spend_label": "Spend, RUB",
        "savings_label": "Savings, RUB",
        "orders_label": "Orders",
        "department_label": "Department",
        "status_label": "Status",
        "lead_label": "Lead time, days",
    },
}

DIMENSION_LABELS = {
    "departments": {
        "IT": "ИТ",
        "Marketing": "Маркетинг",
        "Operations": "Операции",
        "HR": "Персонал",
        "Finance": "Финансы",
        "Facilities": "Инфраструктура",
    },
    "categories": {
        "Software": "Программное обеспечение",
        "Marketing services": "Маркетинговые услуги",
        "Professional services": "Профессиональные услуги",
        "Office supplies": "Канцелярия",
        "Facilities": "Инфраструктура",
        "Hardware": "Оборудование",
    },
    "statuses": {
        "Completed": "Завершена",
        "Approved": "Одобрена",
        "In approval": "На согласовании",
        "At risk": "Под риском",
        "On hold": "Приостановлена",
    },
}

DATA_COLUMN_LABELS_RU = {
    "PO number": "Номер заявки",
    "Created date": "Дата создания",
    "Vendor": "Поставщик",
    "Department": "Подразделение",
    "Category": "Категория",
    "Status": "Статус",
    "Amount": "Сумма, ₽",
    "Lead time days": "Срок закупки, дни",
    "Baseline lead days": "Базовый срок, дни",
    "Savings %": "Экономия, %",
    "Vendor tier": "Уровень поставщика",
    "Savings": "Экономия, ₽",
    "Overdue": "Просрочка",
    "Orders": "Заявки",
    "Spend": "Сумма закупок, ₽",
    "Avg_lead_days": "Средний срок, дни",
    "On_time_pct": "Без просрочки, %",
}


def localize_dataframe(data: pd.DataFrame, language: str) -> pd.DataFrame:
    if language != "ru":
        return data

    localized = data.copy()
    value_translations = {
        "Department": DIMENSION_LABELS["departments"],
        "Category": DIMENSION_LABELS["categories"],
        "Status": DIMENSION_LABELS["statuses"],
    }
    for column, translations in value_translations.items():
        if column in localized:
            localized[column] = localized[column].map(
                lambda value: translations.get(value, value)
            )
    if "Overdue" in localized:
        localized["Overdue"] = localized["Overdue"].map(
            {True: "Да", False: "Нет"}
        )
    return localized.rename(columns=DATA_COLUMN_LABELS_RU)


@st.cache_data
def generate_purchase_orders(num_orders: int = 1200) -> pd.DataFrame:
    rng = np.random.default_rng(42)

    departments = ["IT", "Marketing", "Operations", "HR", "Finance", "Facilities"]
    vendors = {
        "Acme Solutions": "A",
        "Northstar Group": "A",
        "Vertex Supplies": "B",
        "BluePeak IT": "A",
        "Greenline Facilities": "B",
        "Momentum Media": "C",
    }
    vendor_categories = {
        "Acme Solutions": "Software",
        "Northstar Group": "Professional services",
        "Vertex Supplies": "Office supplies",
        "BluePeak IT": "Hardware",
        "Greenline Facilities": "Facilities",
        "Momentum Media": "Marketing services",
    }
    vendor_names = list(vendors)
    statuses = ["Completed", "Approved", "In approval", "At risk", "On hold"]
    status_weights = [0.42, 0.23, 0.16, 0.11, 0.08]

    start = pd.Timestamp("2025-01-01")
    created_dates = start + pd.to_timedelta(rng.integers(0, 365, num_orders), unit="D")
    selected_vendors = rng.choice(vendor_names, num_orders)
    departments_selected = rng.choice(departments, num_orders)
    categories_selected = [
        vendor_categories[vendor] for vendor in selected_vendors
    ]
    statuses_selected = rng.choice(statuses, num_orders, p=status_weights)

    amounts = rng.lognormal(mean=10.1, sigma=0.48, size=num_orders).round(-2)
    amounts = np.clip(amounts, 25_000, 1_200_000)
    lead_times = rng.normal(loc=18, scale=7, size=num_orders).round().astype(int)
    lead_times = np.clip(lead_times, 3, 52)
    baseline_lead = lead_times + rng.integers(2, 16, num_orders)
    savings_pct = rng.normal(loc=4.8, scale=2.1, size=num_orders)
    savings_pct = np.clip(savings_pct, 0.2, 12).round(2)

    df = pd.DataFrame(
        {
            "PO number": [f"PO-{2025}-{i:05d}" for i in range(1001, 1001 + num_orders)],
            "Created date": created_dates,
            "Vendor": selected_vendors,
            "Department": departments_selected,
            "Category": categories_selected,
            "Status": statuses_selected,
            "Amount": amounts,
            "Lead time days": lead_times,
            "Baseline lead days": baseline_lead,
            "Savings %": savings_pct,
        }
    )
    df["Vendor tier"] = df["Vendor"].map(vendors)
    df["Savings"] = (df["Amount"] * df["Savings %"] / 100).round(0)
    df["Overdue"] = (
        (df["Status"].isin(["In approval", "Approved", "At risk"]))
        & (df["Lead time days"] > df["Baseline lead days"] * 0.9)
    )

    return df


@st.cache_data
def monthly_spend(po_df: pd.DataFrame) -> pd.DataFrame:
    result = po_df.copy()
    result["Month"] = result["Created date"].dt.to_period("M").astype(str)
    return (
        result.groupby("Month", as_index=False)
        .agg(Spend=("Amount", "sum"), Savings=("Savings", "sum"))
        .sort_values("Month")
    )


@st.cache_data
def supplier_performance(po_df: pd.DataFrame) -> pd.DataFrame:
    return (
        po_df.groupby(["Vendor", "Vendor tier"], as_index=False)
        .agg(
            Orders=("PO number", "nunique"),
            Spend=("Amount", "sum"),
            Savings=("Savings", "sum"),
            Avg_lead_days=("Lead time days", "mean"),
            On_time_pct=("Overdue", lambda values: round((~values).mean() * 100, 1)),
        )
        .sort_values("Spend", ascending=False)
    )


language_options = ["Русский", "English"]
title_col, language_col = st.columns([5, 1], vertical_alignment="center")
with language_col:
    selected_language = st.segmented_control(
        "Язык / Language",
        language_options,
        default="Русский",
        key="language",
        label_visibility="collapsed",
    )
language = "ru" if selected_language == "Русский" else "en"
t = COPY[language]
with title_col:
    st.title(t["title"], icon=":material/account_balance:")
st.caption(t["caption"])
st.markdown(t["intro"])

st.sidebar.markdown(f"### Procurely · {t['sidebar_title']}")
st.sidebar.caption(t["sidebar_caption"])

po_df = generate_purchase_orders()


def filter_options(column: str, dimension: str) -> tuple[list[str], dict[str, str]]:
    source_values = po_df[column].unique().tolist()
    labels = DIMENSION_LABELS[dimension] if language == "ru" else {}
    display_values = [labels.get(value, value) for value in source_values]
    return display_values, dict(zip(display_values, source_values))


department_options, department_values = filter_options("Department", "departments")
category_options, category_values = filter_options("Category", "categories")
status_options, status_values = filter_options("Status", "statuses")

selected_departments = st.sidebar.pills(
    t["departments"],
    department_options,
    selection_mode="multi",
    default=[],
)
selected_categories = st.sidebar.pills(
    t["categories"],
    category_options,
    selection_mode="multi",
    default=[],
)
selected_statuses = st.sidebar.pills(
    t["statuses"],
    status_options,
    selection_mode="multi",
    default=[],
)

min_date = po_df["Created date"].min().date()
max_date = po_df["Created date"].max().date()
date_range = st.sidebar.date_input(
    t["period"],
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

if st.sidebar.button(t["reset"], icon=":material/restart_alt:", width="stretch"):
    st.rerun()

filtered_df = po_df.copy()
if selected_departments:
    filtered_df = filtered_df[
        filtered_df["Department"].isin(
            [department_values[value] for value in selected_departments]
        )
    ]
if selected_categories:
    filtered_df = filtered_df[
        filtered_df["Category"].isin(
            [category_values[value] for value in selected_categories]
        )
    ]
if selected_statuses:
    filtered_df = filtered_df[
        filtered_df["Status"].isin([status_values[value] for value in selected_statuses])
    ]
if len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        (filtered_df["Created date"].dt.date >= start_date)
        & (filtered_df["Created date"].dt.date <= end_date)
    ]

filter_signature = (
    tuple(sorted(selected_departments)),
    tuple(sorted(selected_categories)),
    tuple(sorted(selected_statuses)),
    tuple(date_range) if len(date_range) == 2 else (),
)
if (
    "_sql_filter_signature" in st.session_state
    and st.session_state["_sql_filter_signature"] != filter_signature
):
    st.session_state.pop("sql_result", None)
    st.session_state.pop("sql_error", None)
st.session_state["_sql_filter_signature"] = filter_signature


toolbar_left, toolbar_right = st.columns([4, 1], vertical_alignment="bottom")
with toolbar_left:
    st.markdown(
        f"**{filtered_df['PO number'].nunique():,}** {t['orders']}  "
        f"|  **{filtered_df['Department'].nunique()}** {t['departments_count']}  "
        f"|  **{filtered_df['Vendor'].nunique()}** {t['vendors_count']}"
    )
with toolbar_right:
    st.download_button(
        t["export"],
        localize_dataframe(filtered_df, language).to_csv(index=False).encode("utf-8-sig"),
        file_name="purchasing-control-tower.csv",
        mime="text/csv",
        icon=":material/download:",
        width="stretch",
    )

if filtered_df.empty:
    st.warning(t["no_data"], icon=":material/filter_alt_off:")
    st.stop()

total_spend = filtered_df["Amount"].sum()
total_savings = filtered_df["Savings"].sum()
avg_lead = filtered_df["Lead time days"].mean()
overdue_count = int(filtered_df["Overdue"].sum())
at_risk_count = int((filtered_df["Status"] == "At risk").sum())

monthly = monthly_spend(filtered_df)
suppliers = supplier_performance(filtered_df)

with st.container(horizontal=True):
    st.metric(
        t["spend"],
        f"₽{total_spend / 1_000_000:.2f}M",
        f"{len(filtered_df):,} {t['po_count']}",
        border=True,
        height="stretch",
    )
    st.metric(
        t["savings"],
        f"₽{total_savings / 1_000_000:.2f}M",
        f"{total_savings / total_spend:.1%} {t['spend_share']}",
        border=True,
        height="stretch",
    )
    st.metric(
        t["lead_time"],
        f"{avg_lead:.1f} {t['day_unit']}",
        f"{overdue_count} {t['overdue']}",
        delta_color="inverse",
        border=True,
        height="stretch",
    )
    st.metric(
        t["at_risk"],
        f"{at_risk_count}",
        f"{at_risk_count / len(filtered_df):.1%} {t['pipeline_share']}",
        delta_color="inverse",
        border=True,
        height="stretch",
    )

overview, process, suppliers_view, detail = st.tabs(
    [
        t["overview"],
        t["process"],
        t["supplier_performance"],
        t["data_explorer"],
    ]
)

with overview:
    left, right = st.columns([1.6, 1], gap="medium")
    with left:
        with st.container(border=True):
            st.subheader(t["monthly"], divider=False)
            monthly_chart = monthly.rename(
                columns={
                    "Month": t["month_label"],
                    "Spend": t["spend_label"],
                    "Savings": t["savings_label"],
                }
            )
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "axis", "valueFormatter": "accounting"},
                    "legend": {"top": 0},
                    "grid": {"left": 55, "right": 20, "top": 55, "bottom": 35},
                    "dataset": {"source": monthly_chart},
                    "xAxis": {"type": "category"},
                    "yAxis": {"type": "value"},
                    "dataZoom": [{"type": "inside"}, {"type": "slider"}],
                    "series": [
                        {
                            "type": "bar",
                            "name": t["spend_label"],
                            "encode": {
                                "x": t["month_label"],
                                "y": t["spend_label"],
                            },
                        },
                        {
                            "type": "line",
                            "name": t["savings_label"],
                            "encode": {
                                "x": t["month_label"],
                                "y": t["savings_label"],
                            },
                            "smooth": True,
                        },
                    ],
                },
                height=320,
                alt=t["monthly"],
            )

    with right:
        with st.container(border=True):
            st.subheader(t["spend_category"], divider=False)
            category_spend = (
                filtered_df.groupby("Category", as_index=False)["Amount"].sum()
                .sort_values("Amount", ascending=False)
            )
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "item", "valueFormatter": "accounting"},
                    "legend": {"orient": "vertical", "left": "left", "top": "middle"},
                    "series": [
                        {
                            "type": "pie",
                            "radius": ["42%", "68%"],
                            "center": ["68%", "50%"],
                            "data": [
                                {
                                    "name": DIMENSION_LABELS["categories"].get(
                                        row.Category, row.Category
                                    )
                                    if language == "ru"
                                    else row.Category,
                                    "value": float(row.Amount),
                                }
                                for row in category_spend.itertuples()
                            ],
                            "label": {"show": False},
                            "emphasis": {"label": {"show": True, "fontWeight": "bold"}},
                        }
                    ],
                },
                height=320,
                alt=t["spend_category"],
            )

    left, center, right = st.columns(3, gap="medium")
    with left:
        with st.container(border=True):
            st.subheader(t["pipeline_status"], divider=False)
            status_counts = (
                filtered_df["Status"]
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Orders")
            )
            if language == "ru":
                status_counts["Status"] = status_counts["Status"].map(
                    DIMENSION_LABELS["statuses"]
                )
            status_counts = status_counts.rename(
                columns={"Status": t["status_label"], "Orders": t["orders_label"]}
            )
            st.bar_chart(
                status_counts,
                x=t["status_label"],
                y=t["orders_label"],
                horizontal=True,
                height=260,
                alt=t["pipeline_status"],
            )
    with center:
        with st.container(border=True):
            st.subheader(t["top_departments"], divider=False)
            dept_spend = (
                filtered_df.groupby("Department", as_index=False)["Amount"].sum()
                .sort_values("Amount", ascending=False)
                .head(6)
            )
            if language == "ru":
                dept_spend["Department"] = dept_spend["Department"].map(
                    DIMENSION_LABELS["departments"]
                )
            dept_spend = dept_spend.rename(
                columns={
                    "Department": t["department_label"],
                    "Amount": t["spend_label"],
                }
            )
            st.bar_chart(
                dept_spend,
                x=t["department_label"],
                y=t["spend_label"],
                height=260,
                alt=t["top_departments"],
            )
    with right:
        with st.container(border=True):
            st.subheader(t["concentration"], divider=False)
            concentration = suppliers.head(5)[["Vendor", "Spend"]]
            concentration = concentration.rename(
                columns={"Spend": t["spend_label"]}
            )
            st.bar_chart(
                concentration,
                x="Vendor",
                y=t["spend_label"],
                height=260,
                alt=t["concentration"],
            )

with process:
    col_a, col_b = st.columns([1.25, 1], gap="medium")
    with col_a:
        with st.container(border=True):
            st.subheader(t["approval_lead"], divider=False)
            lead_by_status = (
                filtered_df.groupby("Status", as_index=False)["Lead time days"].mean()
                .sort_values("Lead time days")
            )
            if language == "ru":
                lead_by_status["Status"] = lead_by_status["Status"].map(
                    DIMENSION_LABELS["statuses"]
                )
            lead_by_status = lead_by_status.rename(
                columns={
                    "Status": t["status_label"],
                    "Lead time days": t["lead_label"],
                }
            )
            st.echarts_chart(
                {
                    "tooltip": {"trigger": "axis", "valueFormatter": "plain"},
                    "grid": {"left": 45, "right": 20, "top": 30, "bottom": 35},
                    "dataset": {"source": lead_by_status},
                    "xAxis": {"type": "category"},
                    "yAxis": {"type": "value", "name": t["days_axis"]},
                    "series": [
                        {
                            "type": "bar",
                            "encode": {
                                "x": t["status_label"],
                                "y": t["lead_label"],
                            },
                        }
                    ],
                },
                height=320,
                alt=t["approval_lead"],
            )
    with col_b:
        with st.container(border=True):
            st.subheader(t["process_health"], divider=False)
            completed = (filtered_df["Status"] == "Completed").mean()
            on_time = (~filtered_df["Overdue"]).mean()
            st.metric(t["completion"], f"{completed:.1%}", border=True)
            st.metric(t["on_track"], f"{on_time:.1%}", border=True)
            st.caption(t["health_note"])

    risks = filtered_df[filtered_df["Status"].isin(["At risk", "On hold"])].sort_values(
        "Amount", ascending=False
    )
    with st.container(border=True):
        st.subheader(t["attention_queue"], divider=False)
        st.dataframe(
            localize_dataframe(
                risks[
                    [
                        "PO number",
                        "Vendor",
                        "Department",
                        "Status",
                        "Amount",
                        "Lead time days",
                    ]
                ].head(12),
                language,
            ),
            hide_index=True,
            height=340,
            alt=t["attention_queue"],
        )

with suppliers_view:
    with st.container(border=True):
        st.subheader(t["scorecard"], divider=False)
        display_suppliers = localize_dataframe(suppliers, language)
        supplier_column_config = {
            "Spend": st.column_config.NumberColumn(
                t["spend"], format=CURRENCY_FORMAT
            ),
            "Savings": st.column_config.NumberColumn(
                t["savings"], format=CURRENCY_FORMAT
            ),
            "Avg_lead_days": st.column_config.NumberColumn(
                t["lead_time"], format="%.1f"
            ),
            "On_time_pct": st.column_config.ProgressColumn(
                t["supplier_ontime"],
                format="%.1f%%",
                min_value=0,
                max_value=100,
            ),
        }
        if language == "ru":
            supplier_column_config = {
                DATA_COLUMN_LABELS_RU.get(column, column): config
                for column, config in supplier_column_config.items()
            }
        st.dataframe(
            display_suppliers,
            hide_index=True,
            column_config=supplier_column_config,
            height=320,
            alt=t["scorecard"],
        )

    supplier = st.selectbox(
        t["inspect_supplier"],
        suppliers["Vendor"],
        key="supplier_detail",
    )
    supplier_df = filtered_df[filtered_df["Vendor"] == supplier]
    col1, col2, col3 = st.columns(3)
    col1.metric(t["supplier_spend"], f"₽{supplier_df['Amount'].sum():,.0f}", border=True)
    col2.metric(
        t["supplier_lead"],
        f"{supplier_df['Lead time days'].mean():.1f} {t['day_unit']}",
        border=True,
    )
    col3.metric(
        t["supplier_savings"],
        f"₽{supplier_df['Savings'].sum():,.0f}",
        border=True,
    )

SQL_PRESETS = {
    "monthly": {
        "title": {
            "ru": "Динамика закупок и изменение к прошлому месяцу",
            "en": "Monthly spend trend and month-over-month change",
        },
        "sql": """
            WITH monthly_spend AS (
                SELECT date_trunc('month', "Created date") AS month,
                       SUM(Amount) AS spend
                FROM filtered_df
                GROUP BY 1
            )
            SELECT strftime(month, '%Y-%m') AS month,
                   ROUND(spend, 0) AS spend_rub,
                   ROUND(
                       100 * (spend / NULLIF(LAG(spend) OVER (ORDER BY month), 0) - 1),
                       1
                   ) AS change_pct
            FROM monthly_spend
            ORDER BY month
        """,
    },
    "suppliers": {
        "title": {
            "ru": "Концентрация закупок по поставщикам",
            "en": "Supplier spend concentration",
        },
        "sql": """
            WITH vendor_spend AS (
                SELECT Vendor, SUM(Amount) AS spend
                FROM filtered_df
                GROUP BY Vendor
            )
            SELECT Vendor,
                   ROUND(spend, 0) AS spend_rub,
                   ROUND(100 * spend / SUM(spend) OVER (), 1) AS spend_share_pct,
                   ROUND(
                       100 * SUM(spend) OVER (
                           ORDER BY spend DESC
                           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                       ) / SUM(spend) OVER (),
                       1
                   ) AS cumulative_share_pct
            FROM vendor_spend
            ORDER BY spend DESC
        """,
    },
    "category_savings": {
        "title": {
            "ru": "Экономия и её доля по категориям",
            "en": "Savings and savings rate by category",
        },
        "sql": """
            SELECT Category,
                   COUNT(DISTINCT "PO number") AS orders,
                   ROUND(SUM(Amount), 0) AS spend_rub,
                   ROUND(SUM(Savings), 0) AS savings_rub,
                   ROUND(100 * SUM(Savings) / NULLIF(SUM(Amount), 0), 2)
                       AS savings_rate_pct
            FROM filtered_df
            GROUP BY Category
            ORDER BY savings_rate_pct DESC
        """,
    },
    "risk": {
        "title": {
            "ru": "Просрочка и сумма заявок под риском",
            "en": "Overdue orders and at-risk spend by department",
        },
        "sql": """
            SELECT Department,
                   COUNT(DISTINCT "PO number") AS orders,
                   COUNT(DISTINCT CASE
                       WHEN Overdue OR Status IN ('At risk', 'On hold')
                       THEN "PO number"
                   END) AS risk_orders,
                   ROUND(SUM(CASE
                       WHEN Overdue OR Status IN ('At risk', 'On hold')
                       THEN Amount ELSE 0
                   END), 0) AS risk_spend_rub,
                   ROUND(100.0 * COUNT(DISTINCT CASE
                       WHEN Overdue OR Status IN ('At risk', 'On hold')
                       THEN "PO number"
                   END) / NULLIF(COUNT(DISTINCT "PO number"), 0), 1)
                       AS risk_order_share_pct
            FROM filtered_df
            GROUP BY Department
            ORDER BY risk_spend_rub DESC
        """,
    },
    "high_value": {
        "title": {
            "ru": "Крупные заявки под риском",
            "en": "Largest high-risk purchase orders",
        },
        "sql": """
            SELECT "PO number", "Created date", Vendor, Department,
                   Category, Status, Amount, "Lead time days", Overdue
            FROM filtered_df
            WHERE Overdue OR Status IN ('At risk', 'On hold')
            ORDER BY Amount DESC
            LIMIT 20
        """,
    },
}


def execute_readonly_query(
    query: str, filtered_data: pd.DataFrame, all_data: pd.DataFrame, language: str
) -> pd.DataFrame:
    messages = COPY[language]
    query = query.strip()
    if not query:
        raise ValueError(messages["sql_empty"])
    if len(query) > 10_000:
        raise ValueError(messages["sql_too_long"])

    connection = duckdb.connect(
        ":memory:",
        config={
            "enable_external_access": False,
            "memory_limit": "256MB",
            "threads": 2,
        },
    )
    try:
        statements = connection.extract_statements(query)
        if len(statements) != 1:
            raise ValueError(messages["sql_single"])
        if statements[0].type != duckdb.StatementType.SELECT:
            raise ValueError(messages["sql_select_only"])

        connection.register("filtered_df", filtered_data)
        connection.register("purchase_orders", all_data)
        return connection.execute(query).df()
    finally:
        connection.close()


def load_sql_preset() -> None:
    selected_preset = st.session_state["sql_preset"]
    st.session_state.pop("sql_preset_warning", None)
    if selected_preset not in SQL_PRESETS:
        matched_preset = next(
            (
                preset_id
                for preset_id, preset in SQL_PRESETS.items()
                if selected_preset in preset["title"].values()
            ),
            None,
        )
        if matched_preset is None:
            matched_preset = "monthly"
            st.session_state["sql_preset_warning"] = True
        selected_preset = matched_preset
        st.session_state["sql_preset"] = selected_preset
    st.session_state["sql_editor"] = SQL_PRESETS[selected_preset]["sql"]


with detail:
    search = st.text_input(
        t["search"],
        key="data_search",
        type="search",
        placeholder=t["search_placeholder"],
    )
    detail_df = filtered_df
    if search:
        needle = search.casefold()
        searchable_columns = ["PO number", "Vendor", "Department", "Category", "Status"]
        dimension_columns = {
            "Department": "departments",
            "Category": "categories",
            "Status": "statuses",
        }
        search_mask = pd.Series(False, index=detail_df.index)
        for column in searchable_columns:
            values = detail_df[column]
            if language == "ru" and column in dimension_columns:
                values = values.map(DIMENSION_LABELS[dimension_columns[column]])
            search_mask |= values.astype(str).str.casefold().str.contains(
                needle, regex=False
            )
        detail_df = detail_df[search_mask]

    st.subheader(t["records"])
    st.dataframe(
        localize_dataframe(detail_df, language),
        hide_index=True,
        height=360,
        column_config={
            ("Сумма, ₽" if language == "ru" else "Amount"): st.column_config.NumberColumn(
                "Сумма, ₽" if language == "ru" else "Amount",
                format=CURRENCY_FORMAT,
            ),
            ("Экономия, ₽" if language == "ru" else "Savings"): st.column_config.NumberColumn(
                "Экономия, ₽" if language == "ru" else "Savings",
                format=CURRENCY_FORMAT,
            ),
        },
        alt=t["records"],
    )

    st.subheader("SQL playground" if language == "en" else "SQL-песочница")
    st.caption(t["sql_help"])
    if "sql_preset" not in st.session_state:
        st.session_state["sql_preset"] = "monthly"
    if "sql_editor" not in st.session_state:
        st.session_state["sql_editor"] = SQL_PRESETS["monthly"]["sql"]

    st.selectbox(
        t["query_presets"],
        list(SQL_PRESETS),
        format_func=lambda key: SQL_PRESETS[key]["title"][language],
        key="sql_preset",
        on_change=load_sql_preset,
    )
    if st.session_state.get("sql_preset_warning"):
        st.warning(t["preset_warning"])
    st.text_area(t["sql_label"], height=230, key="sql_editor")
    if st.button(
        t["run_query"],
        icon=":material/play_arrow:",
        type="primary",
        key="execute_sql",
    ):
        query = st.session_state["sql_editor"]
        st.session_state.pop("sql_result", None)
        st.session_state.pop("sql_error", None)

        try:
            st.session_state["sql_result"] = execute_readonly_query(
                query, filtered_df, po_df, language
            )
        except (duckdb.Error, ValueError) as exc:
            st.session_state["sql_error"] = str(exc)

    if "sql_error" in st.session_state:
        st.error(f"{t['query_error']}: {st.session_state['sql_error']}")
    if "sql_result" in st.session_state:
        result = st.session_state["sql_result"]
        st.subheader(t["query_result"])
        schema_key = "|".join(str(column) for column in result.columns)
        filter_col, sort_col, direction_col = st.columns(
            [2, 1.4, 1], vertical_alignment="bottom"
        )
        with filter_col:
            result_search = st.text_input(
                t["filter_rows"],
                placeholder=t["filter_rows_placeholder"],
                key=f"sql_filter_{schema_key}",
            )
        with sort_col:
            sort_column = st.selectbox(
                t["sort_by"],
                result.columns,
                key=f"sql_sort_{schema_key}",
            )
        with direction_col:
            sort_descending = st.toggle(
                t["sort_descending"],
                key=f"sql_descending_{schema_key}",
            )

        display_result = result
        if result_search:
            search_value = result_search.casefold()
            row_matches = pd.Series(False, index=result.index)
            for column in result.columns:
                row_matches |= (
                    result[column]
                    .astype("string")
                    .str.casefold()
                    .str.contains(search_value, regex=False, na=False)
                )
            display_result = result[row_matches]
        display_result = display_result.sort_values(
            by=sort_column,
            ascending=not sort_descending,
            na_position="last",
        )
        if len(result) > 1000:
            st.caption(
                f"{t['rows']}: {len(result):,}. "
                f"{'Показаны первые 1 000 строк.' if language == 'ru' else 'Showing the first 1,000 rows.'}"
            )
        st.dataframe(
            display_result.head(1000),
            hide_index=True,
            height=360,
            alt=t["query_result"],
        )
