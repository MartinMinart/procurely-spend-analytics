# Словарь данных и аналитические SQL-запросы

## Источник и ограничения

`generate_purchase_orders()` формирует синтетический набор из 1 200 строк с фиксированным seed. Период дат создания: 1 января — 31 декабря 2025 года. Денежная валюта в демонстрации — российский рубль.

Все значения придуманы для портфолио. Они не являются данными реальных компаний, реальными закупками или фактическими SLA. У каждого фиктивного поставщика задана основная категория закупок; сроки, суммы, экономия и статусы случайно моделируются в заданных диапазонах.

## Поля таблицы

| Поле в SQL | Тип | Значение |
|---|---|---|
| `PO number` | Строка | Уникальный идентификатор заявки вида `PO-2025-01001`. |
| `Created date` | Дата/время | Дата создания заявки в 2025 году. |
| `Vendor` | Строка | Фиктивный поставщик. |
| `Department` | Строка | Подразделение-заказчик: IT, Marketing, Operations, HR, Finance или Facilities. |
| `Category` | Строка | Основная категория закупки поставщика. |
| `Status` | Строка | `Completed`, `Approved`, `In approval`, `At risk` или `On hold`. |
| `Amount` | Число | Сумма закупки в рублях. Генерируется в диапазоне от 25 000 до 1 200 000 ₽. |
| `Lead time days` | Целое | Смоделированный срок закупки в днях. |
| `Baseline lead days` | Целое | Модельный базовый срок для расчёта признака просрочки. |
| `Savings %` | Число | Смоделированный процент экономии. |
| `Vendor tier` | Строка | Условный уровень поставщика A, B или C. |
| `Savings` | Число | Производная метрика: `Amount × Savings % / 100`, рубли. |
| `Overdue` | Boolean | Модельный признак просрочки: заявка в подходящем статусе и срок превышает 90% базового срока. |

Названия полей в данных намеренно оставлены на английском: это стабильная схема для SQL. Табличные подписи в приложении переводятся в соответствии с выбранным языком интерфейса.

## Таблицы SQL-песочницы

- `filtered_df` — данные после применения фильтров на панели слева.
- `purchase_orders` — полный синтетический набор без фильтров интерфейса.

Имена столбцов в SQL чувствительны к пробелам: заключайте их в двойные кавычки, например `"PO number"` или `"Created date"`.

## Пять запросов для поиска инсайтов

### 1. Динамика расходов и изменение к прошлому месяцу

Помогает находить месяцы с ускорением/снижением расходов. Для первого месяца сравнение с предыдущим будет `NULL`.

```sql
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
ORDER BY month;
```

### 2. Концентрация закупок по поставщикам

Показывает долю каждого поставщика и накопительную долю. Высокая доля у нескольких поставщиков — повод проверить зависимость и непрерывность поставок.

```sql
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
ORDER BY spend DESC;
```

### 3. Экономия и её доля по категориям

Сравнивает сумму закупок, расчётную экономию и её долю. Используйте показатель для приоритизации категорий для переговоров; в демо экономия синтетическая.

```sql
SELECT Category,
       COUNT(DISTINCT "PO number") AS orders,
       ROUND(SUM(Amount), 0) AS spend_rub,
       ROUND(SUM(Savings), 0) AS savings_rub,
       ROUND(100 * SUM(Savings) / NULLIF(SUM(Amount), 0), 2)
           AS savings_rate_pct
FROM filtered_df
GROUP BY Category
ORDER BY savings_rate_pct DESC;
```

### 4. Просрочка и сумма заявок под риском по подразделениям

Помогает сравнить подразделения не только по количеству проблемных заявок, но и по финансовому объёму риска.

```sql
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
ORDER BY risk_spend_rub DESC;
```

### 5. Крупнейшие заявки, требующие внимания

Даёт закупщику рабочий список для приоритизации: крупные заявки в статусе риска/приостановки или с модельной просрочкой.

```sql
SELECT "PO number", "Created date", Vendor, Department,
       Category, Status, Amount, "Lead time days", Overdue
FROM filtered_df
WHERE Overdue OR Status IN ('At risk', 'On hold')
ORDER BY Amount DESC
LIMIT 20;
```

## Примечание по интерпретации

Запросы демонстрируют аналитические техники DuckDB: CTE, оконные функции `LAG` и `SUM() OVER`, условную агрегацию и доли. Полученные результаты — иллюстрация на искусственных данных; для бизнес-выводов нужны реальные данные, согласованные определения просрочки и экономии, а также проверка качества источника.
