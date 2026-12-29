import pandas as pd
import numpy as np
import networkx as nx
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigsh
from scipy.stats import spearmanr
from pathlib import Path

# ============================================================
# НАСТРОЙКИ
# ============================================================

INPUT_FILE = "soc-sign-bitcoinotc.csv.gz"

WINDOWS = [30, 60, 90, 180]

# Снимки каждые 30 дней, как в предыдущем эксперименте
SNAPSHOT_STEP = 30

OUTPUT_FILE = "spectral_mechanism_metrics.csv"
STABILITY_OUTPUT = "spectral_mechanism_stability.csv"


# ============================================================
# 1. ЗАГРУЗКА ДАННЫХ
# ============================================================

print("=" * 70)
print("ЗАГРУЗКА BITCOIN OTC")
print("=" * 70)

df = pd.read_csv(
    INPUT_FILE,
    header=None,
    names=["SOURCE", "TARGET", "RATING", "TIME"]
)

df["SOURCE"] = df["SOURCE"].astype(int)
df["TARGET"] = df["TARGET"].astype(int)
df["RATING"] = df["RATING"].astype(float)
df["TIME"] = pd.to_datetime(df["TIME"], unit="s")

df = df.sort_values("TIME").reset_index(drop=True)

print(f"Строк: {len(df):,}")
print(f"Узлов: {len(set(df.SOURCE) | set(df.TARGET)):,}")
print(f"Период: {df.TIME.min()} — {df.TIME.max()}")


# ============================================================
# 2. SNAPSHOT-ДАТЫ
# ============================================================

start_date = df["TIME"].min()
end_date = df["TIME"].max()

snapshot_dates = pd.date_range(
    start=start_date,
    end=end_date,
    freq=f"{SNAPSHOT_STEP}D"
)

print(f"Количество snapshot: {len(snapshot_dates)}")


# ============================================================
# 3. ПОСТРОЕНИЕ ГРАФА
# ============================================================
#
# ВАЖНО:
# Для spectral centrality используем ту же логику,
# что и раньше:
#
#   - directed edges объединяются в undirected;
#   - используется abs(RATING);
#   - веса суммируются.
#
# То есть спектральная мера оценивает структурную
# связанность, а не знак доверия.
# ============================================================

def build_graph(snapshot_date, window_days):

    window_start = snapshot_date - pd.Timedelta(days=window_days)

    part = df[
        (df["TIME"] > window_start) &
        (df["TIME"] <= snapshot_date)
    ]

    G = nx.Graph()

    if len(part) == 0:
        return G

    for row in part.itertuples(index=False):

        u = row.SOURCE
        v = row.TARGET
        weight = abs(row.RATING)

        if u == v:
            continue

        if G.has_edge(u, v):
            G[u][v]["weight"] += weight
        else:
            G.add_edge(u, v, weight=weight)

    return G


# ============================================================
# 4. СПЕКТРАЛЬНЫЕ МЕТРИКИ
# ============================================================

def spectral_metrics(G):

    n = G.number_of_nodes()
    m = G.number_of_edges()

    result = {
        "lambda1": np.nan,
        "lambda2": np.nan,
        "spectral_gap": np.nan,
        "spectral_gap_ratio": np.nan,
        "ipr": np.nan,
        "effective_nodes": np.nan,
        "top1_mass": np.nan,
        "top5_mass": np.nan,
        "top10_mass": np.nan,
    }

    if n < 2 or m == 0:
        return result

    nodes = list(G.nodes())
    node_index = {node: i for i, node in enumerate(nodes)}

    rows = []
    cols = []
    data = []

    for u, v, attr in G.edges(data=True):

        i = node_index[u]
        j = node_index[v]

        w = attr["weight"]

        rows.append(i)
        cols.append(j)
        data.append(w)

        rows.append(j)
        cols.append(i)
        data.append(w)

    A = csr_matrix(
        (data, (rows, cols)),
        shape=(n, n)
    )

    # Для n=2 eigsh с k=2 невозможен.
    if n <= 3:
        dense_A = A.toarray()

        eigenvalues, eigenvectors = np.linalg.eigh(dense_A)

        order = np.argsort(eigenvalues)[::-1]

        eigenvalues = eigenvalues[order]
        eigenvectors = eigenvectors[:, order]

        lambda1 = eigenvalues[0]
        lambda2 = eigenvalues[1]

        v = eigenvectors[:, 0]

    else:

        try:
            eigenvalues, eigenvectors = eigsh(
                A,
                k=2,
                which="LA"
            )

            order = np.argsort(eigenvalues)[::-1]

            eigenvalues = eigenvalues[order]
            eigenvectors = eigenvectors[:, order]

            lambda1 = eigenvalues[0]
            lambda2 = eigenvalues[1]

            v = eigenvectors[:, 0]

        except Exception:

            # Запасной вариант для проблемных маленьких графов
            dense_A = A.toarray()

            eigenvalues, eigenvectors = np.linalg.eigh(dense_A)

            order = np.argsort(eigenvalues)[::-1]

            eigenvalues = eigenvalues[order]
            eigenvectors = eigenvectors[:, order]

            lambda1 = eigenvalues[0]
            lambda2 = eigenvalues[1]

            v = eigenvectors[:, 0]

    # Нормируем
    v = np.abs(v)
    norm = np.linalg.norm(v)

    if norm == 0:
        return result

    v = v / norm

    # --------------------------------------------------------
    # IPR
    # --------------------------------------------------------

    ipr = np.sum(v ** 4)

    effective_nodes = 1.0 / ipr

    # --------------------------------------------------------
    # Масса главного собственного вектора
    # --------------------------------------------------------

    mass = v ** 2

    sorted_mass = np.sort(mass)[::-1]

    top1_n = max(1, int(np.ceil(0.01 * n)))
    top5_n = max(1, int(np.ceil(0.05 * n)))
    top10_n = max(1, int(np.ceil(0.10 * n)))

    top1_mass = np.sum(sorted_mass[:top1_n])
    top5_mass = np.sum(sorted_mass[:top5_n])
    top10_mass = np.sum(sorted_mass[:top10_n])

    # --------------------------------------------------------
    # Spectral gap
    # --------------------------------------------------------

    spectral_gap = lambda1 - lambda2

    if lambda1 != 0:
        spectral_gap_ratio = spectral_gap / lambda1
    else:
        spectral_gap_ratio = np.nan

    result.update({
        "lambda1": lambda1,
        "lambda2": lambda2,
        "spectral_gap": spectral_gap,
        "spectral_gap_ratio": spectral_gap_ratio,
        "ipr": ipr,
        "effective_nodes": effective_nodes,
        "top1_mass": top1_mass,
        "top5_mass": top5_mass,
        "top10_mass": top10_mass,
    })

    return result


# ============================================================
# 5. СТРУКТУРНЫЕ МЕТРИКИ
# ============================================================

def structural_metrics(G):

    n = G.number_of_nodes()
    m = G.number_of_edges()

    if n > 1:
        density = nx.density(G)
    else:
        density = 0

    if n > 0:

        components = list(nx.connected_components(G))

        n_components = len(components)

        largest_component = max(
            (len(c) for c in components),
            default=0
        )

        giant_fraction = (
            largest_component / n
            if n > 0 else np.nan
        )

    else:

        n_components = 0
        largest_component = 0
        giant_fraction = np.nan

    # --------------------------------------------------------
    # Strength distribution
    # --------------------------------------------------------

    strengths = []

    for node in G.nodes():
        strength = sum(
            abs(attr["weight"])
            for _, _, attr
            in G.edges(node, data=True)
        )

        strengths.append(strength)

    if strengths:

        strengths = np.asarray(strengths)

        mean_strength = np.mean(strengths)
        median_strength = np.median(strengths)
        std_strength = np.std(strengths)

        # Gini
        sorted_strength = np.sort(strengths)

        if np.sum(sorted_strength) > 0:

            index = np.arange(1, len(sorted_strength) + 1)

            gini = (
                2 * np.sum(index * sorted_strength)
                / (len(sorted_strength) * np.sum(sorted_strength))
                - (len(sorted_strength) + 1)
                / len(sorted_strength)
            )

        else:
            gini = np.nan

    else:

        mean_strength = np.nan
        median_strength = np.nan
        std_strength = np.nan
        gini = np.nan

    return {
        "n_nodes": n,
        "n_edges": m,
        "density": density,
        "n_components": n_components,
        "largest_component": largest_component,
        "giant_fraction": giant_fraction,
        "mean_strength": mean_strength,
        "median_strength": median_strength,
        "std_strength": std_strength,
        "strength_gini": gini,
    }


# ============================================================
# 6. РАСЧЁТ ВСЕХ SNAPSHOT
# ============================================================

print()
print("=" * 70)
print("РАСЧЁТ СТРУКТУРНЫХ И СПЕКТРАЛЬНЫХ МЕТРИК")
print("=" * 70)

all_results = []

for window_days in WINDOWS:

    print()
    print(f"WINDOW = {window_days} DAYS")

    for snapshot_idx, snapshot_date in enumerate(snapshot_dates):

        G = build_graph(
            snapshot_date,
            window_days
        )

        structural = structural_metrics(G)
        spectral = spectral_metrics(G)

        result = {
            "window_days": window_days,
            "snapshot": snapshot_date,
            "snapshot_idx": snapshot_idx,
        }

        result.update(structural)
        result.update(spectral)

        all_results.append(result)

        if (snapshot_idx + 1) % 10 == 0:
            print(
                f"  snapshot {snapshot_idx + 1}/{len(snapshot_dates)} "
                f"| nodes={G.number_of_nodes()} "
                f"| edges={G.number_of_edges()}"
            )


metrics_df = pd.DataFrame(all_results)

metrics_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print()
print("=" * 70)
print("МЕТРИКИ СОХРАНЕНЫ")
print("=" * 70)

print(OUTPUT_FILE)

print()
print(metrics_df.head())


# ============================================================
# 7. СВОДКА ПО WINDOW
# ============================================================

print()
print("=" * 70)
print("СВОДКА ПО ВРЕМЕННЫМ ОКНАМ")
print("=" * 70)

summary_columns = [
    "n_nodes",
    "n_edges",
    "density",
    "giant_fraction",
    "lambda1",
    "lambda2",
    "spectral_gap",
    "spectral_gap_ratio",
    "ipr",
    "effective_nodes",
    "top1_mass",
    "top5_mass",
    "top10_mass",
    "strength_gini",
]

summary = (
    metrics_df
    .groupby("window_days")[summary_columns]
    .agg(["mean", "median", "std"])
)

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

print(summary)


# ============================================================
# 8. СВЯЗЬ МЕХАНИЗМА С ВРЕМЕННОЙ УСТОЙЧИВОСТЬЮ
# ============================================================
#
# Здесь используем последовательные snapshot.
#
# Для каждого window:
#   snapshot t     -> snapshot t+1
#
# считаем:
#   - Spearman между spectral rankings;
#   - Jaccard top-20;
#
# а также изменения структурных показателей.
# ============================================================

print()
print("=" * 70)
print("АНАЛИЗ МЕХАНИЗМА")
print("=" * 70)


def get_spectral_ranking(G):

    n = G.number_of_nodes()

    if n < 2 or G.number_of_edges() == 0:
        return {}

    nodes = list(G.nodes())
    node_index = {node: i for i, node in enumerate(nodes)}

    rows = []
    cols = []
    data = []

    for u, v, attr in G.edges(data=True):

        i = node_index[u]
        j = node_index[v]

        w = attr["weight"]

        rows.extend([i, j])
        cols.extend([j, i])
        data.extend([w, w])

    A = csr_matrix(
        (data, (rows, cols)),
        shape=(n, n)
    )

    try:

        if n <= 3:

            eigenvalues, eigenvectors = np.linalg.eigh(
                A.toarray()
            )

            idx = np.argmax(eigenvalues)
            v = eigenvectors[:, idx]

        else:

            eigenvalues, eigenvectors = eigsh(
                A,
                k=1,
                which="LA"
            )

            v = eigenvectors[:, 0]

    except Exception:

        eigenvalues, eigenvectors = np.linalg.eigh(
            A.toarray()
        )

        idx = np.argmax(eigenvalues)
        v = eigenvectors[:, idx]

    v = np.abs(v)

    return {
        node: v[i]
        for i, node in enumerate(nodes)
    }


mechanism_rows = []

for window_days in WINDOWS:

    print(f"Window {window_days}")

    graphs = []

    for snapshot_date in snapshot_dates:

        G = build_graph(
            snapshot_date,
            window_days
        )

        graphs.append(G)

    for i in range(len(graphs) - 1):

        G1 = graphs[i]
        G2 = graphs[i + 1]

        common_nodes = set(G1.nodes()) & set(G2.nodes())

        if len(common_nodes) < 10:
            continue

        ranking1 = get_spectral_ranking(G1)
        ranking2 = get_spectral_ranking(G2)

        common = list(common_nodes)

        x = np.array([
            ranking1[node]
            for node in common
        ])

        y = np.array([
            ranking2[node]
            for node in common
        ])

        if np.std(x) == 0 or np.std(y) == 0:
            continue

        spearman = spearmanr(x, y).statistic

        # ----------------------------------------------------
        # Top-20 Jaccard
        # ----------------------------------------------------

        top_k = min(20, len(common))

        top1 = sorted(
            common,
            key=lambda node: ranking1[node],
            reverse=True
        )[:top_k]

        top2 = sorted(
            common,
            key=lambda node: ranking2[node],
            reverse=True
        )[:top_k]

        top1 = set(top1)
        top2 = set(top2)

        union = top1 | top2
        intersection = top1 & top2

        jaccard = (
            len(intersection) / len(union)
            if len(union) > 0 else np.nan
        )

        # ----------------------------------------------------
        # Метрики графов
        # ----------------------------------------------------

        m1 = metrics_df[
            (metrics_df["window_days"] == window_days) &
            (metrics_df["snapshot_idx"] == i)
        ]

        m2 = metrics_df[
            (metrics_df["window_days"] == window_days) &
            (metrics_df["snapshot_idx"] == i + 1)
        ]

        if len(m1) == 0 or len(m2) == 0:
            continue

        m1 = m1.iloc[0]
        m2 = m2.iloc[0]

        row = {
            "window_days": window_days,
            "snapshot_idx": i,
            "snapshot": m1["snapshot"],
            "common_nodes": len(common_nodes),

            "spectral_spearman": spearman,
            "spectral_jaccard_top20": jaccard,
        }

        # Значение в первом snapshot
        for col in summary_columns:

            row[f"{col}_t"] = m1[col]

        # Значение во втором snapshot
        for col in summary_columns:

            row[f"{col}_t1"] = m2[col]

        # Абсолютное изменение
        for col in summary_columns:

            row[f"delta_{col}"] = (
                abs(m2[col] - m1[col])
            )

        mechanism_rows.append(row)


mechanism_df = pd.DataFrame(mechanism_rows)

mechanism_df.to_csv(
    STABILITY_OUTPUT,
    index=False
)

print()
print("=" * 70)
print("АНАЛИЗ МЕХАНИЗМА СОХРАНЁН")
print("=" * 70)

print(STABILITY_OUTPUT)


# ============================================================
# 9. КОРРЕЛЯЦИИ
# ============================================================

print()
print("=" * 70)
print("КОРРЕЛЯЦИИ С УСТОЙЧИВОСТЬЮ SPECTRAL RANKING")
print("=" * 70)

mechanism_columns = [
    "lambda1_t",
    "lambda2_t",
    "spectral_gap_t",
    "spectral_gap_ratio_t",
    "ipr_t",
    "effective_nodes_t",
    "top1_mass_t",
    "top5_mass_t",
    "top10_mass_t",

    "n_nodes_t",
    "n_edges_t",
    "density_t",
    "giant_fraction_t",
    "strength_gini_t",

    "delta_lambda1",
    "delta_spectral_gap",
    "delta_spectral_gap_ratio",
    "delta_ipr",
    "delta_effective_nodes",
    "delta_top1_mass",
    "delta_top5_mass",
    "delta_top10_mass",

    "delta_n_nodes",
    "delta_n_edges",
    "delta_density",
    "delta_giant_fraction",
    "delta_strength_gini",
]

correlation_rows = []

for window_days in WINDOWS:

    subset = mechanism_df[
        mechanism_df["window_days"] == window_days
    ].copy()

    for variable in mechanism_columns:

        temp = subset[
            [variable, "spectral_spearman"]
        ].dropna()

        if len(temp) < 5:
            continue

        rho, p = spearmanr(
            temp[variable],
            temp["spectral_spearman"]
        )

        correlation_rows.append({
            "window_days": window_days,
            "variable": variable,
            "rho": rho,
            "p_value": p,
            "n": len(temp),
        })


correlations = pd.DataFrame(
    correlation_rows
)

correlations = correlations.sort_values(
    ["window_days", "rho"],
    ascending=[True, False]
)

print(correlations.to_string(index=False))


# ============================================================
# 10. ОСНОВНЫЕ КОРРЕЛЯЦИИ ПО ВСЕМ ОКНАМ
# ============================================================

print()
print("=" * 70)
print("ОБЩАЯ КАРТИНА")
print("=" * 70)

overall_rows = []

for variable in mechanism_columns:

    temp = mechanism_df[
        [variable, "spectral_spearman"]
    ].dropna()

    if len(temp) < 10:
        continue

    rho, p = spearmanr(
        temp[variable],
        temp["spectral_spearman"]
    )

    overall_rows.append({
        "variable": variable,
        "rho": rho,
        "p_value": p,
        "n": len(temp),
    })

overall = pd.DataFrame(
    overall_rows
).sort_values(
    "rho",
    ascending=False
)

print(overall.to_string(index=False))


# ============================================================
# 11. ФИНАЛЬНАЯ СВОДКА
# ============================================================

print()
print("=" * 70)
print("ФИНАЛЬНАЯ СВОДКА ПО WINDOW")
print("=" * 70)

final_summary = (
    mechanism_df
    .groupby("window_days")
    [
        [
            "spectral_spearman",
            "spectral_jaccard_top20",
            "ipr_t",
            "effective_nodes_t",
            "spectral_gap_ratio_t",
            "giant_fraction_t",
            "density_t",
            "delta_ipr",
            "delta_spectral_gap_ratio",
        ]
    ]
    .mean()
)

print(final_summary)

print()
print("=" * 70)
print("ГОТОВО")
print("=" * 70)

print(f"1. {OUTPUT_FILE}")
print(f"2. {STABILITY_OUTPUT}")