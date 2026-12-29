# Temporal Scale and Stability of Network Inference

**A reproducible computational study of temporal aggregation and node-ranking stability in a signed financial trust network.**

[![Research](https://img.shields.io/badge/Project-Research-243B53)]()
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)]()
[![Network Science](https://img.shields.io/badge/Field-Network%20Science-52796F)]()
[![Publication](https://img.shields.io/badge/Publication-Accepted-success)]()

**Author:** Alisa Bidziura  
**Recognition:** Laureate of the II Degree, Finathlon Forum, 2026  
**Publication status:** Accepted for publication in the conference proceedings.

---

## Overview

This project investigates how temporal aggregation affects the stability of node rankings in a signed, weighted trust network.

Temporal network analysis requires transforming timestamped interactions into graph representations. The selected aggregation window influences the resulting network structure and may affect the identification of structurally important nodes.

Using the Bitcoin OTC trust network, this study compares strength-based and spectral centrality measures across different temporal scales. Ranking stability is evaluated through rank correlation and top-k set similarity.

The research focuses on the robustness of network-based inference rather than the prediction of financial defaults, transactions, or systemic shocks.

## Research Question

**How does the temporal aggregation scale affect the stability of node rankings in a signed financial trust network?**

The study examines whether longer aggregation windows produce more stable rankings and whether this effect differs between local strength measures and global spectral centrality.

## Dataset

The analysis uses the Bitcoin OTC signed trust network provided by the Stanford Network Analysis Project (SNAP).

| Property | Description |
|---|---|
| Dataset | Bitcoin OTC |
| Nodes | 5,881 |
| Directed ratings | 35,592 |
| Time period | 2010–2016 |
| Edge weights | Ratings from −10 to +10 |
| Network type | Directed, weighted, signed temporal trust network |

Each observation represents a rating assigned by one user to another:

- `SOURCE` — rating author;
- `TARGET` — rated user;
- `RATING` — signed rating value;
- `TIME` — timestamp of the rating.

The dataset represents user trust and reputation relationships associated with Bitcoin trading. It is not a financial transaction network.

**Original dataset:** [SNAP — Bitcoin OTC](https://snap.stanford.edu/data/soc-sign-bitcoin-otc.html)

The original dataset is not redistributed in this repository. Please obtain it from the official source.

## Methodology

### Temporal aggregation

The study compares rolling aggregation windows of:

- 30 days;
- 60 days;
- 90 days;
- 180 days.

Cumulative aggregation is additionally used as a long-memory baseline.

### Centrality measures

Four node-importance measures are examined:

- **In-strength** — sum of incoming edge weights.
- **Out-strength** — sum of outgoing edge weights.
- **Total strength** — sum of incoming and outgoing edge weights.
- **Spectral centrality** — centrality based on the leading eigenvector of the adjacency matrix.

For spectral centrality, the original signed directed network is transformed into a non-negative symmetrized matrix using absolute edge weights. Consequently, this spectral representation does not preserve the original edge signs or directions.

### Ranking stability

Two complementary metrics are used:

- **Spearman rank correlation** — measures agreement between complete node rankings.
- **Jaccard similarity** — measures overlap between the sets of the 20 highest-ranked nodes.

Additional robustness analyses include:

- common-node controls;
- cumulative aggregation;
- partial Spearman rank correlations;
- regression diagnostics controlling for network size and year;
- matched induced subgraphs with 50, 100, and 150 nodes;
- Wilcoxon signed-rank tests;
- spectral localization diagnostics.

## Key Findings

The experiments demonstrate several consistent patterns:

1. Ranking agreement generally increases with the length of the temporal aggregation window.
2. The largest improvement in stability is typically observed when moving from 30-day to 60-day windows.
3. Strength-based measures demonstrate comparatively high ranking stability.
4. Spectral centrality is more sensitive to temporal scale and is less stable than strength-based measures in most controlled comparisons.
5. The increase in stability persists in matched-node experiments with different sample sizes.

The results also indicate that longer windows provide greater ranking consistency at the cost of temporal responsiveness.

An important methodological limitation is that consecutive rolling windows overlap. This overlap can mechanically increase similarity between adjacent network snapshots and should be considered when interpreting the results.

## Repository Structure

```text
.
├── experiment.py
├── requirements.txt
├── CITATION.cff
├── README.md
├── results/
│   └── CSV files containing experimental results
└── docs/
    └── recognition/
        └── finathlon_forum_award_2026.pdf
```

## Reproducibility

### Requirements

- Python 3.x
- pandas
- NumPy
- SciPy
- NetworkX
- Matplotlib
- statsmodels

### Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/temporal-network-ranking-stability.git
cd temporal-network-ranking-stability
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows:

```powershell
.venv\Scripts\activate
```

On Linux and macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Download the Bitcoin OTC dataset from the [official SNAP page](https://snap.stanford.edu/data/soc-sign-bitcoin-otc.html) and place the original compressed file in the project root as:

```text
soc-sign-bitcoinotc.csv.gz
```

Run the analysis:

```bash
python experiment.py
```

The `results/` directory contains the experimental result tables used in the study.

## Recognition

The research received the **Laureate of the II Degree** award at the International Scientific and Practical Conference of Young Scientists and Specialists on Sustainable Development, Investments and Financial Risks:

**Finathlon Forum, 2026.**

The award certificate is available in [`docs/recognition/`](docs/recognition/).

## Publication

**Accepted for publication** in the proceedings of the Finathlon Forum.

The bibliographic reference and publication link will be added after the proceedings are released.

## References

1. Kumar, S., Spezzano, F., Subrahmanian, V. S., & Faloutsos, C. (2016). Edge Weight Prediction in Weighted Signed Networks. *IEEE International Conference on Data Mining*.
2. Kumar, S., Hooi, B., Makhija, D., Kumar, M., Faloutsos, C., & Subrahmanian, V. S. (2018). REV2: Fraudulent User Prediction in Rating Platforms. *Proceedings of the 11th ACM International Conference on Web Search and Data Mining*.
3. Holme, P., & Saramäki, J. (2012). Temporal Networks. *Physics Reports*, 519(3), 97–125.
4. Taylor, D., Myers, S. A., Clauset, A., Porter, M. A., & Mucha, P. J. (2017). Eigenvector-Based Centrality Measures for Temporal Networks. *Multilayer Networks*.
