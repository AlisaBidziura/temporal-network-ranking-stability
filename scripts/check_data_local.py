
from pathlib import Path
import pandas as pd
import numpy as np

path = Path(r"/soc-sign-bitcoinotc.csv.gz")

if not path.exists():
    raise FileNotFoundError(f"Файл не найден: {path}")

df = pd.read_csv(
    path,
    compression="gzip",
    header=None,
    names=["source", "target", "rating", "timestamp"]
)

df["date"] = pd.to_datetime(df["timestamp"], unit="s", utc=True)

print("=== РАЗМЕР И СТРУКТУРА ===")
print("Строк:", len(df))
print("Столбцы:", df.columns.tolist())
print("Пропуски:\n", df.isna().sum())
print("Уникальных узлов:", len(set(df["source"]) | set(df["target"])))
print("Уникальных направленных пар:", df[["source", "target"]].drop_duplicates().shape[0])

print("\n=== ВРЕМЕННОЙ ДИАПАЗОН ===")
print("Начало:", df["date"].min())
print("Конец:", df["date"].max())
print("Уникальных дней:", df["date"].dt.date.nunique())
print("Записей по годам:\n", df.groupby(df["date"].dt.year).size())

print("\n=== ОЦЕНКИ ===")
print("Минимум:", df["rating"].min())
print("Максимум:", df["rating"].max())
print("Средняя оценка:", round(df["rating"].mean(), 3))
print("Отрицательные:", int((df["rating"] < 0).sum()))
print("Нулевые:", int((df["rating"] == 0).sum()))
print("Положительные:", int((df["rating"] > 0).sum()))

print("\n=== ПРОВЕРКИ КАЧЕСТВА ===")
print("Оценки вне диапазона [-10, 10]:",
      int((~df["rating"].between(-10, 10)).sum()))
print("Повторяющиеся полностью идентичные строки:",
      int(df.duplicated().sum()))
print("Петли (источник = получатель):",
      int((df["source"] == df["target"]).sum()))

print("\n=== ПЕРВЫЕ 5 ЗАПИСЕЙ ===")
print(df.head().to_string(index=False))

print("\n=== ПРОВЕРКА ПОРЯДКА ВРЕМЕНИ ===")
print("Время отсортировано:",
      bool(df["timestamp"].is_monotonic_increasing))
