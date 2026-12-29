# Methodology

## Temporal aggregation

For a rolling window of width W ending at time t:

\[
A_t^{(W)} = \sum_{\tau: t-W < \tau \leq t} A(\tau)
\]

The rolling windows are 30, 60, 90, and 180 days, with snapshots separated by 30 days.

Cumulative aggregation includes all observations up to the snapshot date:

\[
A_t^{cum} = \sum_{\tau \leq t} A(\tau)
\]

## Strength-based measures

For the strength calculations, edge weights are represented by
the absolute values of the original ratings. The directed structure
of the network is preserved.

For a directed weighted graph with nonnegative edge weights:

\[
s_i^{out} = \sum_j a_{ij}, \qquad
s_i^{in} = \sum_j a_{ji}
\]

\[
s_i^{total} = s_i^{out} + s_i^{in}
\]

## Spectral centrality

Spectral centrality is based on the leading eigenvector:

\[
Bv_1 = \lambda_1 v_1, \qquad \|v_1\|_2 = 1
\]

The spectral graph uses a nonnegative symmetrized absolute-weight adjacency matrix. Consequently, this measure does not preserve the original direction or sign of each rating.

## Ranking stability

Two complementary metrics are used:

- Spearman correlation between full node rankings;
- Jaccard overlap between top-20 node sets.

Matched-node experiments compare induced subgraphs on common sampled node sets of size N = 50, 100, and 150.

## Interpretation limits

Consecutive rolling windows overlap. With a 30-day snapshot step, the overlap between adjacent windows is 0%, 50%, approximately 66.7%, and approximately 83.3% for windows of 30, 60, 90, and 180 days respectively. This can mechanically increase similarity between rankings.

The Bitcoin OTC dataset represents trust/reputation ratings. It is not a transaction network or an interbank network. Results should therefore be interpreted as ranking robustness in a signed trust network, not as direct estimates of financial systemic risk.

## Robustness and statistical controls

The analysis includes several additional procedures to assess
the robustness of the observed relationship between temporal
aggregation and ranking stability.

### Common-node control

Ranking comparisons are restricted to nodes present in both
consecutive network snapshots. This reduces the influence of
changes in node availability on the estimated ranking stability.

### Matched-node experiments

Induced subgraphs are constructed using matched node sets of
N = 50, 100, and 150. Centrality measures are recalculated
on these subgraphs to examine whether the relationship between
window length and ranking stability persists under controlled
node-set sizes and composition.

### Statistical diagnostics

Partial Spearman rank correlations are used to examine the
association between temporal window length and ranking stability
while controlling for the number of common nodes.

OLS regression models provide additional diagnostics of the
relationship between window length, common-node count, and
ranking stability.

Paired Wilcoxon signed-rank tests are used to compare stability
metrics across adjacent temporal window lengths in matched-node
experiments.

The regression and correlation p-values are interpreted with
caution because consecutive temporal comparisons are dependent.

### Spectral diagnostics

Additional structural and spectral measures include the leading
eigenvalues, relative spectral gap, inverse participation ratio,
effective number of nodes, and concentration of leading-eigenvector
mass.

These measures are used to explore possible structural factors
associated with changes in spectral ranking stability.