# RelBench & DCD

## Summary

Comprehensive reference compiling FK schema structures for all 11 RelBench databases (7 v1 + 4 v2), published benchmark results from RelBench v1/v2 and RelGNN across 60+ tasks, and formal over-squashing theory (DPI, SDPI, curvature, channel capacity) with gap analysis for directed heterogeneous graphs. Includes bridge/junction table identification, cardinality estimates, theory-to-DCD mapping, and preliminary correlation analysis between schema complexity and GNN improvement magnitude.

## Research Findings

## Section A: RelBench Schema Reference

### Database Overview
RelBench comprises 11 relational databases totaling approximately 126M rows across domains including e-commerce, social networks, sports, medicine, enterprise, and academia [1, 2].

**RelBench v1 (7 databases, NeurIPS 2024):** rel-amazon (3 tables, 15M rows, 15 cols), rel-avito (8 tables, 20.7M rows, 42 cols), rel-event (5 tables, 41.3M rows, 128 cols), rel-f1 (9 tables, 74K rows, 67 cols), rel-hm (3 tables, 16.7M rows, 37 cols), rel-stack (7 tables, 4.2M rows, 52 cols), rel-trial (15 tables, 5.4M rows, 140 cols) [1]. In total v1 has 51 tables, 103.5M rows, and 489 columns across 30 predictive tasks [1].

**RelBench v2 (4 additional databases, 2025):** rel-salt (4 tables, 4.26M rows — enterprise ERP/sales data), rel-arxiv (6 tables, 2.15M rows with 222K papers, 143K authors, 1.5M citation links, 53 physics categories), rel-ratebeer (13 tables, 13.79M rows — consumer review data), rel-mimic (6 tables, 2.42M rows — deidentified EHR clinical data from MIMIC-IV) [2].

### Complete FK Schema Structures

**rel-amazon (3 tables):** Tables: users, products, reviews. FK edges: reviews.userId → users.userId (many-to-one), reviews.productId → products.productId (many-to-one). Reviews acts as a bridge/junction table connecting users and products. Estimated fan-out: ~30 reviews per user, ~30 reviews per product [1, 4].

**rel-avito (8 tables):** Tables: users, ads, searchstream, searchinfo, category, location, phoneRequestsStream, visitStream. 9 FK edges total. Bridge tables: searchstream, visitStream, phoneRequestsStream (each with 2 FKs) [1].

**rel-event (5 tables):** Tables: users, events, event_interest, attendance, friends. Bridge/junction tables: event_interest (classic many-to-many junction between users and events), attendance. friends has self-referential FK to users [1].

**rel-f1 (9 tables):** Tables: circuits, constructors, drivers, races, results, qualifying, pitStops, driverStandings, constructorStandings. 13 FK edges total — the most complex FK structure. Hub nodes: results, qualifying (each with 3 FKs to races, drivers, constructors). Bridge nodes: driverStandings, constructorStandings, pitStops (each with 2 FKs) [3, 4, 12].

**rel-hm (3 tables):** Tables: customers, articles, transactions. Transactions acts as bridge. Estimated fan-out: ~50 transactions/customer, ~150 transactions/article [1].

**rel-stack (7 tables):** Tables: users, posts, comments, votes, postHistory, badges, postLinks. 10 FK edges. Bridge tables: comments, votes, postHistory. Notable: postLinks creates self-referential post→post links of the same node type [1].

**rel-trial (15 tables):** Star topology — all 14 satellite tables reference studies.nct_id. No bridge or hub tables by RelGNN definition [1].

**rel-salt (4 tables, v2):** Linear chain: items → headers → customers → addresses. No bridge tables [2].

**rel-arxiv (6 tables, v2):** Junction tables: paper_author (dense many-to-many), paper_category. Self-referential citations [2].

**rel-ratebeer (13 tables, v2):** Key chain: ratings → users/beers, beers → brewers → places. Ratings is bridge table. 221 columns [2].

**rel-mimic (6 tables, v2):** Star topology centered on admissions [2].

### FK Cardinality Gap
Average fan-out per FK edge is NOT reported in any published paper [1, 2, 3]. Only rough estimates from total row counts. This requires computational extraction and is flagged as a critical data gap for DCD computation.

---

## Section B: Benchmark Results Compilation

### RelBench v1 Entity Classification (AUROC, higher is better)
RDL outperforms LightGBM on all 13 classification tasks [1]. Key results: rel-amazon item-churn +14.9% (0.611→0.702); rel-event user-repeat +9.2% (0.597→0.652); rel-hm user-churn +7.5% (0.678→0.729); rel-trial study-outcome +0.6% (0.623→0.627, smallest — rich 28-column single table) [1].

### RelBench v1 Entity Regression (MAE, lower is better)
Mixed — RDL wins 6/9 tasks but LightGBM wins on user-attendance (rel-event, -0.5%), driver-position (rel-f1, -0.7%), study-adverse (rel-trial, -0.9%) [1].

### RelBench v1 Recommendation (MAP@K, higher is better)
RDL dominates all 9 tasks [1]. GraphSAGE best for structural tasks; ID-GNN best for entity-specific predictions [1].

### RDL vs Data Scientist
RDL matches or outperforms in 11/15 tasks, reducing effort by 96% (12.3→0.5 hours) [1].

### RelBench v2 Results
Massive GNN advantages on autocomplete tasks [2]: rel-salt item-shippoint 4.72%→98.54%; rel-trial eligibilities-adult 50.00%→93.73%. The author-category task on rel-arxiv shows the LARGEST gap ever: LightGBM 2.01% vs GNN 50.74% — 48.73pp gap [2]. Forecasting regression: GNN achieves positive R² where LightGBM fails: rel-hm transactions-price -0.160→0.736; rel-ratebeer user-count -0.170→0.625 [2]. But LightGBM wins on rel-f1 driver-position (0.068 vs 0.039) and rel-trial study-adverse (0.307 vs 0.177) [2].

### RelGNN (ICML 2025)
Outperforms baselines on 27/30 tasks, >4% on 17/30, up to 25% on site-success (rel-trial) [3]. Weakest on rel-stack due to self-referential post→post structure [3, 13].

### RelGT (2025)
18.43% gain on rel-trial site-success, 15.85% on rel-avito ad-ctr, 10.56% on rel-f1 driver-top3 [5].

---

## Section C: Over-Squashing Theory Reference

### Jacobian Sensitivity Bounds
Topping et al. (ICLR 2022): ∂h_u^(r+1)/∂x_v ≤ (αβ)^(r+1) · (Ã^(r+1))_uv — exponential decay with distance [6, 14]. Black et al. refine via effective resistance R_u,v — higher resistance = worse information exchange [7].

### Balanced Forman Curvature
Negatively curved edges create over-squashing bottlenecks (Theorem 4) [6, 14]. SDRF rewiring surgically adds edges near negatively curved edges [6]. LIMITATION: undirected, unweighted edges only [6, 7].

### DPI and Strong DPI
Banerjee et al. (Allerton 2022): Strong DPI I(U;Y) ≤ η_KL · I(U;X) with contraction coefficient η ∈ [0,1] [8, 15]. Multi-layer compounding: I(source; layer_L) ≤ ∏η_e · I(source; source) [8]. KEY FOR DCD: η_e could be made FK-cardinality-dependent — the core mechanism DCD aims to formalize [8].

### Graph-Specific DPI Analog
Fuchsgruber et al. (ICML 2025): information CAN INCREASE with depth under heterophily [9]. Supports DCD's compression vs expansion distinction — parent→child FK traversal may add information [9].

### Channel Capacity
Capacity φ depends on hidden dimensions and propagation variance [10]. Sharp width transitions reduce retention via harmonic-mean bottleneck [10]. Motivates wider representations for high-cardinality FK edges [10]. LIMITATION: spectral GNNs only [10].

### Survey Taxonomy
28+ rewiring methods across spatial (SDRF, GTR, BORF), spectral (EGP, G-RLEF, FoSR), and other (transformers, heat kernels) [7]. Critical: curvature methods "often fail to improve in real-world datasets" [7].

---

## Section D: Gap Analysis for Directed Heterogeneous Graphs

1. **No DPI/SDPI for heterogeneous directed graphs** — no per-edge-type η depending on FK cardinality [7, 8]. CRITICAL gap for DCD.
2. **No curvature for directed relational graphs** — BFC/Ollivier assume undirected [6, 7].
3. **No effective resistance for directed graphs** — requires symmetric Laplacian [7].
4. **No channel capacity for heterogeneous architectures** [10].
5. **Fuchsgruber DPI limited** — no FK-path-specific formulation [9].
6. **HoloNets: direction without heterogeneity** [11].

---

## Section E: Preliminary DCD Observations

Schema complexity shows MODERATE correlation with GNN gains [1, 2, 3]. Supporting: rel-f1 (most complex FK, bridges/hubs) → large gains; rel-arxiv (junction tables) → 48.73pp gap [2, 5]. Contradicting: rel-salt (simple 4-table chain) → massive GNN advantages on autocomplete tasks [2]; rel-trial (15 tables, star) → mixed results [1, 2]. Strongest signal: junction/bridge tables in dense many-to-many relationships predict highest GNN value [2, 3].

**Confidence:** HIGH for schema/benchmark data; MEDIUM for complexity-performance correlation (confounded); LOW for exact RelGNN per-task numbers (aggregate claims only) [3, 13].

## Sources

[1] [RelBench: A Benchmark for Deep Learning on Relational Databases (NeurIPS 2024)](https://arxiv.org/html/2407.20060v1) — Primary source for RelBench v1 database schemas (7 databases, 51 tables, 30 tasks), benchmark results comparing LightGBM vs RDL, dataset statistics, and data scientist comparison.

[2] [RelBench v2: A Large-Scale Benchmark and Repository for Relational Data](https://arxiv.org/html/2602.12606v1) — Source for 4 new v2 databases, autocomplete/forecasting task definitions, and benchmark results including the massive rel-arxiv author-category gap (2.01% vs 50.74%).

[3] [RelGNN: Composite Message Passing for Relational Deep Learning (ICML 2025)](https://arxiv.org/html/2502.06784v2) — Defines bridge nodes (2 FKs) vs hub nodes (3+ FKs), atomic routes, composite message passing, reports SOTA on 27/30 tasks with up to 25% improvement.

[4] [RelBench Custom Dataset Tutorial - GitHub](https://github.com/snap-stanford/relbench/blob/main/tutorials/custom_dataset.ipynb) — Source code showing FK definitions via fkey_col_to_pkey_table for rel-f1 tables (races→circuits, results→races/drivers/constructors, etc.).

[5] [Relational Graph Transformer (RelGT)](https://arxiv.org/html/2505.10960v1) — Per-task benchmark numbers: 18.43% gain on site-success, 15.85% on ad-ctr, 10.56% on driver-top3.

[6] [Understanding Over-Squashing and Bottlenecks on Graphs via Curvature (Topping et al., ICLR 2022)](https://arxiv.org/abs/2111.14522) — Balanced Forman curvature, Theorem 4 proving negatively curved edges cause over-squashing, SDRF rewiring. Undirected graphs only.

[7] [Over-Squashing in Graph Neural Networks: A Comprehensive Survey](https://arxiv.org/html/2308.15568) — 28+ rewiring methods, three frameworks (Jacobian, effective resistance, spectral gap), no analysis for heterogeneous/directed graphs.

[8] [Oversquashing in GNNs through Information Contraction and Graph Expansion (Banerjee et al., Allerton 2022)](https://arxiv.org/abs/2208.03471) — DPI/SDPI with contraction coefficients for GNN over-squashing, multiplicative compounding across layers, G-RLEF rewiring.

[9] [Uncertainty Estimation for Heterophilic Graphs via Information Theory (Fuchsgruber et al., ICML 2025)](https://arxiv.org/abs/2505.22152) — Graph-specific DPI analog: target-relevant information CAN INCREASE with depth under heterophily. Relevant to compression vs expansion.

[10] [Channel Capacity for GNNs](https://arxiv.org/html/2511.06443v1) — Channel capacity formula φ depending on hidden dimensions and propagation variance. Sharp width transitions reduce retention. Spectral GNNs only.

[11] [HoloNets: Spectral Convolutions do extend to Directed Graphs (ICLR 2024)](https://arxiv.org/abs/2310.02232) — Extends spectral convolutions to directed graphs; notes directionalities limit information flow. Does not address heterogeneous edge types.

[12] [RelBench F1 Database Page](https://relbench.stanford.edu/datasets/rel-f1/) — Database overview for rel-f1: 9 tables, 74K rows, 67 columns, CC-BY-4.0. Task definitions: driver-dnf, driver-top3, driver-position.

[13] [RelGNN OpenReview Forum (ICML 2025)](https://openreview.net/forum?id=XXh3zmw2Uy) — Confirms ICML 2025 acceptance and aggregate performance claims of 27/30 task improvements.

[14] [Topping et al. ICLR 2022 Full Paper (MIT hosted PDF)](https://web.media.mit.edu/~xdong/paper/iclr22.pdf) — Complete Theorem 4 statement linking Balanced Forman curvature to over-squashing bottlenecks.

[15] [Banerjee et al. Allerton 2022 Full Paper](https://allerton.csl.illinois.edu/files/2022/12/2022-118-paper_9389.pdf) — Full SDPI formulation, von Neumann reliable computation connection, G-RLEF algorithm details.

## Follow-up Questions

- What are the exact FK cardinality statistics (average fan-out) for each FK edge in all 11 RelBench databases, and do they correlate with per-task GNN improvement magnitudes?
- Can the SDPI contraction coefficient η_e be formally derived as a function of FK cardinality (fan-out ratio) for directed heterogeneous message passing, extending Banerjee et al.'s framework?
- Do RelGNN's atomic routes empirically reduce the information contraction (measured via mutual information or Jacobian norms) compared to standard heterogeneous message passing through bridge nodes?

---
*Generated by AI Inventor Pipeline*
