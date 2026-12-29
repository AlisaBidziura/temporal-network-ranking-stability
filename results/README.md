# Results Catalogue

This directory contains the CSV outputs of the temporal network
aggregation, centrality, ranking stability, and robustness experiments.

The tables are grouped by analytical purpose and correspond to
the experimental procedures described in the project methodology.

### `temporal_ranking_stability.csv`
Main rolling-window stability results between consecutive snapshots. Fields: `aggregation`, `window_days`, `method`, `snapshot`, `jaccard_top20`, `spearman`. Jaccard measures top-20 overlap; Spearman measures agreement between full rankings.

### `temporal_scale_comparison.csv`
Comparison of rankings produced with different window lengths. Fields: `snapshot`, `method`, `window_1`, `window_2`, `jaccard_top20`, `spearman`.

### `window_results.csv`
Structural summaries for non-overlapping intervals. Fields: `window_days`, `bin`, `start`, `end`, `nodes`, `edges`, `density`, `negative_share`, `weak_components`, `largest_component_share`, `spectral_radius`. These are descriptive summaries of aggregated intervals.

### `window_stability_final_summary.csv`
Summary of how often stability increases when moving to a longer adjacent window. Fields: `method`, `comparisons`, `jaccard_increases`, `jaccard_increase_share`, `spearman_increases`, `spearman_increase_share`, `mean_jaccard_change`, `mean_spearman_change`.

### `adjacent_window_comparisons_by_year.csv`
Year-level comparison of adjacent window lengths. Fields: `year`, `method`, `window_1`, `window_2`, `jaccard_1`, `jaccard_2`, `jaccard_change`, `spearman_1`, `spearman_2`, `spearman_change`. Change fields are second-window minus first-window values.

### `yearly_stability_summary.csv`
Annual descriptive summaries. Fields: `year`, `window_days`, `method`, `mean_jaccard`, `median_jaccard`, `mean_spearman`, `median_spearman`, `mean_common_nodes`, `n_comparisons`.

### `yearly_window_trends.csv`
Within-year association between window length and stability. Fields: `year`, `method`, `rho_window_jaccard`, `p_window_jaccard`, `rho_window_spearman`, `p_window_spearman`, `linear_slope_jaccard`, `linear_R2_jaccard`, `linear_slope_spearman`, `linear_R2_spearman`. P-values are diagnostics and do not remove temporal dependence.

### `common_nodes_stability.csv`
Consecutive-snapshot stability restricted to nodes present in both snapshots. Fields: `window_days`, `method`, `top_k`, `snapshot`, `common_nodes`, `jaccard_top_k`, `spearman`.

### `common_nodes_scale_comparison.csv`
Different window lengths compared on common nodes. Fields: `snapshot`, `method`, `window_1`, `window_2`, `top_k`, `common_nodes`, `jaccard_top_k`, `spearman`.

### `partial_spearman_common_nodes.csv`
Partial rank correlation controlling for common-node count. Fields: `method`, `metric`, `raw_rho`, `raw_p`, `partial_rho`, `partial_p`.

### `regression_common_nodes_control.csv`
OLS diagnostics for stability as a function of window length and common-node count. Fields: `method`, `metric`, `window_coef`, `window_p`, `common_nodes_coef`, `common_nodes_p`, `R2`, `adj_R2`. Treat p-values as diagnostics because comparisons are temporally dependent.

## Cumulative baseline

### `cumulative_baseline.csv`
Stability under cumulative aggregation, retaining all events from the start of observations to each snapshot. Fields: `method`, `top_k`, `snapshot`, `common_nodes`, `jaccard_top_k`, `spearman`. High stability reflects long memory and inertia, not necessarily superior responsiveness.

## Matched-node robustness

### `matched_node_pair_means.csv`
Mean stability for matched node sets in the baseline experiment. Fields: `matched_nodes`, `method`, `window_days`, `snapshot_1`, `snapshot_2`, `jaccard_top_k`, `spearman`.

### `matched_node_robustness_pair_means.csv`
Pair-level means for the extended matched-node robustness experiment. Fields: `matched_nodes`, `method`, `window_days`, `snapshot_1`, `snapshot_2`, `jaccard_top_k`, `spearman`.

### `matched_node_robustness_summary.csv`
Summary for N = 50, 100, and 150. Identifier fields: `matched_nodes`, `method`, `window_days`. The six metric columns are grouped in order as Jaccard mean/median/standard deviation, then Spearman mean/median/standard deviation. This tests whether the window-length relationship persists when induced subgraphs have the same size and node composition.

### `matched_node_robustness_wilcoxon.csv`
Paired Wilcoxon signed-rank comparisons between adjacent windows. Fields: `matched_nodes`, `method`, `metric`, `window_1`, `window_2`, `n_pairs`, `mean_difference`, `median_difference`, `positive_share`, `wilcoxon_stat`, `wilcoxon_p`.

### `matched_node_stability.csv`
Iteration-level matched-node observations. Fields: `matched_nodes`, `method`, `window_days`, `snapshot_1`, `snapshot_2`, `common_nodes`, `iteration`, `jaccard_top_k`, `spearman`.

### `matched_node_wilcoxon.csv`
Paired Wilcoxon comparisons for the baseline matched-node experiment. Fields: `method`, `metric`, `window_1`, `window_2`, `n_pairs`, `mean_difference`, `median_difference`, `positive_share`, `wilcoxon_stat`, `wilcoxon_p`.

### `matched_node_robustness_sizes.csv`
Detailed iteration-level output for the extended matched-node experiment, including selected node-set size, method, window, snapshot pair, iteration, Jaccard, and Spearman. This is a large detailed table and can be distributed separately if needed.

### `spectral_mechanism_metrics.csv`
Structural and spectral diagnostics per rolling snapshot. Fields include graph size and density, component counts, giant-component fraction, strength distribution and Gini, leading eigenvalues (`lambda1`, `lambda2`), spectral gaps, inverse participation ratio (`ipr`), effective node count, and leading-eigenvector mass in top 1%, 5%, and 10%.

### `spectral_mechanism_stability.csv`
Adjacent-snapshot spectral stability and changes in graph/spectral diagnostics. Fields include common-node count, spectral Spearman and top-20 Jaccard, graph metrics for both snapshots, and `delta_` fields for changes.

The spectral diagnostic compares full-graph spectral rankings and then restricts the comparison to common nodes; this differs from the matched induced-subgraph experiment.

Spearman values closer to 1 indicate stronger full-ranking agreement. Jaccard values closer to 1 indicate greater overlap of top-k sets. Longer windows can increase stability through aggregation, but they also increase overlap between consecutive snapshots. Strength measures use directed ratings, while spectral centrality uses a symmetrized absolute-weight graph.
