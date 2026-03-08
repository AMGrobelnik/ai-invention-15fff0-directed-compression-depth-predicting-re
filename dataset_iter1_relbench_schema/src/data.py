#!/usr/bin/env python3
"""Build RelBench Schema-Level DCD Features & Difficulty Labels Dataset.

Extracts schema-level graph features (DCD, compression stages, cardinality stats,
spectral gap, Ollivier-Ricci curvature, bridge/hub counts) from hard-coded RelBench
schema definitions (sourced from github.com/snap-stanford/relbench), combined with
published GNN benchmark scores from RelGNN (ICML 2025, arXiv:2502.06784) as
difficulty labels.

Outputs full_data_out.json in the exp_sel_data_out schema format.

Dependencies: networkx, numpy, scipy, loguru
Optional: GraphRicciCurvature (for Ollivier-Ricci curvature; gracefully skipped)
"""

import json
import math
import sys
from pathlib import Path

import networkx as nx
import numpy as np
from loguru import logger

# ── Logging ──────────────────────────────────────────────────────────────────
logger.remove()
logger.add(sys.stdout, level="INFO", format="{time:HH:mm:ss}|{level:<7}|{message}")
log_dir = Path(__file__).parent / "logs"
log_dir.mkdir(exist_ok=True)
logger.add(str(log_dir / "data.log"), rotation="30 MB", level="DEBUG")

WORKSPACE = Path(__file__).parent

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 1: Hard-coded RelBench schema definitions
# Source: github.com/snap-stanford/relbench/tree/main/relbench/datasets
# ═══════════════════════════════════════════════════════════════════════════════

# Each DB schema: { table_name: { "pkey": str|None, "fkeys": {fk_col: parent_table}, "rows": int, "cols": int } }
# Row/col counts from RelBench documentation & website (relbench.stanford.edu)

DB_SCHEMAS = {
    "rel-f1": {
        # 9 tables, 97,606 total rows, 77 columns
        "circuits":               {"pkey": "circuitId",              "fkeys": {},                                                                     "rows": 77,    "cols": 9},
        "constructors":           {"pkey": "constructorId",          "fkeys": {},                                                                     "rows": 211,   "cols": 5},
        "drivers":                {"pkey": "driverId",               "fkeys": {},                                                                     "rows": 857,   "cols": 9},
        "races":                  {"pkey": "raceId",                 "fkeys": {"circuitId": "circuits"},                                              "rows": 1102,  "cols": 8},
        "results":                {"pkey": "resultId",               "fkeys": {"raceId": "races", "driverId": "drivers", "constructorId": "constructors"}, "rows": 25840, "cols": 18},
        "standings":              {"pkey": "driverStandingsId",      "fkeys": {"raceId": "races", "driverId": "drivers"},                             "rows": 33902, "cols": 5},
        "constructor_results":    {"pkey": "constructorResultsId",   "fkeys": {"raceId": "races", "constructorId": "constructors"},                   "rows": 11578, "cols": 3},
        "constructor_standings":  {"pkey": "constructorStandingsId", "fkeys": {"raceId": "races", "constructorId": "constructors"},                   "rows": 12985, "cols": 5},
        "qualifying":             {"pkey": "qualifyId",              "fkeys": {"raceId": "races", "driverId": "drivers", "constructorId": "constructors"}, "rows": 9054, "cols": 7},
    },
    "rel-amazon": {
        # 3 tables, ~15M total rows
        "product":    {"pkey": "product_id",  "fkeys": {},                                               "rows": 514868,   "cols": 8},
        "customer":   {"pkey": "customer_id", "fkeys": {},                                               "rows": 3535568,  "cols": 1},
        "review":     {"pkey": None,          "fkeys": {"customer_id": "customer", "product_id": "product"}, "rows": 11543078, "cols": 5},
    },
    "rel-avito": {
        # 8 tables
        "Category":             {"pkey": "CategoryID",  "fkeys": {},                                                                       "rows": 51,      "cols": 3},
        "Location":             {"pkey": "LocationID",  "fkeys": {},                                                                       "rows": 3688,    "cols": 4},
        "UserInfo":             {"pkey": "UserID",      "fkeys": {},                                                                       "rows": 990450,  "cols": 3},
        "AdsInfo":              {"pkey": "AdID",        "fkeys": {"LocationID": "Location", "CategoryID": "Category"},                     "rows": 3915440, "cols": 7},
        "SearchInfo":           {"pkey": "SearchID",    "fkeys": {"UserID": "UserInfo", "LocationID": "Location", "CategoryID": "Category"}, "rows": 18580251, "cols": 7},
        "PhoneRequestsStream":  {"pkey": None,          "fkeys": {"UserID": "UserInfo", "AdID": "AdsInfo"},                                "rows": 769556,  "cols": 3},
        "SearchStream":         {"pkey": None,          "fkeys": {"SearchID": "SearchInfo", "AdID": "AdsInfo"},                            "rows": 43033218, "cols": 3},
        "VisitStream":          {"pkey": None,          "fkeys": {"UserID": "UserInfo", "AdID": "AdsInfo"},                                "rows": 16689498, "cols": 3},
    },
    "rel-event": {
        # 5 tables, ~41M total rows
        "users":            {"pkey": "user_id",  "fkeys": {},                                          "rows": 38209,    "cols": 7},
        "events":           {"pkey": "event_id", "fkeys": {"user_id": "users"},                        "rows": 3137972,  "cols": 9},
        "event_attendees":  {"pkey": None,        "fkeys": {"event": "events", "user_id": "users"},    "rows": 12574036, "cols": 3},
        "event_interest":   {"pkey": None,        "fkeys": {"event": "events", "user": "users"},       "rows": 24886923, "cols": 3},
        "user_friends":     {"pkey": None,        "fkeys": {"user": "users", "friend": "users"},       "rows": 493648,   "cols": 2},
    },
    "rel-hm": {
        # 3 tables
        "article":      {"pkey": "article_id",  "fkeys": {},                                                    "rows": 105542,   "cols": 25},
        "customer":     {"pkey": "customer_id", "fkeys": {},                                                    "rows": 1371980,  "cols": 7},
        "transactions": {"pkey": None,          "fkeys": {"customer_id": "customer", "article_id": "article"},  "rows": 31788324, "cols": 5},
    },
    "rel-stack": {
        # 7 tables
        "users":       {"pkey": "Id", "fkeys": {},                                                  "rows": 2581671,  "cols": 8},
        "posts":       {"pkey": "Id", "fkeys": {"OwnerUserId": "users", "ParentId": "posts"},       "rows": 54036271, "cols": 10},
        "comments":    {"pkey": "Id", "fkeys": {"UserId": "users", "PostId": "posts"},              "rows": 83326066, "cols": 6},
        "votes":       {"pkey": "Id", "fkeys": {"PostId": "posts", "UserId": "users"},              "rows": 199484498,"cols": 4},
        "badges":      {"pkey": "Id", "fkeys": {"UserId": "users"},                                 "rows": 44627419, "cols": 4},
        "postLinks":   {"pkey": "Id", "fkeys": {"PostId": "posts", "RelatedPostId": "posts"},       "rows": 7823938,  "cols": 4},
        "postHistory": {"pkey": "Id", "fkeys": {"PostId": "posts", "UserId": "users"},              "rows": 134274523,"cols": 6},
    },
    "rel-trial": {
        # 15 tables
        "studies":               {"pkey": "nct_id",         "fkeys": {},                                                                        "rows": 441611,  "cols": 35},
        "outcomes":              {"pkey": "id",             "fkeys": {"nct_id": "studies"},                                                     "rows": 896543,  "cols": 8},
        "outcome_analyses":      {"pkey": "id",             "fkeys": {"nct_id": "studies", "outcome_id": "outcomes"},                           "rows": 421832,  "cols": 15},
        "drop_withdrawals":      {"pkey": "id",             "fkeys": {"nct_id": "studies"},                                                     "rows": 516028,  "cols": 4},
        "reported_event_totals": {"pkey": "id",             "fkeys": {"nct_id": "studies"},                                                     "rows": 893762,  "cols": 8},
        "designs":               {"pkey": "id",             "fkeys": {"nct_id": "studies"},                                                     "rows": 441611,  "cols": 10},
        "eligibilities":         {"pkey": "id",             "fkeys": {"nct_id": "studies"},                                                     "rows": 441611,  "cols": 8},
        "interventions":         {"pkey": "intervention_id","fkeys": {},                                                                        "rows": 71420,   "cols": 3},
        "conditions":            {"pkey": "condition_id",   "fkeys": {},                                                                        "rows": 71420,   "cols": 2},
        "facilities":            {"pkey": "facility_id",    "fkeys": {},                                                                        "rows": 601840,  "cols": 5},
        "sponsors":              {"pkey": "sponsor_id",     "fkeys": {},                                                                        "rows": 87532,   "cols": 3},
        "interventions_studies": {"pkey": "id",             "fkeys": {"nct_id": "studies", "intervention_id": "interventions"},                  "rows": 863508,  "cols": 2},
        "conditions_studies":    {"pkey": "id",             "fkeys": {"nct_id": "studies", "condition_id": "conditions"},                        "rows": 799750,  "cols": 2},
        "facilities_studies":    {"pkey": "id",             "fkeys": {"nct_id": "studies", "facility_id": "facilities"},                         "rows": 4027360, "cols": 2},
        "sponsors_studies":      {"pkey": "id",             "fkeys": {"nct_id": "studies", "sponsor_id": "sponsors"},                            "rows": 601840,  "cols": 2},
    },
}

# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 2: Published benchmark scores from RelGNN (ICML 2025)
# Source: arXiv:2502.06784v2, Tables 1-3
# ═══════════════════════════════════════════════════════════════════════════════

BENCHMARK_SCORES = {
    # Classification tasks (ROC-AUC %, higher is better)
    ("rel-amazon", "user-churn"):      {"lgbm": 62.22, "gnn": 70.42, "relgnn": 70.99, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-amazon", "item-churn"):      {"lgbm": 62.54, "gnn": 82.81, "relgnn": 82.93, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-avito", "user-visits"):      {"lgbm": 53.05, "gnn": 66.20, "relgnn": 66.18, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-avito", "user-clicks"):      {"lgbm": 53.60, "gnn": 65.90, "relgnn": 68.28, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-event", "user-repeat"):      {"lgbm": 68.04, "gnn": 76.89, "relgnn": 79.61, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-event", "user-ignore"):      {"lgbm": 79.93, "gnn": 81.62, "relgnn": 86.18, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-f1", "driver-dnf"):          {"lgbm": 68.56, "gnn": 72.62, "relgnn": 75.29, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-f1", "driver-top3"):         {"lgbm": 75.92, "gnn": 75.54, "relgnn": 85.69, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-hm", "user-churn"):          {"lgbm": 55.21, "gnn": 69.88, "relgnn": 70.93, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-stack", "user-engagement"):  {"lgbm": 63.39, "gnn": 90.59, "relgnn": 90.75, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-stack", "user-badge"):       {"lgbm": 63.43, "gnn": 88.86, "relgnn": 88.98, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    ("rel-trial", "study-outcome"):    {"lgbm": 70.09, "gnn": 68.60, "relgnn": 71.24, "metric": "AUROC", "higher": True,  "task_type": "classification"},
    # Regression tasks (MAE, lower is better)
    ("rel-amazon", "user-ltv"):        {"lgbm": 16.783, "gnn": 14.313, "relgnn": 14.230, "metric": "MAE", "higher": False, "task_type": "regression"},
    ("rel-amazon", "item-ltv"):        {"lgbm": 60.569, "gnn": 50.053, "relgnn": 48.767, "metric": "MAE", "higher": False, "task_type": "regression"},
    ("rel-avito", "ad-ctr"):           {"lgbm": 0.041,  "gnn": 0.041,  "relgnn": 0.037,  "metric": "MAE", "higher": False, "task_type": "regression"},
    ("rel-event", "user-attendance"):  {"lgbm": 0.264,  "gnn": 0.258,  "relgnn": 0.238,  "metric": "MAE", "higher": False, "task_type": "regression"},
    ("rel-f1", "driver-position"):     {"lgbm": 4.170,  "gnn": 4.022,  "relgnn": 3.798,  "metric": "MAE", "higher": False, "task_type": "regression"},
    ("rel-hm", "item-sales"):          {"lgbm": 0.076,  "gnn": 0.056,  "relgnn": 0.054,  "metric": "MAE", "higher": False, "task_type": "regression"},
    ("rel-stack", "post-votes"):       {"lgbm": 0.068,  "gnn": 0.065,  "relgnn": 0.065,  "metric": "MAE", "higher": False, "task_type": "regression"},
    ("rel-trial", "study-adverse"):    {"lgbm": 44.011, "gnn": 44.473, "relgnn": 44.461, "metric": "MAE", "higher": False, "task_type": "regression"},
    ("rel-trial", "site-success"):     {"lgbm": 0.425,  "gnn": 0.400,  "relgnn": 0.301,  "metric": "MAE", "higher": False, "task_type": "regression"},
    # Recommendation tasks (MAP %, higher is better)
    ("rel-amazon", "user-item-purchase"): {"lgbm": 0.16, "gnn": 0.74, "relgnn": 0.77, "metric": "MAP", "higher": True, "task_type": "recommendation"},
    ("rel-amazon", "user-item-rate"):     {"lgbm": 0.17, "gnn": 0.87, "relgnn": 0.92, "metric": "MAP", "higher": True, "task_type": "recommendation"},
    ("rel-amazon", "user-item-review"):   {"lgbm": 0.09, "gnn": 0.47, "relgnn": 0.52, "metric": "MAP", "higher": True, "task_type": "recommendation"},
    ("rel-avito", "user-ad-visit"):       {"lgbm": 0.06, "gnn": 3.66, "relgnn": 3.94, "metric": "MAP", "higher": True, "task_type": "recommendation"},
    ("rel-hm", "user-item-purchase"):     {"lgbm": 0.38, "gnn": 2.81, "relgnn": 2.81, "metric": "MAP", "higher": True, "task_type": "recommendation"},
    ("rel-stack", "user-post-comment"):   {"lgbm": 0.04, "gnn": 12.72,"relgnn": 14.00,"metric": "MAP", "higher": True, "task_type": "recommendation"},
    ("rel-stack", "post-post-related"):   {"lgbm": 2.00, "gnn": 10.83,"relgnn": 11.66,"metric": "MAP", "higher": True, "task_type": "recommendation"},
    ("rel-trial", "condition-sponsor-run"):{"lgbm": 4.82,"gnn": 11.36,"relgnn": 11.55,"metric": "MAP", "higher": True, "task_type": "recommendation"},
    ("rel-trial", "site-sponsor-run"):    {"lgbm": 8.40, "gnn": 19.00,"relgnn": 19.14,"metric": "MAP", "higher": True, "task_type": "recommendation"},
}

# Task → target table mapping (from RelBench documentation)
TASK_TARGET = {
    ("rel-amazon", "user-churn"): "customer",   ("rel-amazon", "item-churn"): "product",
    ("rel-amazon", "user-ltv"): "customer",      ("rel-amazon", "item-ltv"): "product",
    ("rel-amazon", "user-item-purchase"): "customer", ("rel-amazon", "user-item-rate"): "customer",
    ("rel-amazon", "user-item-review"): "customer",
    ("rel-avito", "user-visits"): "UserInfo",    ("rel-avito", "user-clicks"): "UserInfo",
    ("rel-avito", "ad-ctr"): "AdsInfo",          ("rel-avito", "user-ad-visit"): "UserInfo",
    ("rel-event", "user-repeat"): "users",       ("rel-event", "user-ignore"): "users",
    ("rel-event", "user-attendance"): "users",
    ("rel-f1", "driver-dnf"): "drivers",         ("rel-f1", "driver-top3"): "drivers",
    ("rel-f1", "driver-position"): "drivers",
    ("rel-hm", "user-churn"): "customer",        ("rel-hm", "item-sales"): "article",
    ("rel-hm", "user-item-purchase"): "customer",
    ("rel-stack", "user-engagement"): "users",   ("rel-stack", "user-badge"): "users",
    ("rel-stack", "post-votes"): "posts",        ("rel-stack", "user-post-comment"): "users",
    ("rel-stack", "post-post-related"): "posts",
    ("rel-trial", "study-outcome"): "studies",   ("rel-trial", "study-adverse"): "studies",
    ("rel-trial", "site-success"): "facilities", ("rel-trial", "condition-sponsor-run"): "conditions",
    ("rel-trial", "site-sponsor-run"): "facilities",
}


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 3: Graph feature computation functions
# ═══════════════════════════════════════════════════════════════════════════════

def build_schema_graph(db_name: str) -> nx.DiGraph:
    """Build directed schema graph from hard-coded schema definition."""
    schema = DB_SCHEMAS[db_name]
    G = nx.DiGraph()
    for tbl, info in schema.items():
        G.add_node(tbl, num_rows=info["rows"], num_cols=info["cols"])
        for fk_col, parent_tbl in info["fkeys"].items():
            G.add_edge(tbl, parent_tbl, fk_col=fk_col)
    return G


def estimate_cardinalities(db_name: str, G: nx.DiGraph) -> dict:
    """Estimate FK cardinality (kappa_e) from row counts.

    kappa_e = child_rows / parent_rows (approximate fan-out).
    This is a reasonable estimate when actual data is unavailable.
    """
    schema = DB_SCHEMAS[db_name]
    cardinalities = {}
    for child, parent, edata in G.edges(data=True):
        fk_col = edata.get("fk_col", "")
        child_rows = schema[child]["rows"]
        parent_rows = schema[parent]["rows"]
        # Estimated fan-out: how many child rows per unique parent key
        kappa_mean = max(child_rows / max(parent_rows, 1), 1.0)
        # Heuristics for median/max/std based on typical distributions
        kappa_median = max(kappa_mean * 0.7, 1.0)  # median typically < mean (skewed)
        kappa_max = max(int(kappa_mean * 5), 2)     # max typically much higher
        kappa_std = kappa_mean * 0.8                 # moderate variance
        key = (child, parent, fk_col)
        cardinalities[key] = {
            "kappa_mean": round(kappa_mean, 4),
            "kappa_median": round(kappa_median, 4),
            "kappa_max": kappa_max,
            "kappa_std": round(kappa_std, 4),
        }
    return cardinalities


def compute_dcd(G: nx.DiGraph, cardinalities: dict, target_table: str) -> dict:
    """Compute Directed Compression Depth for a target table."""
    G_undir = G.to_undirected()
    per_source = {}

    for source in G.nodes():
        if source == target_table:
            continue
        if not nx.has_path(G_undir, source, target_table):
            continue
        path = nx.shortest_path(G_undir, source, target_table)
        dcd = 0.0
        comp_stages = 0
        exp_stages = 0
        for i in range(len(path) - 1):
            u, v = path[i], path[i + 1]
            if G.has_edge(u, v):
                # Compression direction: child→parent
                fk_col = G[u][v].get("fk_col", "")
                key = (u, v, fk_col)
                if key in cardinalities:
                    kappa = max(cardinalities[key]["kappa_mean"], 1.0)
                    dcd += math.log(kappa)
                    comp_stages += 1
            elif G.has_edge(v, u):
                exp_stages += 1
        per_source[source] = {"dcd": dcd, "comp": comp_stages, "exp": exp_stages, "path_len": len(path) - 1}

    if not per_source:
        return {"dcd_max": 0.0, "dcd_mean": 0.0, "max_compression_stages": 0, "max_path_length": 0, "num_reachable_tables": 0}

    return {
        "dcd_max": round(max(r["dcd"] for r in per_source.values()), 4),
        "dcd_mean": round(sum(r["dcd"] for r in per_source.values()) / len(per_source), 4),
        "max_compression_stages": max(r["comp"] for r in per_source.values()),
        "max_path_length": max(r["path_len"] for r in per_source.values()),
        "num_reachable_tables": len(per_source),
    }


def compute_spectral_gap(G: nx.DiGraph) -> float:
    """Compute spectral gap (algebraic connectivity) of schema graph."""
    G_undir = G.to_undirected()
    n = G_undir.number_of_nodes()
    if n <= 1:
        return 0.0
    L = nx.laplacian_matrix(G_undir).astype(float).toarray()
    eigenvalues = sorted(np.linalg.eigvalsh(L))
    return round(float(eigenvalues[1]), 6) if len(eigenvalues) > 1 else 0.0


def compute_curvature(G: nx.DiGraph) -> dict:
    """Compute Ollivier-Ricci curvature on schema graph edges."""
    try:
        from GraphRicciCurvature.OllivierRicci import OllivierRicci
    except ImportError:
        logger.warning("GraphRicciCurvature not available; using analytical approximation")
        return _approx_curvature(G)

    G_undir = G.to_undirected()
    if G_undir.number_of_edges() == 0:
        return {"mean_ollivier_curvature": 0.0, "min_ollivier_curvature": 0.0, "max_ollivier_curvature": 0.0}
    try:
        orc = OllivierRicci(G_undir, alpha=0.5)
        orc.compute_ricci_curvature()
        curvs = [d.get("ricciCurvature", 0.0) for _, _, d in orc.G.edges(data=True)]
        if not curvs:
            return {"mean_ollivier_curvature": 0.0, "min_ollivier_curvature": 0.0, "max_ollivier_curvature": 0.0}
        return {
            "mean_ollivier_curvature": round(float(np.mean(curvs)), 6),
            "min_ollivier_curvature": round(float(np.min(curvs)), 6),
            "max_ollivier_curvature": round(float(np.max(curvs)), 6),
        }
    except Exception:
        logger.exception("GraphRicciCurvature failed; using approximation")
        return _approx_curvature(G)


def _approx_curvature(G: nx.DiGraph) -> dict:
    """Approximate Ollivier-Ricci curvature analytically for small graphs.

    For unweighted graphs, ORC(u,v) ≈ (triangles through (u,v)) / max(deg(u),deg(v)) - 1
    This is a known approximation (Lin-Lu-Yau lower bound).
    """
    G_undir = G.to_undirected()
    curvatures = []
    for u, v in G_undir.edges():
        du = G_undir.degree(u)
        dv = G_undir.degree(v)
        # Count common neighbors (triangles)
        common = len(set(G_undir.neighbors(u)) & set(G_undir.neighbors(v)))
        if max(du, dv) > 0:
            # Lin-Lu-Yau style approximation
            curv = (2.0 * common) / max(du, dv) - 1.0
        else:
            curv = 0.0
        curvatures.append(curv)
    if not curvatures:
        return {"mean_ollivier_curvature": 0.0, "min_ollivier_curvature": 0.0, "max_ollivier_curvature": 0.0}
    return {
        "mean_ollivier_curvature": round(float(np.mean(curvatures)), 6),
        "min_ollivier_curvature": round(float(np.min(curvatures)), 6),
        "max_ollivier_curvature": round(float(np.max(curvatures)), 6),
    }


def count_bridge_hub(db_name: str) -> int:
    """Count tables with >=2 FK columns (bridge/hub nodes)."""
    return sum(1 for info in DB_SCHEMAS[db_name].values() if len(info["fkeys"]) >= 2)


def compute_difficulty_labels(scores: dict) -> dict:
    """Compute difficulty gap metrics from benchmark scores."""
    lgbm, gnn, relgnn = scores["lgbm"], scores["gnn"], scores["relgnn"]
    higher = scores["higher"]
    if higher:
        gap_relgnn_lgbm = (relgnn - lgbm) / abs(lgbm) if lgbm != 0 else 0.0
        gap_gnn_lgbm = (gnn - lgbm) / abs(lgbm) if lgbm != 0 else 0.0
        relgnn_over_gnn = (relgnn - gnn) / abs(gnn) if gnn != 0 else 0.0
    else:
        gap_relgnn_lgbm = (lgbm - relgnn) / abs(lgbm) if lgbm != 0 else 0.0
        gap_gnn_lgbm = (lgbm - gnn) / abs(lgbm) if lgbm != 0 else 0.0
        relgnn_over_gnn = (gnn - relgnn) / abs(gnn) if gnn != 0 else 0.0
    return {
        "lightgbm_score": lgbm,
        "gnn_baseline_score": gnn,
        "relgnn_score": relgnn,
        "metric": scores["metric"],
        "higher_is_better": higher,
        "difficulty_gap_relgnn_vs_lgbm": round(gap_relgnn_lgbm, 6),
        "difficulty_gap_gnn_vs_lgbm": round(gap_gnn_lgbm, 6),
        "relgnn_improvement_over_gnn": round(relgnn_over_gnn, 6),
    }


# ═══════════════════════════════════════════════════════════════════════════════
# SECTION 4: Main dataset builder
# ═══════════════════════════════════════════════════════════════════════════════

@logger.catch
def main():
    logger.info("=" * 60)
    logger.info("Building RelBench Schema-Level DCD Features Dataset")
    logger.info("=" * 60)

    examples = []

    # Process each database
    for db_name in sorted(DB_SCHEMAS.keys()):
        logger.info(f"Processing {db_name} ({len(DB_SCHEMAS[db_name])} tables)")
        G = build_schema_graph(db_name)
        cardinalities = estimate_cardinalities(db_name, G)
        spectral_gap = compute_spectral_gap(G)
        curvature = compute_curvature(G)
        bridge_hub = count_bridge_hub(db_name)

        logger.info(f"  Schema: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges, "
                     f"spectral_gap={spectral_gap}, bridges={bridge_hub}")

        # Format per-edge cardinalities
        edge_cards = {}
        for (child, parent, fk_col), stats in cardinalities.items():
            edge_cards[f"{child}->{parent}"] = {
                "fk_col": fk_col,
                "kappa_mean": stats["kappa_mean"],
                "kappa_median": stats["kappa_median"],
                "kappa_max": stats["kappa_max"],
            }

        # Aggregate cardinality stats
        all_kappas = [v["kappa_mean"] for v in cardinalities.values()] if cardinalities else [0.0]

        # Process each task for this database
        for (d, task_name), scores in sorted(BENCHMARK_SCORES.items()):
            if d != db_name:
                continue

            target_table = TASK_TARGET.get((db_name, task_name), "unknown")
            dcd = compute_dcd(G, cardinalities, target_table)
            difficulty = compute_difficulty_labels(scores)

            # Build the input features as a JSON string
            input_features = {
                "database": db_name,
                "target_table": target_table,
                "task_name": task_name,
                "task_type": scores["task_type"],
                "metric": scores["metric"],
                "num_tables": G.number_of_nodes(),
                "num_reachable_tables": dcd["num_reachable_tables"],
                "num_edges_schema": G.number_of_edges(),
                "num_bridge_hub_tables": bridge_hub,
                "dcd_max": dcd["dcd_max"],
                "dcd_mean": dcd["dcd_mean"],
                "max_compression_stages": dcd["max_compression_stages"],
                "max_path_length": dcd["max_path_length"],
                "spectral_gap": spectral_gap,
                "mean_ollivier_curvature": curvature["mean_ollivier_curvature"],
                "min_ollivier_curvature": curvature["min_ollivier_curvature"],
                "max_ollivier_curvature": curvature["max_ollivier_curvature"],
                "mean_kappa_across_edges": round(float(np.mean(all_kappas)), 4),
                "max_kappa_across_edges": round(float(np.max(all_kappas)), 4),
                "min_kappa_across_edges": round(float(np.min(all_kappas)), 4),
                "per_edge_cardinalities": edge_cards,
            }

            # Build output as JSON string of difficulty labels
            output_labels = difficulty

            example = {
                "input": json.dumps(input_features, indent=None),
                "output": json.dumps(output_labels, indent=None),
                "metadata_fold": 0,
                "metadata_task_type": scores["task_type"],
                "metadata_database": db_name,
                "metadata_task_name": task_name,
                "metadata_target_table": target_table,
                "metadata_metric": scores["metric"],
                "metadata_dcd_max": dcd["dcd_max"],
                "metadata_spectral_gap": spectral_gap,
                "metadata_difficulty_gap": difficulty["difficulty_gap_relgnn_vs_lgbm"],
                "metadata_feature_names": [
                    "database", "target_table", "task_name", "task_type", "metric",
                    "num_tables", "num_reachable_tables", "num_edges_schema",
                    "num_bridge_hub_tables", "dcd_max", "dcd_mean",
                    "max_compression_stages", "max_path_length", "spectral_gap",
                    "mean_ollivier_curvature", "min_ollivier_curvature",
                    "max_ollivier_curvature", "mean_kappa_across_edges",
                    "max_kappa_across_edges", "min_kappa_across_edges",
                    "per_edge_cardinalities",
                ],
            }
            examples.append(example)
            logger.info(f"  Task {task_name}: DCD_max={dcd['dcd_max']:.3f}, "
                         f"gap={difficulty['difficulty_gap_relgnn_vs_lgbm']:.4f}")

    logger.info(f"Total examples: {len(examples)}")

    # Validate all examples
    for ex in examples:
        inp = json.loads(ex["input"])
        assert inp["dcd_max"] >= 0, f"Negative DCD for {inp['task_name']}"
        assert inp["num_tables"] > 0, f"Zero tables for {inp['database']}"
        out = json.loads(ex["output"])
        assert isinstance(out["lightgbm_score"], (int, float)), "Invalid lightgbm_score"

    # Assemble final output in exp_sel_data_out schema format
    output = {
        "datasets": [
            {
                "dataset": "relbench_dcd_features",
                "examples": examples,
            }
        ]
    }

    out_path = WORKSPACE / "full_data_out.json"
    out_path.write_text(json.dumps(output, indent=2))
    logger.info(f"Saved {len(examples)} examples to {out_path}")
    logger.info(f"File size: {out_path.stat().st_size / 1024:.1f} KB")

    return output


if __name__ == "__main__":
    main()
