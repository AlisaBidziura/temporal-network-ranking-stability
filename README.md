# Temporal Scale and Stability of Network Inference

**A computational study of temporal aggregation and node-ranking stability in the Bitcoin OTC signed trust network.**

[![Research](https://img.shields.io/badge/Project-Research-243B53)](https://github.com/AlisaBidziura/temporal-network-ranking-stability)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Publication](https://img.shields.io/badge/Publication-Accepted-success)](https://github.com/AlisaBidziura/temporal-network-ranking-stability)

**Author:** Alisa Bidziura  
**Recognition:** Laureate of the II Degree, Finathlon Forum, 2026  
**Publication status:** Accepted for publication in the Finathlon Forum proceedings.

---

## Overview

This project investigates how temporal aggregation affects the stability of node rankings in a signed, weighted trust network. Using the Bitcoin OTC dataset, it compares strength-based centrality measures and spectral centrality across rolling temporal windows.

The research evaluates the robustness of network-based rankings. It does not claim to predict financial defaults, transactions, fraud, or systemic shocks.

## Research question

**How does the temporal aggregation scale affect the stability of node rankings in a signed financial trust network?**

The study examines whether longer aggregation windows produce more stable rankings and whether the effect differs between local strength measures and global spectral centrality.

## Dataset

The study uses the **Bitcoin OTC signed trust network** from the Stanford Network Analysis Project (SNAP).

| Property | Description |
|---|---|
| Dataset | Bitcoin OTC |
| Nodes | 5,881 |
| Directed ratings | 35,592 |
| Observation period | November 2010 – January 2016 |
| Rating values | −10 to +10 |
| Network | Directed, weighted, signed temporal trust network |

Each record represents a rating from one user to another:

- `SOURCE` — user assigning the rating;
- `TARGET` — user receiving the rating;
- `RATING` — signed rating value;
- `TIME` — Unix timestamp.

Bitcoin OTC is a user trust and reputation network associated with Bitcoin trading. It is **not** a graph of financial transactions or an interbank network.

Original dataset: [SNAP — Bitcoin OTC](https://snap.stanford.edu/data/soc-sign-bitcoin-otc.html).

The raw dataset is not required to inspect the committed result tables. To rerun analyses that read the raw data, download the dataset from SNAP and place `soc-sign-bitcoinotc.csv.gz` in the `data/` directory.

## Methods

### Temporal aggregation

Rolling windows of 30, 60, 90, and 180 days are compared using snapshots separated by 30 days. Cumulative aggregation is also examined as a long-memory baseline.

### Centrality measures

- **In-strength** — sum of absolute incoming rating weights.
- **Out-strength** — sum of absolute outgoing rating weights.
- **Total strength** — sum of incoming and outgoing absolute rating weights.
- **Spectral centrality** — centrality based on the leading eigenvector of a non-negative symmetrized adjacency matrix.

For spectral centrality, the original signed directed graph is transformed using absolute rating weights and symmetrization. This representation therefore does not preserve the original signs or directions.

### Ranking stability

- **Spearman rank correlation** measures agreement between full rankings.
- **Top-20 Jaccard similarity** measures overlap between the twenty highest-ranked nodes.

### Robustness and diagnostics

The research includes common-node controls, partial Spearman correlations, OLS regression diagnostics controlling for common-node count and year, matched induced subgraphs of 50, 100, and 150 nodes, paired Wilcoxon signed-rank comparisons, and spectral localization diagnostics.

The OLS and correlation p-values are treated as diagnostic evidence. Consecutive temporal comparisons are dependent and should not be interpreted as independent observations.

## Main findings

The experiments indicate that:

1. Ranking agreement generally increases as the temporal aggregation window becomes longer.
2. The largest increase in stability is generally observed between 30-day and 60-day windows.
3. Strength-based measures are comparatively stable across temporal scales.
4. Spectral centrality is more sensitive to temporal scale and is less stable than strength-based measures in most controlled comparisons.
5. The general relationship persists in matched-node experiments using different sample sizes.

Longer windows improve ranking consistency but reduce sensitivity to recent changes. Consecutive rolling windows overlap, which can mechanically increase similarity between adjacent snapshots. This limitation is considered when interpreting the results.

## Repository structure

```text
temporal-network-ranking-stability/
├── README.md
├── experiment.py
├── methodology.md
├── requirements.txt
├── .gitignore
├── data/
│   └── soc-sign-bitcoinotc.csv.gz
├── scripts/
│   ├── 05_matched_node_robustness.py
│   ├── 06_statistical_controls.py
│   └── 07_spectral_mechanism_analysis.py
├── results/
│   └── experimental CSV files
├── article_temporal_network_ranking_stability.pdf
└── award_certificate.pdf
```

`experiment.py` contains the main experiment. The scripts in `scripts/` contain supplementary robustness, statistical-control, and spectral-diagnostic analyses. CSV outputs and the corresponding result tables are stored in `results/`.

## Reproducibility

### Requirements

Python 3.x and the packages listed in [`requirements.txt`](requirements.txt).

### Installation

```bash
git clone https://github.com/AlisaBidziura/temporal-network-ranking-stability.git
cd temporal-network-ranking-stability

python -m venv .venv
```

On Windows:

```powershell
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

### Run the analyses

Run commands from the repository root.

Main experiment:

```bash
python experiment.py
```

Matched-node robustness experiment:

```bash
python scripts/05_matched_node_robustness.py
```

Statistical controls:

```bash
python scripts/06_statistical_controls.py
```

Spectral mechanism diagnostics:

```bash
python scripts/07_spectral_mechanism_analysis.py
```

The supplementary scripts read the Bitcoin OTC dataset from the `data/` directory and write their generated result tables to `results/`. Existing CSV files in `results/` are the saved experimental outputs; running the scripts again may regenerate or overwrite corresponding files.

## Methodology

The mathematical definitions, temporal-window construction, centrality representations, ranking metrics, and interpretation limitations are described in [`methodology.md`](methodology.md).

## Recognition

The research received the **Laureate of the II Degree** award at the International Scientific and Practical Conference of Young Scientists and Specialists on Sustainable Development, Investments and Financial Risks — **Finathlon Forum, 2026**.

[View the award certificate](award_certificate.pdf).

## Publication

The article has been accepted at the Finathlon Forum conference.

[View the full version of the article](article_temporal_network_ranking_stability.pdf).

## Author

**Alisa Bidziura**
