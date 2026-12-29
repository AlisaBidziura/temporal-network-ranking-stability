import pandas as pd
import numpy as np
import networkx as nx
from scipy.stats import spearmanr, wilcoxon
from pathlib import Path

import os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent)

INPUT_FILE = "data/soc-sign-bitcoinotc.csv.gz"

WINDOWS = [30, 60, 90, 180]

# Берём 20 наиболее важных узлов
TOP_K = 20

# Количество случайных matched-node выборок
N_ITER = 500

# Чтобы результаты можно было воспроизвести
RANDOM_SEED = 42

# Снимки каждые 30 дней
SNAPSHOT_STEP = 30

# 2016 пока не используем в статистическом сравнении
MAX_YEAR = 2015

# 1. ЗАГРУЗКА

print("=" * 70)
print("ЗАГРУЗКА BITCOIN OTC")
print("=" * 70)

df = pd.read_csv(
    INPUT_FILE,
    header=None,
    names=["SOURCE", "TARGET", "RATING", "TIME"]
)

print("Колонки:", df.columns.tolist())
print("Строк:", len(df))

# Приводим типы
df["SOURCE"] = df["SOURCE"].astype(int)
df["TARGET"] = df["TARGET"].astype(int)
df["RATING"] = df["RATING"].astype(float)
df["TIME"] = df["TIME"].astype(float)

# UNIX timestamp → дата
df["datetime"] = pd.to_datetime(
    df["TIME"],
    unit="s"
)

df = df[
    df["datetime"].dt.year <= MAX_YEAR
].copy()

print(
    "Период:",
    df["datetime"].min(),
    "—",
    df["datetime"].max()
)

# День от начала наблюдения
start_date = df["datetime"].min().normalize()

df["day"] = (
    df["datetime"].dt.normalize() - start_date
).dt.days

# 2. СОЗДАЁМ ВРЕМЕННЫЕ СРЕЗЫ

max_day = df["day"].max()

snapshot_days = np.arange(
    SNAPSHOT_STEP,
    max_day + 1,
    SNAPSHOT_STEP
)

print("\nКоличество snapshot:", len(snapshot_days))

# 3. ФУНКЦИЯ ПОСТРОЕНИЯ АГРЕГИРОВАННОГО ГРАФА

def build_graph(data):

    G = nx.DiGraph()

    if len(data) == 0:
        return G

    grouped = (
        data
        .groupby(["SOURCE", "TARGET"], as_index=False)["RATING"]
        .mean()
    )

    for row in grouped.itertuples(index=False):

        source = int(row.SOURCE)
        target = int(row.TARGET)
        rating = float(row.RATING)

        G.add_edge(
            source,
            target,
            weight=rating
        )

    return G

# 4. РАНЖИРОВАНИЕ

def calculate_ranking(G, method):

    if len(G) == 0:
        return {}

    nodes = list(G.nodes())

    # IN STRENGTH

    if method == "in_strength":

        scores = {}

        for node in nodes:

            scores[node] = sum(
                abs(data["weight"])
                for _, _, data in G.in_edges(
                    node,
                    data=True
                )
            )

    # OUT STRENGTH

    elif method == "out_strength":

        scores = {}

        for node in nodes:

            scores[node] = sum(
                abs(data["weight"])
                for _, _, data in G.out_edges(
                    node,
                    data=True
                )
            )

    # TOTAL STRENGTH

    elif method == "total_strength":

        scores = {}

        for node in nodes:

            in_strength = sum(
                abs(data["weight"])
                for _, _, data in G.in_edges(
                    node,
                    data=True
                )
            )

            out_strength = sum(
                abs(data["weight"])
                for _, _, data in G.out_edges(
                    node,
                    data=True
                )
            )

            scores[node] = (
                in_strength +
                out_strength
            )

    # SPECTRAL

    elif method == "spectral":

        # Неориентированная симметризованная
        # weighted adjacency matrix.
        # Используем |rating|, как в предыдущем эксперименте,
        # чтобы не допускать компенсации положительных
        # и отрицательных связей.

        A = nx.to_numpy_array(
            G,
            nodelist=nodes,
            weight=None
        )

        # Заполняем матрицу абсолютными весами
        A = np.zeros(
            (len(nodes), len(nodes)),
            dtype=float
        )

        node_index = {
            node: i
            for i, node in enumerate(nodes)
        }

        for u, v, data in G.edges(data=True):

            i = node_index[u]
            j = node_index[v]

            w = abs(float(data["weight"]))

            A[i, j] += w
            A[j, i] += w

        # Для очень маленьких графов
        if len(nodes) == 1:
            return {nodes[0]: 0.0}

        eigenvalues, eigenvectors = np.linalg.eigh(A)

        principal_vector = np.abs(
            eigenvectors[:, -1]
        )

        scores = {
            node: float(principal_vector[i])
            for i, node in enumerate(nodes)
        }

    else:
        raise ValueError(
            f"Неизвестный метод: {method}"
        )

    return scores

# 5. TOP-K

def top_k_nodes(scores, k):

    return [
        node
        for node, score in sorted(
            scores.items(),
            key=lambda x: (-x[1], x[0])
        )[:k]
    ]

# 6. СТРОИМ ВСЕ ГРАФЫ

graphs = {}

methods = [
    "in_strength",
    "out_strength",
    "total_strength",
    "spectral"
]

print("\n" + "=" * 70)
print("ПОСТРОЕНИЕ ГРАФОВ")
print("=" * 70)

for window in WINDOWS:

    graphs[window] = {}

    for snapshot in snapshot_days:

        left = snapshot - window

        subset = df[
            (df["day"] > left) &
            (df["day"] <= snapshot)
        ]

        G = build_graph(subset)

        graphs[window][snapshot] = G

    print(
        f"window={window}: "
        f"{len(graphs[window])} snapshots"
    )

# 7. СНАЧАЛА СЧИТАЕМ COMMON NODES

print("\n" + "=" * 70)
print("АНАЛИЗ COMMON NODES")
print("=" * 70)

comparison_info = []

for window in WINDOWS:

    for i in range(1, len(snapshot_days)):

        s1 = snapshot_days[i - 1]
        s2 = snapshot_days[i]

        G1 = graphs[window][s1]
        G2 = graphs[window][s2]

        common = set(G1.nodes()) & set(G2.nodes())

        comparison_info.append({
            "window_days": window,
            "snapshot_1": s1,
            "snapshot_2": s2,
            "common_nodes": len(common)
        })

common_df = pd.DataFrame(comparison_info)

print(
    common_df.groupby("window_days")["common_nodes"]
    .describe()
)

# 8. ROBUSTNESS CHECK:
#    РАЗНЫЕ РАЗМЕРЫ MATCHED-NODE ВЫБОРКИ

# Проверяем три размера одинаковой выборки:
# 50, 100 и 150 узлов.

MATCHED_SIZES = [50, 100, 150]

rng = np.random.default_rng(RANDOM_SEED)

all_results = []


print("\n" + "=" * 70)
print("ROBUSTNESS CHECK: MATCHED NODE SAMPLE SIZE")
print("=" * 70)

print(
    "Проверяем размеры:",
    MATCHED_SIZES
)

# 9. Для каждого размера выполняем эксперимент

for FIXED_N in MATCHED_SIZES:

    print("\n" + "-" * 70)
    print(f"MATCHED_N = {FIXED_N}")
    print("-" * 70)

    # Оставляем только те пары snapshot,
    # где common_nodes >= FIXED_N

    usable = common_df[
        common_df["common_nodes"] >= FIXED_N
    ].copy()

    print(
        "Используемых сравнений:",
        len(usable),
        "из",
        len(common_df)
    )

    print(
        "Доля:",
        f"{len(usable) / len(common_df):.2%}"
    )

    # MATCHED-NODE EXPERIMENT

    for method in methods:

        print(f"\nMETHOD: {method}")

        for _, row in usable.iterrows():

            window = int(row["window_days"])
            s1 = int(row["snapshot_1"])
            s2 = int(row["snapshot_2"])

            G1 = graphs[window][s1]
            G2 = graphs[window][s2]

            common = list(
                set(G1.nodes()) &
                set(G2.nodes())
            )

            # Случайные matched-node выборки

            for iteration in range(N_ITER):

                sampled = rng.choice(
                    common,
                    size=FIXED_N,
                    replace=False
                )

                sampled = set(sampled)

                # Индуцированные подграфы
                H1 = G1.subgraph(sampled).copy()
                H2 = G2.subgraph(sampled).copy()

                # Ranking

                scores1 = calculate_ranking(
                    H1,
                    method
                )

                scores2 = calculate_ranking(
                    H2,
                    method
                )

                # Top-K

                ranking1 = top_k_nodes(
                    scores1,
                    TOP_K
                )

                ranking2 = top_k_nodes(
                    scores2,
                    TOP_K
                )

                set1 = set(ranking1)
                set2 = set(ranking2)

                intersection = len(
                    set1 & set2
                )

                union = len(
                    set1 | set2
                )

                jaccard = (
                    intersection / union
                    if union > 0
                    else np.nan
                )

                # Полное ранжирование

                common_sampled = sorted(
                    sampled
                )

                sorted1 = sorted(
                    scores1,
                    key=lambda n: (
                        -scores1[n],
                        n
                    )
                )

                sorted2 = sorted(
                    scores2,
                    key=lambda n: (
                        -scores2[n],
                        n
                    )
                )

                rank1 = {
                    node: rank
                    for rank, node in enumerate(sorted1)
                }

                rank2 = {
                    node: rank
                    for rank, node in enumerate(sorted2)
                }

                r1 = [
                    rank1[node]
                    for node in common_sampled
                ]

                r2 = [
                    rank2[node]
                    for node in common_sampled
                ]

                rho, _ = spearmanr(
                    r1,
                    r2
                )

                all_results.append({
                    "matched_nodes": FIXED_N,
                    "method": method,
                    "window_days": window,
                    "snapshot_1": s1,
                    "snapshot_2": s2,
                    "common_nodes": len(common),
                    "iteration": iteration,
                    "jaccard_top_k": jaccard,
                    "spearman": rho
                })

# 10. Сохраняем все результаты

result_df = pd.DataFrame(
    all_results
)

result_df.to_csv(
    "results/matched_node_robustness_sizes.csv",
    index=False
)

print("\nРезультаты сохранены:")
print("results/matched_node_robustness_sizes.csv")

# 11. Средние по каждому сравнению

pair_df = (
    result_df
    .groupby([
        "matched_nodes",
        "method",
        "window_days",
        "snapshot_1",
        "snapshot_2"
    ])
    [["jaccard_top_k", "spearman"]]
    .mean()
    .reset_index()
)

pair_df.to_csv(
    "results/matched_node_robustness_pair_means.csv",
    index=False
)

# 12. Общая таблица

summary = (
    pair_df
    .groupby([
        "matched_nodes",
        "method",
        "window_days"
    ])
    [["jaccard_top_k", "spearman"]]
    .agg([
        "mean",
        "median",
        "std"
    ])
    .reset_index()
)

summary.to_csv(
    "results/matched_node_robustness_summary.csv",
    index=False
)


print("\n" + "=" * 70)
print("ROBUSTNESS SUMMARY")
print("=" * 70)

print(summary.to_string(index=False))

# 13. Сравнение соседних окон

print("\n" + "=" * 70)
print("ADJACENT WINDOW COMPARISON")
print("=" * 70)

window_pairs = [
    (30, 60),
    (60, 90),
    (90, 180)
]

wilcoxon_results = []


for matched_n in MATCHED_SIZES:

    print("\n")
    print("#" * 70)
    print(f"MATCHED N = {matched_n}")
    print("#" * 70)

    size_data = pair_df[
        pair_df["matched_nodes"] == matched_n
    ]

    for method in methods:

        method_data = size_data[
            size_data["method"] == method
        ]

        for w1, w2 in window_pairs:

            a = (
                method_data[
                    method_data["window_days"] == w1
                ]
                .set_index(
                    ["snapshot_1", "snapshot_2"]
                )
            )

            b = (
                method_data[
                    method_data["window_days"] == w2
                ]
                .set_index(
                    ["snapshot_1", "snapshot_2"]
                )
            )

            common_pairs = (
                a.index.intersection(
                    b.index
                )
            )

            a = a.loc[common_pairs]
            b = b.loc[common_pairs]

            for metric in [
                "jaccard_top_k",
                "spearman"
            ]:

                diff = (
                    b[metric].values -
                    a[metric].values
                )

                diff_nonzero = diff[
                    diff != 0
                ]

                if len(diff_nonzero) >= 5:

                    stat, p = wilcoxon(
                        diff_nonzero,
                        alternative="greater"
                    )

                else:

                    stat = np.nan
                    p = np.nan

                mean_diff = np.mean(diff)
                median_diff = np.median(diff)

                positive_share = np.mean(
                    diff > 0
                )

                print(
                    f"{method:15s} | "
                    f"{metric:15s} | "
                    f"{w1:3d}->{w2:<3d} | "
                    f"Δ={mean_diff:+.4f} | "
                    f"positive={positive_share:.2%} | "
                    f"p={p:.4g}"
                )

                wilcoxon_results.append({
                    "matched_nodes": matched_n,
                    "method": method,
                    "metric": metric,
                    "window_1": w1,
                    "window_2": w2,
                    "n_pairs": len(diff),
                    "mean_difference": mean_diff,
                    "median_difference": median_diff,
                    "positive_share": positive_share,
                    "wilcoxon_stat": stat,
                    "wilcoxon_p": p
                })


wilcoxon_df = pd.DataFrame(
    wilcoxon_results
)

wilcoxon_df.to_csv(
    "results/matched_node_robustness_wilcoxon.csv",
    index=False
)

# 14. Ключевая компактная таблица

print("\n" + "=" * 70)
print("COMPACT ROBUSTNESS TABLE")
print("=" * 70)

compact = (
    pair_df
    .groupby([
        "matched_nodes",
        "method",
        "window_days"
    ])
    [["jaccard_top_k", "spearman"]]
    .mean()
    .reset_index()
)

for method in methods:

    print("\n" + method)

    sub = compact[
        compact["method"] == method
    ]

    print(
        sub.pivot(
            index="matched_nodes",
            columns="window_days",
            values="spearman"
        ).round(4)
    )

print("\nГотово.")
print("Созданы:")
print("  results/matched_node_robustness_sizes.csv")
print("  results/matched_node_robustness_pair_means.csv")
print("  results/matched_node_robustness_summary.csv")
print("  results/matched_node_robustness_wilcoxon.csv")
