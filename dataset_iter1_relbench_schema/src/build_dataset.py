#!/usr/bin/env python3
"""Build RelBench Schema-Level DCD Features & Difficulty Labels Dataset.

Extracts schema-level graph features (DCD, compression stages, cardinality stats,
spectral gap, Ollivier-Ricci curvature, bridge/hub counts) from the relbench
Python package, plus published GNN performance results as difficulty labels.
"""

import gc
import json
import math
import os
import resource
import sys
from pathlib import Path

import numpy as np
import networkx as nx
import pandas as pd
from loguru import logger
from scipy.sparse.linalg import eigsh

# ── Logging ──────────────────────────────────────────────────────────────────
logger.remove()
logger.add(sys.stdout, level="INFO", format="{time:HH:mm:ss}|{level:<7}|{message}")
logger.add("logs/run.log", rotation="30 MB", level="DEBUG")

# ── Hardware detection ───────────────────────────────────────────────────────
def _detect_cpus() -> int:
    try:
        parts = Path("/sys/fs/cgroup/cpu.max").read_text().split()
        if parts[0] != "max":
            return math.ceil(int(parts[0]) / int(parts[1]))
    except (FileNotFoundError, ValueError):
        pass
    try:
        return len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        pass
    return os.cpu_count() or 1

def _container_ram_gb() -> float | None:
    for p in ["/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory/memory.limit_in_bytes"]:
        try:
            v = Path(p).read_text().strip()
            if v != "max" and int(v) < 1_000_000_000_000:
                return int(v) / 1e9
        except (FileNotFoundError, ValueError):
            pass
    return None

NUM_CPUS = _detect_cpus()
TOTAL_RAM_GB = _container_ram_gb() or 29.0
RAM_BUDGET_BYTES = int(TOTAL_RAM_GB * 0.6 * 1e9)  # Use 60% of RAM
resource.setrlimit(resource.RLIMIT_AS, (RAM_BUDGET_BYTES * 3, RAM_BUDGET_BYTES * 3))

logger.info(f"Hardware: {NUM_CPUS} CPUs, {TOTAL_RAM_GB:.1f} GB RAM, budget={RAM_BUDGET_BYTES/1e9:.1f} GB")

# ── Workspace ────────────────────────────────────────────────────────────────
WORKSPACE = Path(__file__).parent
CACHE_DIR = WORKSPACE / "temp" / "relbench_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
os.environ["RELBENCH_CACHE_DIR"] = str(CACHE_DIR)

# ── Published benchmark scores from RelGNN (ICML 2025) Tables 1-3 ────────
# Extracted from arXiv:2502.06784v2
BENCHMARK_SCORES = {
    # Classification tasks (ROC-AUC %, higher is better)
    ("rel-amazon", "user-churn"):   {"lightgbm": 62.22, "hetero_gnn": 70.42, "relgnn": 70.99, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-amazon", "item-churn"):   {"lightgbm": 62.54, "hetero_gnn": 82.81, "relgnn": 82.93, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-avito", "user-visits"):   {"lightgbm": 53.05, "hetero_gnn": 66.20, "relgnn": 66.18, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-avito", "user-clicks"):   {"lightgbm": 53.60, "hetero_gnn": 65.90, "relgnn": 68.28, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-event", "user-repeat"):   {"lightgbm": 68.04, "hetero_gnn": 76.89, "relgnn": 79.61, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-event", "user-ignore"):   {"lightgbm": 79.93, "hetero_gnn": 81.62, "relgnn": 86.18, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-f1", "driver-dnf"):       {"lightgbm": 68.56, "hetero_gnn": 72.62, "relgnn": 75.29, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-f1", "driver-top3"):      {"lightgbm": 75.92, "hetero_gnn": 75.54, "relgnn": 85.69, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-hm", "user-churn"):       {"lightgbm": 55.21, "hetero_gnn": 69.88, "relgnn": 70.93, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-stack", "user-engagement"):{"lightgbm": 63.39, "hetero_gnn": 90.59, "relgnn": 90.75, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-stack", "user-badge"):    {"lightgbm": 63.43, "hetero_gnn": 88.86, "relgnn": 88.98, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    ("rel-trial", "study-outcome"): {"lightgbm": 70.09, "hetero_gnn": 68.60, "relgnn": 71.24, "metric": "AUROC", "higher_is_better": True, "task_type": "classification"},
    # Regression tasks (MAE, lower is better)
    ("rel-amazon", "user-ltv"):     {"lightgbm": 16.783, "hetero_gnn": 14.313, "relgnn": 14.230, "metric": "MAE", "higher_is_better": False, "task_type": "regression"},
    ("rel-amazon", "item-ltv"):     {"lightgbm": 60.569, "hetero_gnn": 50.053, "relgnn": 48.767, "metric": "MAE", "higher_is_better": False, "task_type": "regression"},
    ("rel-avito", "ad-ctr"):        {"lightgbm": 0.041, "hetero_gnn": 0.041, "relgnn": 0.037, "metric": "MAE", "higher_is_better": False, "task_type": "regression"},
    ("rel-event", "user-attendance"):{"lightgbm": 0.264, "hetero_gnn": 0.258, "relgnn": 0.238, "metric": "MAE", "higher_is_better": False, "task_type": "regression"},
    ("rel-f1", "driver-position"):  {"lightgbm": 4.170, "hetero_gnn": 4.022, "relgnn": 3.798, "metric": "MAE", "higher_is_better": False, "task_type": "regression"},
    ("rel-hm", "item-sales"):       {"lightgbm": 0.076, "hetero_gnn": 0.056, "relgnn": 0.054, "metric": "MAE", "higher_is_better": False, "task_type": "regression"},
    ("rel-stack", "post-votes"):    {"lightgbm": 0.068, "hetero_gnn": 0.065, "relgnn": 0.065, "metric": "MAE", "higher_is_better": False, "task_type": "regression"},
    ("rel-trial", "study-adverse"): {"lightgbm": 44.011, "hetero_gnn": 44.473, "relgnn": 44.461, "metric": "MAE", "higher_is_better": False, "task_type": "regression"},
    ("rel-trial", "site-success"):  {"lightgbm": 0.425, "hetero_gnn": 0.400, "relgnn": 0.301, "metric": "MAE", "higher_is_better": False, "task_type": "regression"},
    # Recommendation tasks (MAP %, higher is better)
    ("rel-amazon", "user-item-purchase"): {"lightgbm": 0.16, "hetero_gnn": 0.74, "relgnn": 0.77, "metric": "MAP", "higher_is_better": True, "task_type": "recommendation"},
    ("rel-amazon", "user-item-rate"):     {"lightgbm": 0.17, "hetero_gnn": 0.87, "relgnn": 0.92, "metric": "MAP", "higher_is_better": True, "task_type": "recommendation"},
    ("rel-amazon", "user-item-review"):   {"lightgbm": 0.09, "hetero_gnn": 0.47, "relgnn": 0.52, "metric": "MAP", "higher_is_better": True, "task_type": "recommendation"},
    ("rel-avito", "user-ad-visit"):       {"lightgbm": 0.06, "hetero_gnn": 3.66, "relgnn": 3.94, "metric": "MAP", "higher_is_better": True, "task_type": "recommendation"},
    ("rel-hm", "user-item-purchase"):     {"lightgbm": 0.38, "hetero_gnn": 2.81, "relgnn": 2.81, "metric": "MAP", "higher_is_better": True, "task_type": "recommendation"},
    ("rel-stack", "user-post-comment"):   {"lightgbm": 0.04, "hetero_gnn": 12.72, "relgnn": 14.00, "metric": "MAP", "higher_is_better": True, "task_type": "recommendation"},
    ("rel-stack", "post-post-related"):   {"lightgbm": 2.00, "hetero_gnn": 10.83, "relgnn": 11.66, "metric": "MAP", "higher_is_better": True, "task_type": "recommendation"},
    ("rel-trial", "condition-sponsor-run"):{"lightgbm": 4.82, "hetero_gnn": 11.36, "relgnn": 11.55, "metric": "MAP", "higher_is_better": True, "task_type": "recommendation"},
    ("rel-trial", "site-sponsor-run"):    {"lightgbm": 8.40, "hetero_gnn": 19.00, "relgnn": 19.14, "metric": "MAP", "higher_is_better": True, "task_type": "recommendation"},
}

# ── Task-to-target-table mapping ─────────────────────────────────────────────
# From RelBench documentation and paper
TASK_TARGET_TABLE = {
    # rel-amazon
    ("rel-amazon", "user-churn"): "customer",
    ("rel-amazon", "item-churn"): "product",
    ("rel-amazon", "user-ltv"): "customer",
    ("rel-amazon", "item-ltv"): "product",
    ("rel-amazon", "user-item-purchase"): "customer",
    ("rel-amazon", "user-item-rate"): "customer",
    ("rel-amazon", "user-item-review"): "customer",
    # rel-avito
    ("rel-avito", "user-visits"): "user",
    ("rel-avito", "user-clicks"): "user",
    ("rel-avito", "ad-ctr"): "ad",
    ("rel-avito", "user-ad-visit"): "user",
    # rel-event
    ("rel-event", "user-repeat"): "user",
    ("rel-event", "user-ignore"): "user",
    ("rel-event", "user-attendance"): "user",
    # rel-f1
    ("rel-f1", "driver-dnf"): "drivers",
    ("rel-f1", "driver-top3"): "drivers",
    ("rel-f1", "driver-position"): "drivers",
    # rel-hm
    ("rel-hm", "user-churn"): "customer",
    ("rel-hm", "item-sales"): "article",
    ("rel-hm", "user-item-purchase"): "customer",
    # rel-stack
    ("rel-stack", "user-engagement"): "user",
    ("rel-stack", "user-badge"): "user",
    ("rel-stack", "post-votes"): "post",
    ("rel-stack", "user-post-comment"): "user",
    ("rel-stack", "post-post-related"): "post",
    # rel-trial
    ("rel-trial", "study-outcome"): "studies",
    ("rel-trial", "study-adverse"): "studies",
    ("rel-trial", "site-success"): "facilities",
    ("rel-trial", "condition-sponsor-run"): "conditions",
    ("rel-trial", "site-sponsor-run"): "facilities",
}

# Database names in order of size (smallest first)
DB_NAMES = ["rel-f1", "rel-hm", "rel-event", "rel-stack", "rel-trial", "rel-avito", "rel-amazon"]


# ── Schema graph extraction ──────────────────────────────────────────────────
def extract_schema_graph(db) -> nx.DiGraph:
    """Build directed schema graph from relbench Database object."""
    G = nx.DiGraph()
    for table_name, table in db.table_dict.items():
        n_rows = len(table.df) if hasattr(table, 'df') and table.df is not None else 0
        n_cols = len(table.df.columns) if hasattr(table, 'df') and table.df is not None else 0
        G.add_node(table_name, num_rows=n_rows, num_cols=n_cols)
        if hasattr(table, 'fkey_col_to_pkey_table'):
            for fk_col, parent_table in table.fkey_col_to_pkey_table.items():
                # Edge: child (FK holder) → parent (PK holder) = compression direction
                G.add_edge(table_name, parent_table, fk_col=fk_col)
    return G


def compute_cardinalities(db, schema_graph: nx.DiGraph) -> dict:
    """Compute FK cardinality stats (kappa_e) for each edge."""
    cardinalities = {}
    for child_table, parent_table, edge_data in schema_graph.edges(data=True):
        fk_col = edge_data.get("fk_col")
        if fk_col is None:
            continue
        try:
            child_t = db.table_dict[child_table]
            if not hasattr(child_t, 'df') or child_t.df is None:
                continue
            # Only load the FK column to save memory
            fk_series = child_t.df[fk_col]
            counts = fk_series.value_counts()
            kappa_mean = float(counts.mean()) if len(counts) > 0 else 1.0
            kappa_median = float(counts.median()) if len(counts) > 0 else 1.0
            kappa_max = int(counts.max()) if len(counts) > 0 else 1
            kappa_std = float(counts.std()) if len(counts) > 1 else 0.0

            key = (child_table, parent_table, fk_col)
            cardinalities[key] = {
                "kappa_mean": kappa_mean,
                "kappa_median": kappa_median,
                "kappa_max": kappa_max,
                "kappa_std": kappa_std,
            }
            logger.debug(f"  FK {child_table}.{fk_col} → {parent_table}: κ_mean={kappa_mean:.2f}, κ_max={kappa_max}")
        except Exception:
            logger.exception(f"Failed cardinality for {child_table}.{fk_col} → {parent_table}")
            cardinalities[(child_table, parent_table, fk_col)] = {
                "kappa_mean": 1.0, "kappa_median": 1.0, "kappa_max": 1, "kappa_std": 0.0,
            }
    return cardinalities


def compute_dcd(schema_graph: nx.DiGraph, cardinalities: dict, target_table: str) -> dict:
    """Compute Directed Compression Depth for a target table."""
    G_undir = schema_graph.to_undirected()
    results = {}

    for source in schema_graph.nodes():
        if source == target_table:
            continue
        if not nx.has_path(G_undir, source, target_table):
            continue

        path = nx.shortest_path(G_undir, source, target_table)
        dcd = 0.0
        compression_stages = 0
        expansion_stages = 0

        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            if schema_graph.has_edge(u, v):
                # Compression direction: child → parent
                edge_data = schema_graph[u][v]
                fk_col = edge_data.get("fk_col")
                key = (u, v, fk_col)
                if key in cardinalities:
                    kappa = max(cardinalities[key]["kappa_mean"], 1.0)
                    dcd += math.log(kappa)
                    compression_stages += 1
            elif schema_graph.has_edge(v, u):
                # Expansion direction: lossless
                expansion_stages += 1

        results[source] = {
            "dcd": dcd,
            "compression_stages": compression_stages,
            "expansion_stages": expansion_stages,
            "path_length": len(path) - 1,
        }

    if not results:
        return {
            "dcd_max": 0.0, "dcd_mean": 0.0,
            "max_compression_stages": 0, "max_path_length": 0,
            "num_reachable_tables": 0,
        }

    max_dcd = max(r["dcd"] for r in results.values())
    mean_dcd = sum(r["dcd"] for r in results.values()) / len(results)
    max_compression = max(r["compression_stages"] for r in results.values())
    max_path = max(r["path_length"] for r in results.values())

    return {
        "dcd_max": round(max_dcd, 4),
        "dcd_mean": round(mean_dcd, 4),
        "max_compression_stages": max_compression,
        "max_path_length": max_path,
        "num_reachable_tables": len(results),
    }


def compute_spectral_gap(schema_graph: nx.DiGraph) -> dict:
    """Compute spectral gap of schema adjacency matrix."""
    G_undir = schema_graph.to_undirected()
    n = G_undir.number_of_nodes()
    if n <= 1:
        return {"spectral_gap": 0.0}
    L = nx.laplacian_matrix(G_undir).astype(float)
    eigenvalues = sorted(np.linalg.eigvalsh(L.toarray()))
    spectral_gap = float(eigenvalues[1]) if len(eigenvalues) > 1 else 0.0
    return {"spectral_gap": round(spectral_gap, 6)}


def compute_curvature(schema_graph: nx.DiGraph) -> dict:
    """Compute Ollivier-Ricci curvature on schema graph edges."""
    try:
        from GraphRicciCurvature.OllivierRicci import OllivierRicci
    except ImportError:
        logger.warning("GraphRicciCurvature not installed, skipping curvature")
        return {"mean_ollivier_curvature": None, "min_ollivier_curvature": None, "max_ollivier_curvature": None}

    G_undir = schema_graph.to_undirected()
    if G_undir.number_of_edges() == 0:
        return {"mean_ollivier_curvature": 0.0, "min_ollivier_curvature": 0.0, "max_ollivier_curvature": 0.0}

    try:
        orc = OllivierRicci(G_undir, alpha=0.5)
        orc.compute_ricci_curvature()
        curvatures = [d.get("ricciCurvature", 0.0) for u, v, d in orc.G.edges(data=True)]
        if not curvatures:
            return {"mean_ollivier_curvature": 0.0, "min_ollivier_curvature": 0.0, "max_ollivier_curvature": 0.0}
        return {
            "mean_ollivier_curvature": round(float(np.mean(curvatures)), 6),
            "min_ollivier_curvature": round(float(np.min(curvatures)), 6),
            "max_ollivier_curvature": round(float(np.max(curvatures)), 6),
        }
    except Exception:
        logger.exception("Failed to compute Ollivier-Ricci curvature")
        return {"mean_ollivier_curvature": None, "min_ollivier_curvature": None, "max_ollivier_curvature": None}


def count_bridge_hub(db) -> int:
    """Count tables with >=2 FK columns (bridge/hub nodes)."""
    bridges = 0
    for table_name, table in db.table_dict.items():
        if hasattr(table, 'fkey_col_to_pkey_table') and len(table.fkey_col_to_pkey_table) >= 2:
            bridges += 1
    return bridges


def compute_difficulty_labels(db_name: str, task_name: str) -> dict:
    """Encode published benchmark results as difficulty labels."""
    key = (db_name, task_name)
    if key not in BENCHMARK_SCORES:
        logger.warning(f"No benchmark scores for {key}")
        return None

    scores = BENCHMARK_SCORES[key]
    lgbm = scores["lightgbm"]
    gnn = scores["hetero_gnn"]
    relgnn = scores["relgnn"]
    higher = scores["higher_is_better"]

    # Compute difficulty gaps
    if higher:
        # Higher is better: positive gap means relational model outperforms
        gap_relgnn_vs_lgbm = (relgnn - lgbm) / abs(lgbm) if lgbm != 0 else 0.0
        gap_gnn_vs_lgbm = (gnn - lgbm) / abs(lgbm) if lgbm != 0 else 0.0
        relgnn_improvement = (relgnn - gnn) / abs(gnn) if gnn != 0 else 0.0
    else:
        # Lower is better: negative gap means relational model outperforms
        gap_relgnn_vs_lgbm = (lgbm - relgnn) / abs(lgbm) if lgbm != 0 else 0.0
        gap_gnn_vs_lgbm = (lgbm - gnn) / abs(lgbm) if lgbm != 0 else 0.0
        relgnn_improvement = (gnn - relgnn) / abs(gnn) if gnn != 0 else 0.0

    return {
        "lightgbm_score": lgbm,
        "gnn_baseline_score": gnn,
        "relgnn_score": relgnn,
        "metric": scores["metric"],
        "higher_is_better": higher,
        "difficulty_gap_relgnn_vs_lgbm": round(gap_relgnn_vs_lgbm, 6),
        "difficulty_gap_gnn_vs_lgbm": round(gap_gnn_vs_lgbm, 6),
        "relgnn_improvement_over_gnn": round(relgnn_improvement, 6),
    }


def format_cardinalities_for_output(cardinalities: dict) -> dict:
    """Format per-edge cardinalities for JSON output."""
    result = {}
    for (child, parent, fk_col), stats in cardinalities.items():
        edge_key = f"{child}->{parent}"
        result[edge_key] = {
            "fk_col": fk_col,
            "kappa_mean": round(stats["kappa_mean"], 4),
            "kappa_median": round(stats["kappa_median"], 4),
            "kappa_max": stats["kappa_max"],
            "kappa_std": round(stats["kappa_std"], 4),
        }
    return result


def process_database(db_name: str) -> list[dict]:
    """Process a single database: extract features for all its tasks."""
    from relbench.datasets import get_dataset

    logger.info(f"Processing database: {db_name}")
    rows = []

    try:
        dataset = get_dataset(name=db_name, download=True)
        db = dataset.get_db()
        logger.info(f"  Loaded {db_name}: {len(db.table_dict)} tables")
    except Exception:
        logger.exception(f"Failed to load database {db_name}")
        return rows

    # Extract schema graph
    schema_graph = extract_schema_graph(db)
    logger.info(f"  Schema: {schema_graph.number_of_nodes()} nodes, {schema_graph.number_of_edges()} edges")

    # Compute FK cardinalities
    cardinalities = compute_cardinalities(db, schema_graph)
    logger.info(f"  Computed {len(cardinalities)} FK cardinalities")

    # Compute schema-level features (these only depend on the graph, not per-task)
    spectral = compute_spectral_gap(schema_graph)
    curvature = compute_curvature(schema_graph)
    bridge_hub_count = count_bridge_hub(db)
    formatted_cardinalities = format_cardinalities_for_output(cardinalities)

    # Compute aggregate cardinality stats across all edges
    if cardinalities:
        all_kappas = [v["kappa_mean"] for v in cardinalities.values()]
        agg_kappa = {
            "mean_kappa_across_edges": round(float(np.mean(all_kappas)), 4),
            "max_kappa_across_edges": round(float(np.max(all_kappas)), 4),
            "min_kappa_across_edges": round(float(np.min(all_kappas)), 4),
        }
    else:
        agg_kappa = {"mean_kappa_across_edges": 0.0, "max_kappa_across_edges": 0.0, "min_kappa_across_edges": 0.0}

    # Process each task for this database
    for (d, task_name), scores in BENCHMARK_SCORES.items():
        if d != db_name:
            continue

        target_key = (db_name, task_name)
        target_table = TASK_TARGET_TABLE.get(target_key, "unknown")

        # Compute DCD for this task's target table
        dcd_results = compute_dcd(schema_graph, cardinalities, target_table)

        # Compute difficulty labels
        difficulty = compute_difficulty_labels(db_name, task_name)
        if difficulty is None:
            continue

        row = {
            "input": {
                "database": db_name,
                "target_table": target_table,
                "task_name": task_name,
                "task_type": scores["task_type"],
                "metric": scores["metric"],
                "num_tables": schema_graph.number_of_nodes(),
                "num_reachable_tables": dcd_results["num_reachable_tables"],
                "num_edges_schema": schema_graph.number_of_edges(),
                "num_bridge_hub_tables": bridge_hub_count,
                "dcd_max": dcd_results["dcd_max"],
                "dcd_mean": dcd_results["dcd_mean"],
                "max_compression_stages": dcd_results["max_compression_stages"],
                "max_path_length": dcd_results["max_path_length"],
                "spectral_gap": spectral["spectral_gap"],
                "mean_ollivier_curvature": curvature["mean_ollivier_curvature"],
                "min_ollivier_curvature": curvature["min_ollivier_curvature"],
                "max_ollivier_curvature": curvature["max_ollivier_curvature"],
                "mean_kappa_across_edges": agg_kappa["mean_kappa_across_edges"],
                "max_kappa_across_edges": agg_kappa["max_kappa_across_edges"],
                "min_kappa_across_edges": agg_kappa["min_kappa_across_edges"],
                "per_edge_cardinalities": formatted_cardinalities,
            },
            "output": difficulty,
            "metadata_fold": "all",
        }
        rows.append(row)
        logger.info(f"  Task {task_name}: DCD_max={dcd_results['dcd_max']:.3f}, "
                     f"difficulty_gap={difficulty['difficulty_gap_relgnn_vs_lgbm']:.4f}")

    # Free memory
    del db, dataset
    gc.collect()

    return rows


@logger.catch
def main():
    logger.info("=" * 60)
    logger.info("Building RelBench Schema-Level DCD Features Dataset")
    logger.info("=" * 60)

    all_rows = []
    failed_dbs = []

    for db_name in DB_NAMES:
        try:
            rows = process_database(db_name)
            all_rows.extend(rows)
            logger.info(f"✓ {db_name}: {len(rows)} tasks processed")
        except MemoryError:
            logger.error(f"✗ {db_name}: Memory error — skipping")
            failed_dbs.append(db_name)
            gc.collect()
        except Exception:
            logger.exception(f"✗ {db_name}: Failed — skipping")
            failed_dbs.append(db_name)
            gc.collect()

    logger.info(f"Total rows: {len(all_rows)} / 30 expected")
    if failed_dbs:
        logger.warning(f"Failed databases: {failed_dbs}")

    # Validate all rows
    for row in all_rows:
        inp = row["input"]
        assert inp["dcd_max"] >= 0, f"Negative DCD for {inp['task_name']}"
        assert inp["num_tables"] > 0, f"Zero tables for {inp['database']}"

    # Save output
    output_path = WORKSPACE / "data_out.json"
    output_path.write_text(json.dumps(all_rows, indent=2))
    logger.info(f"Saved {len(all_rows)} rows to {output_path}")
    logger.info(f"File size: {output_path.stat().st_size / 1024:.1f} KB")

    return all_rows


if __name__ == "__main__":
    main()
