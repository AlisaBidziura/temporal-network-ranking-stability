import pandas as pd
import numpy as np
from scipy.stats import spearmanr
import statsmodels.formula.api as smf
from pathlib import Path

import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)

# 1. Загрузка

df = pd.read_csv("results/common_nodes_stability.csv")

print("Исходные столбцы:")
print(df.columns.tolist())

# Год извлекаем из даты snapshot
df["snapshot"] = pd.to_datetime(df["snapshot"])
df["year"] = df["snapshot"].dt.year

# 2016 исключаем:
# там для каждого окна только одно сравнение,
# поэтому годовые средние статистически ненадёжны
df = df[df["year"] < 2016].copy()

print("\nСтрок после фильтрации:", len(df))
print("Годы:", sorted(df["year"].unique()))
print("Методы:", df["method"].unique())
print("Окна:", sorted(df["window_days"].unique()))

# 2. Partial Spearman correlation

def partial_spearman(df, x, y, control):

    tmp = df[[x, y, control]].dropna().copy()

    rx = tmp[x].rank()
    ry = tmp[y].rank()
    rz = tmp[control].rank()

    X = np.column_stack([
        np.ones(len(rz)),
        rz
    ])

    beta_x = np.linalg.lstsq(X, rx, rcond=None)[0]
    beta_y = np.linalg.lstsq(X, ry, rcond=None)[0]

    resid_x = rx - X @ beta_x
    resid_y = ry - X @ beta_y

    rho, p = spearmanr(resid_x, resid_y)

    return rho, p


print("\n" + "=" * 70)
print("PARTIAL SPEARMAN: WINDOW -> STABILITY | COMMON NODES")
print("=" * 70)

results = []

for method in sorted(df["method"].unique()):

    sub = df[df["method"] == method]

    for metric in ["jaccard_top_k", "spearman"]:

        rho_raw, p_raw = spearmanr(
            sub["window_days"],
            sub[metric]
        )

        rho_partial, p_partial = partial_spearman(
            sub,
            "window_days",
            metric,
            "common_nodes"
        )

        results.append({
            "method": method,
            "metric": metric,
            "raw_rho": rho_raw,
            "raw_p": p_raw,
            "partial_rho": rho_partial,
            "partial_p": p_partial
        })

        print(
            f"{method:15s} | {metric:15s} | "
            f"raw rho={rho_raw: .3f} | "
            f"partial rho={rho_partial: .3f} | "
            f"p={p_partial:.4g}"
        )

partial_results = pd.DataFrame(results)

# 3. Регрессия

print("\n" + "=" * 70)
print("REGRESSION: STABILITY ~ WINDOW + COMMON NODES + YEAR")
print("=" * 70)

regression_results = []

for method in sorted(df["method"].unique()):

    sub = df[df["method"] == method].copy()

    for metric in ["jaccard_top_k", "spearman"]:

        model = smf.ols(
            f"{metric} ~ window_days + common_nodes + C(year)",
            data=sub
        ).fit()

        print(f"\n--- {method} / {metric} ---")

        print(
            f"window coefficient = "
            f"{model.params.get('window_days', np.nan):.6f}"
        )

        print(
            f"window p-value    = "
            f"{model.pvalues.get('window_days', np.nan):.6g}"
        )

        print(
            f"common_nodes coefficient = "
            f"{model.params.get('common_nodes', np.nan):.6f}"
        )

        print(
            f"common_nodes p-value = "
            f"{model.pvalues.get('common_nodes', np.nan):.6g}"
        )

        print(f"R² = {model.rsquared:.4f}")
        print(f"Adjusted R² = {model.rsquared_adj:.4f}")

        regression_results.append({
            "method": method,
            "metric": metric,
            "window_coef": model.params.get(
                "window_days", np.nan
            ),
            "window_p": model.pvalues.get(
                "window_days", np.nan
            ),
            "common_nodes_coef": model.params.get(
                "common_nodes", np.nan
            ),
            "common_nodes_p": model.pvalues.get(
                "common_nodes", np.nan
            ),
            "R2": model.rsquared,
            "adj_R2": model.rsquared_adj
        })

regression_results = pd.DataFrame(regression_results)

# 4. Насколько window и common_nodes связаны?

print("\n" + "=" * 70)
print("CORRELATION: WINDOW vs COMMON NODES")
print("=" * 70)

for method in sorted(df["method"].unique()):

    sub = df[df["method"] == method]

    rho, p = spearmanr(
        sub["window_days"],
        sub["common_nodes"]
    )

    print(
        f"{method:15s}: "
        f"rho={rho:.4f}, p={p:.4g}"
    )

# 5. Сохранение

partial_results.to_csv(
    "results/partial_spearman_common_nodes.csv",
    index=False
)

regression_results.to_csv(
    "results/regression_common_nodes_control.csv",
    index=False
)

print("\nГотово.")
print("Созданы:")
print("  results/partial_spearman_common_nodes.csv")
print("  results/regression_common_nodes_control.csv")
