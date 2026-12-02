"""Основной скрипт анализа продаж супермаркета: расчёты, NumPy и графики Matplotlib."""

from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# Позволяет запускать скрипт как из корня проекта (`python src/analysis.py`),
# так и из папки `src/` (`python analysis.py`).
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from load_data import load_sales_data


MONTH_NAMES_RU = {
    1: "Январь",
    2: "Февраль",
    3: "Март",
    4: "Апрель",
    5: "Май",
    6: "Июнь",
    7: "Июль",
    8: "Август",
    9: "Сентябрь",
    10: "Октябрь",
    11: "Ноябрь",
    12: "Декабрь",
}


def count_rows(rows: list[dict]) -> int:
    """Возвращает количество прочитанных строк."""
    return len(rows)


def sum_column(rows: list[dict], key: str) -> float:
    """Считает сумму значений указанного числового столбца."""
    return sum(row[key] for row in rows)


def average_column(rows: list[dict], key: str) -> float:
    """Считает среднее значение указанного числового столбца."""
    if not rows:
        return 0.0
    return sum_column(rows, key) / len(rows)


def group_sum_by_key(rows: list[dict], group_key: str, value_key: str) -> dict[str, float]:
    """Группирует строки по заданному ключу и суммирует значения."""
    totals: dict[str, float] = {}
    for row in rows:
        group = row[group_key]
        totals[group] = totals.get(group, 0.0) + row[value_key]
    return totals


def find_max_category(totals: dict[str, float]) -> tuple[str, float]:
    """Находит категорию с наибольшим значением суммы."""
    best_name = max(totals, key=lambda name: totals[name])
    return best_name, totals[best_name]


def extract_month(date_str: str) -> int:
    """Извлекает номер месяца из даты формата M/D/YYYY."""
    month_part = date_str.split("/")[0]
    return int(month_part)


def sum_by_month(rows: list[dict], value_key: str) -> dict[int, float]:
    """Суммирует значения по номеру месяца."""
    monthly: dict[int, float] = {}
    for row in rows:
        month = extract_month(row["date"])
        monthly[month] = monthly.get(month, 0.0) + row[value_key]
    return dict(sorted(monthly.items()))


def compute_net_revenues(rows: list[dict]) -> list[float]:
    """Вычисляет чистую выручку без налога (unit_price * quantity) для каждой строки."""
    return [row["unit_price"] * row["quantity"] for row in rows]


def run_numpy_analysis(rows: list[dict], net_revenues: list[float]) -> dict:
    """Выполняет расчёты с массивами NumPy по данным из CSV."""
    values = np.array(net_revenues, dtype=float)
    mean_val = float(values.mean())
    max_val = float(values.max())
    above_average = values[values > mean_val]

    table = np.array(
        [[row["unit_price"], row["quantity"]] for row in rows],
        dtype=float,
    )

    print("\n--- NumPy анализ ---")
    print("values.shape:", values.shape)
    print(f"values.mean(): {mean_val:.2f}, values.max(): {max_val:.2f}")
    print("Количество чеков выше среднего:", len(above_average))
    print("table.shape (unit_price, quantity):", table.shape)
    print("Первые 3 строки и 2 столбца table[:3, :2]:")
    print(table[:3, :2])

    return {
        "shape": values.shape,
        "mean": mean_val,
        "max": max_val,
        "above_average_count": len(above_average),
        "table_shape": table.shape,
        "table_head": table[:3, :2],
    }


def build_charts(
    rows: list[dict],
    monthly_totals: dict[int, float],
    category_totals: dict[str, float],
    net_revenues: list[float],
    charts_dir: Path,
) -> None:
    """Строит 4 графика Matplotlib и сохраняет их в папку charts/."""
    charts_dir.mkdir(parents=True, exist_ok=True)

    # 1. Линейный график: выручка по месяцам
    months = [MONTH_NAMES_RU.get(m, str(m)) for m in monthly_totals]
    month_values = list(monthly_totals.values())
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(months, month_values, marker="o", linewidth=2, color="#1f77b4")
    ax.set_title("Общая выручка с налогом по месяцам (2019)")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Выручка, USD")
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.savefig(charts_dir / "by_month.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 2. Столбчатая диаграмма: выручка по категориям (ось Y начинается с нуля)
    sorted_cats = sorted(category_totals.items(), key=lambda item: item[1], reverse=True)
    cat_names = [item[0] for item in sorted_cats]
    cat_values = [item[1] for item in sorted_cats]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(cat_names, cat_values, color="#2ca02c")
    ax.set_ylim(bottom=0)
    ax.set_title("Выручка по категориям товаров")
    ax.set_xlabel("Категория (Product line)")
    ax.set_ylabel("Выручка, USD")
    plt.xticks(rotation=20, ha="right")
    fig.savefig(charts_dir / "by_category.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. Гистограмма: распределение чистой выручки по чекам
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(net_revenues, bins=20, color="#ff7f0e", edgecolor="black", alpha=0.85)
    ax.set_title("Распределение чистой выручки по чекам")
    ax.set_xlabel("Чистая выручка (Unit price × Quantity), USD")
    ax.set_ylabel("Количество покупок")
    fig.savefig(charts_dir / "revenue_hist.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 4. Точечный график (scatter): цена за единицу и итоговая сумма чека
    unit_prices = [row["unit_price"] for row in rows]
    totals = [row["total"] for row in rows]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(unit_prices, totals, alpha=0.6, color="#9467bd", edgecolors="none")
    ax.set_title("Зависимость суммы чека от цены за единицу товара")
    ax.set_xlabel("Цена за единицу (Unit price), USD")
    ax.set_ylabel("Сумма чека с налогом (Total), USD")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.savefig(charts_dir / "price_vs_total.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def format_answers(
    total_rows: int,
    total_revenue: float,
    best_category: str,
    best_category_val: float,
    monthly_totals: dict[int, float],
    city_totals: dict[str, float],
    avg_net_revenue: float,
) -> str:
    """Формирует текстовый отчёт для вывода в консоль и сохранения в answers.txt."""
    lines = [
        f"Строк в файле: {total_rows}",
        f"Общая выручка (Total): {total_revenue:,.2f} USD",
        f"Самая доходная категория: {best_category} ({best_category_val:,.2f} USD)",
        "Выручка по месяцам:",
    ]
    for month_num, val in monthly_totals.items():
        month_name = MONTH_NAMES_RU.get(month_num, str(month_num))
        lines.append(f"  - {month_name}: {val:,.2f} USD")

    lines.append(
        f"Сравнение городов (Yangon vs Naypyitaw): "
        f"Yangon — {city_totals.get('Yangon', 0.0):,.2f} USD, "
        f"Naypyitaw — {city_totals.get('Naypyitaw', 0.0):,.2f} USD "
        f"(Mandalay — {city_totals.get('Mandalay', 0.0):,.2f} USD)"
    )
    lines.append(
        f"Средняя чистая выручка (Unit price * Quantity): {avg_net_revenue:,.2f} USD"
    )
    return "\n".join(lines)


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    data_path = project_root / "data" / "source.csv"
    results_path = project_root / "results" / "answers.txt"
    charts_dir = project_root / "charts"

    rows = load_sales_data(data_path)

    total_rows = count_rows(rows)
    total_revenue = sum_column(rows, "total")
    category_totals = group_sum_by_key(rows, "product_line", "total")
    best_category, best_category_val = find_max_category(category_totals)
    monthly_totals = sum_by_month(rows, "total")
    city_totals = group_sum_by_key(rows, "city", "total")

    net_revenues = compute_net_revenues(rows)
    avg_net_revenue = sum(net_revenues) / len(net_revenues) if net_revenues else 0.0

    answers_text = format_answers(
        total_rows=total_rows,
        total_revenue=total_revenue,
        best_category=best_category,
        best_category_val=best_category_val,
        monthly_totals=monthly_totals,
        city_totals=city_totals,
        avg_net_revenue=avg_net_revenue,
    )

    print("--- Основные результаты ---")
    print(answers_text)

    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text(answers_text + "\n", encoding="utf-8")

    run_numpy_analysis(rows, net_revenues)
    build_charts(rows, monthly_totals, category_totals, net_revenues, charts_dir)
    print(f"\nРезультаты сохранены в {results_path}")
    print(f"Графики сохранены в {charts_dir}")


if __name__ == "__main__":
    main()
