# Анализ продаж супермаркета (Supermarket Sales)

## Автор
- `[Укажите ваше имя и фамилию]`

## Датасет
- **Источник:** Kaggle — *Supermarket Sales* (`data/source.csv`, 1000 строк, 17 столбцов).
- **Период данных:** январь — март 2019 года.
- **Основные поля:** `Invoice ID`, `City`, `Product line`, `Unit price`, `Quantity`, `Tax 5%`, `Total`, `Date`, `Rating`.

## Исследовательский вопрос
> Какие товарные категории, города и месяцы приносят наибольшую выручку, и какова средняя чистая выручка одного чека (`Unit price × Quantity`)?

## Структура проекта
```text
supermarket-sales-analysis/
├── README.md
├── report.md
├── data/
│   └── source.csv
├── src/
│   ├── load_data.py
│   └── analysis.py
├── results/
│   └── answers.txt
├── charts/
│   ├── by_month.png
│   ├── by_category.png
│   ├── revenue_hist.png
│   └── price_vs_total.png
└── dashboard/
    ├── LINK.txt
    └── dashboard.png  (добавляется после сборки дашборда в DataLens)
```

## Как запустить программу
1. Убедитесь, что установлен Python 3.10+ и библиотеки `numpy`, `matplotlib`:
   ```bash
   pip install numpy matplotlib
   ```
2. Запустите анализ из корня проекта:
   ```bash
   python src/analysis.py
   ```
3. Скрипт выведет результаты и блок NumPy в консоль, обновит [results/answers.txt](results/answers.txt) и сохранит 4 графика в папку `charts/`.

## Дашборд в Yandex DataLens
- Публичная ссылка на дашборд хранится в [dashboard/LINK.txt](dashboard/LINK.txt) (необходимо заменить шаблонную ссылку после публикации).
- Скриншот готового дашборда сохраняется в `dashboard/dashboard.png`.
