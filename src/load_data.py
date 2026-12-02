"""Модуль загрузки данных о продажах супермаркета из CSV-файла."""

import csv
from pathlib import Path


def load_sales_data(filepath: str | Path) -> list[dict]:
    """Читает CSV-файл и возвращает список словарей с приведёнными типами.

    Args:
        filepath: Путь к исходному CSV-файлу.

    Returns:
        Список записей (строк таблицы) в виде словарей.
    """
    rows: list[dict] = []
    path = Path(filepath)

    with path.open(mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for raw in reader:
            rows.append(
                {
                    "invoice_id": raw["Invoice ID"],
                    "branch": raw["Branch"],
                    "city": raw["City"],
                    "customer_type": raw["Customer type"],
                    "gender": raw["Gender"],
                    "product_line": raw["Product line"],
                    "unit_price": float(raw["Unit price"]),
                    "quantity": int(raw["Quantity"]),
                    "tax": float(raw["Tax 5%"]),
                    "total": float(raw["Total"]),
                    "date": raw["Date"],
                    "time": raw["Time"],
                    "payment": raw["Payment"],
                    "rating": float(raw["Rating"]),
                }
            )

    return rows


if __name__ == "__main__":
    default_path = Path(__file__).resolve().parent.parent / "data" / "source.csv"
    data = load_sales_data(default_path)
    print(f"Загружено строк: {len(data)}")
    if data:
        print("Пример первой записи:", data[0])
