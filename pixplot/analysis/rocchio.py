"""Re-classement interactif par rétroaction de pertinence (Rocchio).

Idée (Rocchio 1971 ; évalué sur WikiArt dans *Human-centric CBIR for the Visual Arts*,
arXiv 2612.03723) : l'historien affine une liste de voisines en marquant des œuvres
« plus comme celle-ci » (pertinentes) et « moins comme celle-ci » (non pertinentes).
La requête devient :

    q' = α · q + β · moyenne(pertinentes) − γ · moyenne(non pertinentes)

renormalisée à la norme L2 unité, dans le vecteur du regard choisi (forme, sujet,
couleur, touche), sans GPU.

Ce module contient :
- ``rocchio_query`` : la formule vectorielle pure ;
- le banc d'essai simulé ``run_rocchio_bench`` (``pixplot pairs rocchio``) : sur les
  paires validées dont la cible B est au-delà du rang 10, un utilisateur simulé marque
  les voisines du top 20 partageant le critère du type de paire (artiste / style / genre)
  pendant 1 à 3 tours, comparé à un témoin de marquages au hasard à effectifs égaux.
  Les poids (α, β, γ) sont réglés sur une moitié des paires et évalués sur l'autre, avec
  intervalles de confiance appariés par bootstrap sur les paires (même discipline que
  ``pairbench.py``).
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

import numpy as np

from .pairbench import Pair, _known, load_space_matrix, ranks_in_space

DEFAULT_SPACES = ("forme", "sujet", "couleur", "touche")
DEFAULT_ALPHA = 1.0
DEFAULT_BETA = 0.75
DEFAULT_GAMMA = 0.25

# Grille de réglage (α fixé à 1,0 car q' est normalisé L2 : seuls les rapports β/α et γ/α comptent).
DEFAULT_GRID: tuple[tuple[float, float, float], ...] = tuple(
    (1.0, b, g)
    for b in (0.25, 0.5, 0.75, 1.0, 1.5, 2.0)
    for g in (0.0, 0.15, 0.25, 0.5, 0.75)
)


def rocchio_query(
    q: np.ndarray,
    pos: np.ndarray | None = None,
    neg: np.ndarray | None = None,
    alpha: float = DEFAULT_ALPHA,
    beta: float = DEFAULT_BETA,
    gamma: float = DEFAULT_GAMMA,
) -> np.ndarray:
    """Calcule ``q' = α·q + β·moyenne(pos) − γ·moyenne(neg)`` normalisé L2 (float32).

    ``q`` peut être un vecteur 1D ``(D,)`` ou un ensemble de vecteurs de départ ``(M, D)``
    (auquel cas leur moyenne normalisée sert de requête initiale). Si ``q'`` est nul,
    renvoie ``q`` normalisé.
    """
    q_arr = np.asarray(q, dtype=np.float32)
    if q_arr.ndim == 2:
        if len(q_arr) == 0:
            raise ValueError("La requête initiale ne peut pas être vide")
        q_vec = q_arr.mean(axis=0)
    else:
        q_vec = q_arr.copy()
    q_norm = float(np.linalg.norm(q_vec))
    if q_norm > 1e-12:
        q_vec = q_vec / q_norm

    v = float(alpha) * q_vec
    if pos is not None:
        pos_arr = np.asarray(pos, dtype=np.float32)
        if pos_arr.ndim == 1 and pos_arr.size > 0:
            pos_arr = pos_arr[None, :]
        if pos_arr.ndim == 2 and len(pos_arr) > 0:
            v = v + float(beta) * pos_arr.mean(axis=0)
    if neg is not None:
        neg_arr = np.asarray(neg, dtype=np.float32)
        if neg_arr.ndim == 1 and neg_arr.size > 0:
            neg_arr = neg_arr[None, :]
        if neg_arr.ndim == 2 and len(neg_arr) > 0:
            v = v - float(gamma) * neg_arr.mean(axis=0)

    norm = float(np.linalg.norm(v))
    if norm <= 1e-12:
        return q_vec.astype(np.float32, copy=False)
    return (v / norm).astype(np.float32, copy=False)


def criterion_for_query(pair_type: str, target_meta: dict) -> tuple[str, str] | None:
    """Attribut de métadonnée utilisé par l'utilisateur simulé pour juger une voisine.

    - ``meme_main`` : même artiste que la cible B ;
    - ``meme_facture``, ``meme_palette`` : même style que la cible B ;
    - ``meme_sujet``, ``meme_motif``, ``meme_composition``, ``filiation``, ``meme_geste`` :
      même genre que B s'il est renseigné, sinon même style ;
    - ``temoin`` : ignoré (aucune ressemblance attendue).
    """
    if pair_type == "temoin":
        return None
    if pair_type == "meme_main":
        v = target_meta.get("artist")
        return ("artist", v) if _known(v) else None
    if pair_type in ("meme_facture", "meme_palette"):
        v = target_meta.get("style")
        return ("style", v) if _known(v) else None
    g = target_meta.get("genre")
    if _known(g):
        return ("genre", g)
    st = target_meta.get("style")
    if _known(st):
        return ("style", st)
    return None


def split_pairs(pairs: list[Pair], seed: int = 0) -> tuple[list[Pair], list[Pair]]:
    """Partage 50/50 stratifié par ``(origin, type)`` au niveau des **paires** (jamais
    entre les deux sens A→B et B→A d'une même paire)."""
    rng = np.random.default_rng(seed)
    groups: dict[tuple[str, str], list[Pair]] = defaultdict(list)
    for p in pairs:
        groups[(p.origin, p.type)].append(p)
    tune: list[Pair] = []
    test: list[Pair] = []
    for key in sorted(groups):
        grp = list(groups[key])
        order = rng.permutation(len(grp))
        grp = [grp[i] for i in order]
        mid = len(grp) // 2
        if len(grp) == 1:
            test.extend(grp)
        else:
            tune.extend(grp[:mid])
            test.extend(grp[mid:])
    return tune, test


@dataclass
class _Query:
    row_a: int
    row_b: int
    pair_idx: int
    origin: str
    pair_type: str
    crit_key: str
    target_val: str


def _build_queries(
    pairs: list[Pair],
    row: dict[int, int],
    meta: dict[int, dict],
) -> list[_Query]:
    out: list[_Query] = []
    for pidx, p in enumerate(pairs):
        if p.type == "temoin" or p.a not in row or p.b not in row:
            continue
        for qa, qb in ((p.a, p.b), (p.b, p.a)):
            crit = criterion_for_query(p.type, meta.get(qb, {}))
            if crit is None:
                continue
            out.append(_Query(row[qa], row[qb], pidx, p.origin, p.type, crit[0], crit[1]))
    return out


def _ranks_for_vectors(
    X: np.ndarray,
    Q_vecs: np.ndarray,
    rows_a: np.ndarray,
    rows_b: np.ndarray,
    chunk: int = 256,
) -> np.ndarray:
    """Rang exact (1 = la plus proche) de ``rows_b`` pour les vecteurs de requête ``Q_vecs``,
    l'œuvre de départ ``rows_a`` étant exclue."""
    out = np.empty(len(Q_vecs), dtype=np.int64)
    for s in range(0, len(Q_vecs), chunk):
        e = min(s + chunk, len(Q_vecs))
        ra, rb = rows_a[s:e], rows_b[s:e]
        Sim = Q_vecs[s:e] @ X.T
        tgt = Sim[np.arange(e - s), rb][:, None]
        Sim[np.arange(e - s), ra] = -np.inf
        out[s:e] = (Sim > tgt).sum(axis=1) + 1
    return out


def _top_k_candidates(
    X: np.ndarray,
    Q_vecs: np.ndarray,
    rows_a: np.ndarray,
    rows_b: np.ndarray,
    top_k: int = 20,
    chunk: int = 256,
) -> list[list[int]]:
    """Renvoie les ``top_k`` voisines (indices de lignes dans ``X``) pour chaque requête,
    en excluant l'œuvre de départ ``rows_a`` et la cible ``rows_b`` (jamais divulguée)."""
    N = len(X)
    k_fetch = min(N - 1, top_k + 2)
    out: list[list[int]] = []
    for s in range(0, len(Q_vecs), chunk):
        e = min(s + chunk, len(Q_vecs))
        Sim = Q_vecs[s:e] @ X.T
        for j in range(e - s):
            ra = int(rows_a[s + j])
            rb = int(rows_b[s + j])
            Sim[j, ra] = -np.inf
            if k_fetch <= 0:
                out.append([])
                continue
            if k_fetch < N:
                idx = np.argpartition(Sim[j], -k_fetch)[-k_fetch:]
            else:
                idx = np.arange(N)
            idx = idx[np.argsort(Sim[j, idx])[::-1]]
            cands = [int(c) for c in idx if int(c) != ra and int(c) != rb][:top_k]
            out.append(cands)
    return out


def _tune_grid(
    X: np.ndarray,
    queries: list[_Query],
    attr_arrays: dict[str, np.ndarray],
    grid: tuple[tuple[float, float, float], ...],
    top_k: int = 20,
) -> tuple[tuple[float, float, float], list[dict]]:
    """Règle (α, β, γ) sur les requêtes de calibration (tour 1, top-20 précalculé une fois)."""
    if not queries:
        return (DEFAULT_ALPHA, DEFAULT_BETA, DEFAULT_GAMMA), []
    N = len(X)
    ra = np.array([q.row_a for q in queries], dtype=np.int64)
    rb = np.array([q.row_b for q in queries], dtype=np.int64)
    orig = X[ra]
    cands_list = _top_k_candidates(X, orig, ra, rb, top_k=top_k)

    # Précalcule les centroïdes pos / neg au tour 1 pour chaque requête
    D = X.shape[1]
    pos_mean = np.zeros((len(queries), D), dtype=np.float32)
    neg_mean = np.zeros((len(queries), D), dtype=np.float32)
    has_pos = np.zeros(len(queries), dtype=bool)
    has_neg = np.zeros(len(queries), dtype=bool)
    for i, (q, cands) in enumerate(zip(queries, cands_list)):
        arr = attr_arrays[q.crit_key]
        pos = [c for c in cands if arr[c] == q.target_val]
        neg = [c for c in cands if arr[c] != q.target_val]
        if pos:
            pos_mean[i] = X[pos].mean(axis=0)
            has_pos[i] = True
        if neg:
            neg_mean[i] = X[neg].mean(axis=0)
            has_neg[i] = True

    best_params = (DEFAULT_ALPHA, DEFAULT_BETA, DEFAULT_GAMMA)
    best_centile = -1.0
    table: list[dict] = []
    denom = max(N - 2, 1)
    for alpha, beta, gamma in grid:
        V = alpha * orig
        if beta != 0.0:
            V = V + (beta * pos_mean) * has_pos[:, None]
        if gamma != 0.0:
            V = V - (gamma * neg_mean) * has_neg[:, None]
        norms = np.linalg.norm(V, axis=1, keepdims=True)
        V = np.where(norms > 1e-12, V / np.maximum(norms, 1e-12), orig).astype(np.float32)
        ranks = _ranks_for_vectors(X, V, ra, rb)
        centile = float(1.0 - ((ranks - 1) / denom).mean())
        med = float(np.median(ranks))
        r10 = float((ranks <= 10).mean())
        table.append({"alpha": alpha, "beta": beta, "gamma": gamma,
                      "centile": round(centile, 5), "median_rank": med, "r10": round(r10, 5)})
        if centile > best_centile:
            best_centile = centile
            best_params = (alpha, beta, gamma)
    return best_params, table


def simulate_rounds(
    X: np.ndarray,
    queries: list[_Query],
    init_ranks: np.ndarray,
    attr_arrays: dict[str, np.ndarray],
    alpha: float,
    beta: float,
    gamma: float,
    rounds: int = 3,
    top_k: int = 20,
    control: bool = False,
    seed: int = 0,
) -> tuple[dict[int, np.ndarray], dict]:
    """Simule ``rounds`` tours de Rocchio (ou témoin hasard à effectifs égaux) sur ``queries``."""
    rng = np.random.default_rng(seed)
    ra = np.array([q.row_a for q in queries], dtype=np.int64)
    rb = np.array([q.row_b for q in queries], dtype=np.int64)
    orig = X[ra].copy()
    cur = orig.copy()
    pos_sets: list[set[int]] = [set() for _ in queries]
    neg_sets: list[set[int]] = [set() for _ in queries]
    out_ranks: dict[int, np.ndarray] = {0: init_ranks.copy()}
    feedback_stats: dict[int, dict] = {}

    for rd in range(1, rounds + 1):
        cands_list = _top_k_candidates(X, cur, ra, rb, top_k=top_k)
        new_vecs = np.empty_like(cur)
        for i, (q, cands) in enumerate(zip(queries, cands_list)):
            arr = attr_arrays[q.crit_key]
            true_pos = [c for c in cands if arr[c] == q.target_val]
            if control:
                # Témoin : mêmes effectifs (n_+, n_-) tirés au hasard dans le top-20
                perm = [cands[k] for k in rng.permutation(len(cands))]
                n_pos = len(true_pos)
                chosen_pos = perm[:n_pos]
                chosen_neg = perm[n_pos:]
            else:
                chosen_pos = true_pos
                chosen_neg = [c for c in cands if arr[c] != q.target_val]
            for c in chosen_pos:
                pos_sets[i].add(c)
                neg_sets[i].discard(c)
            for c in chosen_neg:
                if c not in pos_sets[i]:
                    neg_sets[i].add(c)
            p_mat = X[list(pos_sets[i])] if pos_sets[i] else None
            n_mat = X[list(neg_sets[i])] if neg_sets[i] else None
            new_vecs[i] = rocchio_query(orig[i], p_mat, n_mat, alpha=alpha, beta=beta, gamma=gamma)
        out_ranks[rd] = _ranks_for_vectors(X, new_vecs, ra, rb)
        cur = new_vecs
        feedback_stats[rd] = {
            "mean_pos": round(float(np.mean([len(s) for s in pos_sets])), 2) if pos_sets else 0.0,
            "mean_neg": round(float(np.mean([len(s) for s in neg_sets])), 2) if neg_sets else 0.0,
            "any_pos_share": round(float(np.mean([len(s) > 0 for s in pos_sets])), 4) if pos_sets else 0.0,
        }
    return out_ranks, feedback_stats


def _summary_metrics(ranks: np.ndarray, n_corpus: int) -> dict:
    denom = max(n_corpus - 2, 1)
    return {
        "r10": float((ranks <= 10).mean()),
        "r100": float((ranks <= 100).mean()),
        "median_rank": float(np.median(ranks)),
        "centile": float(1.0 - ((ranks - 1) / denom).mean()),
    }


def paired_bootstrap_rocchio(
    pair_ids: list[int],
    ranks_before: np.ndarray,
    ranks_rocchio: np.ndarray,
    ranks_control: np.ndarray,
    n_corpus: int,
    n_boot: int = 2000,
    seed: int = 0,
    level: float = 0.95,
) -> dict:
    """Intervalles de confiance appariés par **bootstrap sur les paires** (Smucker et al.,
    CIKM 2007), même discipline que ``pairbench.bootstrap_report``.

    Compare Rocchio à « Avant » (tour 0) et au témoin hasard (mêmes effectifs).
    """
    n_q = len(pair_ids)
    if n_q == 0:
        return {"n_pairs": 0, "n_queries": 0}

    # Regroupe les requêtes par paire (1 ou 2 directions par paire)
    by_pair: dict[int, list[int]] = defaultdict(list)
    for i, pid in enumerate(pair_ids):
        by_pair[pid].append(i)
    groups = list(by_pair.values())
    n_pairs = len(groups)
    denom = max(n_corpus - 2, 1)

    c_bef = 1.0 - (ranks_before - 1) / denom
    c_roc = 1.0 - (ranks_rocchio - 1) / denom
    c_ctl = 1.0 - (ranks_control - 1) / denom

    # Moyennes par paire pour centile, R@10, R@100 et amélioration
    def _pair_means(arr: np.ndarray) -> np.ndarray:
        return np.array([arr[g].mean() for g in groups], dtype=np.float64)

    pm_c_bef, pm_c_roc, pm_c_ctl = _pair_means(c_bef), _pair_means(c_roc), _pair_means(c_ctl)
    pm_r10_roc = _pair_means((ranks_rocchio <= 10).astype(np.float64))
    pm_r10_ctl = _pair_means((ranks_control <= 10).astype(np.float64))
    pm_r100_bef = _pair_means((ranks_before <= 100).astype(np.float64))
    pm_r100_roc = _pair_means((ranks_rocchio <= 100).astype(np.float64))
    pm_r100_ctl = _pair_means((ranks_control <= 100).astype(np.float64))

    lo_q, hi_q = (1 - level) / 2 * 100, (1 + level) / 2 * 100
    rng = np.random.default_rng(seed)

    def _boot_diff(d: np.ndarray) -> dict:
        if len(d) < 2:
            v = float(d.mean()) if len(d) else 0.0
            return {"diff": v, "ci": [v, v], "p": 1.0, "excludes_zero": False}
        idx = rng.integers(len(d), size=(n_boot, len(d)))
        db = d[idx].mean(axis=1)
        lo, hi = float(np.percentile(db, lo_q)), float(np.percentile(db, hi_q))
        p_two = float(min(1.0, 2.0 * min((db <= 0).mean(), (db >= 0).mean())))
        return {
            "diff": float(d.mean()),
            "ci": [lo, hi],
            "p": p_two,
            "excludes_zero": bool(lo > 0.0 or hi < 0.0),
        }

    # Bootstrap apparié pour la réduction de rang médian (positif = Rocchio améliore le rang)
    def _boot_median_gain(r_ref: np.ndarray, r_new: np.ndarray) -> dict:
        if n_pairs < 2:
            g = float(np.median(r_ref) - np.median(r_new))
            return {"diff": g, "ci": [g, g], "p": 1.0, "excludes_zero": False}
        # Représentation par paire : pour les paires à 1 ou 2 requêtes, moyenne des rangs?
        # Non, on concatène les rangs des paires tirées (identique à bootstrap_report).
        # Pour vectoriser, on pad à 2 avec NaN si certaines paires n'ont qu'1 direction > 10.
        mat_ref = np.full((n_pairs, 2), np.nan, dtype=np.float64)
        mat_new = np.full((n_pairs, 2), np.nan, dtype=np.float64)
        for pi, g in enumerate(groups):
            for k, qi in enumerate(g[:2]):
                mat_ref[pi, k] = r_ref[qi]
                mat_new[pi, k] = r_new[qi]
        idx = rng.integers(n_pairs, size=(n_boot, n_pairs))
        b_ref = np.nanmedian(mat_ref[idx].reshape(n_boot, -1), axis=1)
        b_new = np.nanmedian(mat_new[idx].reshape(n_boot, -1), axis=1)
        db = b_ref - b_new
        lo, hi = float(np.percentile(db, lo_q)), float(np.percentile(db, hi_q))
        p_two = float(min(1.0, 2.0 * min((db <= 0).mean(), (db >= 0).mean())))
        return {
            "diff": float(np.median(r_ref) - np.median(r_new)),
            "ci": [lo, hi],
            "p": p_two,
            "excludes_zero": bool(lo > 0.0 or hi < 0.0),
        }

    return {
        "n_pairs": n_pairs,
        "n_queries": n_q,
        "before": _summary_metrics(ranks_before, n_corpus),
        "rocchio": {
            **_summary_metrics(ranks_rocchio, n_corpus),
            "improved_share": float((ranks_rocchio < ranks_before).mean()),
        },
        "control": {
            **_summary_metrics(ranks_control, n_corpus),
            "improved_share": float((ranks_control < ranks_before).mean()),
        },
        "vs_before": {
            "centile": _boot_diff(pm_c_roc - pm_c_bef),
            "r10": _boot_diff(pm_r10_roc),
            "r100": _boot_diff(pm_r100_roc - pm_r100_bef),
            "median_rank_gain": _boot_median_gain(ranks_before, ranks_rocchio),
        },
        "vs_control": {
            "centile": _boot_diff(pm_c_roc - pm_c_ctl),
            "r10": _boot_diff(pm_r10_roc - pm_r10_ctl),
            "r100": _boot_diff(pm_r100_roc - pm_r100_ctl),
            "median_rank_gain": _boot_median_gain(ranks_control, ranks_rocchio),
        },
    }


def run_rocchio_bench(
    spaces_obj,
    ids: list[int],
    pairs: list[Pair],
    meta: dict[int, dict],
    spaces: list[str] | None = None,
    rounds: int = 3,
    top_k: int = 20,
    min_init_rank: int = 11,
    n_boot: int = 2000,
    seed: int = 0,
    grid: tuple[tuple[float, float, float], ...] = DEFAULT_GRID,
) -> dict:
    """Exécute le banc d'essai Rocchio complet (réglage sur moitié 1, évaluation sur moitié 2)."""
    valid = [p for p in pairs if p.status == "validée" and p.type != "temoin"]
    tune_pairs, test_pairs = split_pairs(valid, seed=seed)
    if spaces is None:
        keys = [k for k in DEFAULT_SPACES if k in spaces_obj.runs] or list(spaces_obj.runs)
    else:
        keys = [k for k in spaces if k in spaces_obj.runs]

    report: dict = {
        "n_artworks": len(ids),
        "n_pairs_total": len(valid),
        "n_pairs_tune": len(tune_pairs),
        "n_pairs_test": len(test_pairs),
        "rounds": rounds,
        "top_k": top_k,
        "min_init_rank": min_init_rank,
        "n_boot": n_boot,
        "seed": seed,
        "spaces": {},
    }

    for key in keys:
        X, row = load_space_matrix(spaces_obj, key, ids)
        N = len(X)
        id_of_row = [i for i in ids if i in row]
        attr_arrays = {
            k: np.array([meta.get(i, {}).get(k, "") for i in id_of_row], dtype=object)
            for k in ("artist", "style", "genre")
        }

        # 1. Calibration (moitié 1) : filtre rang initial >= min_init_rank
        tune_q_all = _build_queries(tune_pairs, row, meta)
        if tune_q_all:
            ra_t = np.array([q.row_a for q in tune_q_all], dtype=np.int64)
            rb_t = np.array([q.row_b for q in tune_q_all], dtype=np.int64)
            r0_t = ranks_in_space(X, ra_t, rb_t)
            tune_q = [q for q, r in zip(tune_q_all, r0_t) if r >= min_init_rank]
        else:
            tune_q = []
        best_params, grid_table = _tune_grid(X, tune_q, attr_arrays, grid=grid, top_k=top_k)
        alpha, beta, gamma = best_params

        # 2. Évaluation hors échantillon (moitié 2)
        test_q_all = _build_queries(test_pairs, row, meta)
        if test_q_all:
            ra_e = np.array([q.row_a for q in test_q_all], dtype=np.int64)
            rb_e = np.array([q.row_b for q in test_q_all], dtype=np.int64)
            r0_e = ranks_in_space(X, ra_e, rb_e)
            keep = [i for i, r in enumerate(r0_e) if r >= min_init_rank]
            test_q = [test_q_all[i] for i in keep]
            init_r = r0_e[keep]
        else:
            test_q = []
            init_r = np.array([], dtype=np.int64)

        if not test_q:
            report["spaces"][key] = {
                "params": {"alpha": alpha, "beta": beta, "gamma": gamma},
                "n_tune_queries": len(tune_q),
                "n_test_queries": 0,
                "rounds": {},
            }
            del X
            continue

        roc_ranks, fb_stats = simulate_rounds(
            X, test_q, init_r, attr_arrays, alpha=alpha, beta=beta, gamma=gamma,
            rounds=rounds, top_k=top_k, control=False, seed=seed,
        )
        ctl_ranks, _ = simulate_rounds(
            X, test_q, init_r, attr_arrays, alpha=alpha, beta=beta, gamma=gamma,
            rounds=rounds, top_k=top_k, control=True, seed=seed + 1000,
        )

        # Agrégation par tour, par origine (annotée / métadonnées / toutes), et par type au dernier tour
        rounds_out: dict[str, dict] = {}
        for rd in range(1, rounds + 1):
            by_origin: dict[str, dict] = {}
            for orig_label, idxs in (
                ("toutes", list(range(len(test_q)))),
                ("annotée", [i for i, q in enumerate(test_q) if q.origin == "annotée"]),
                ("métadonnées", [i for i, q in enumerate(test_q) if q.origin == "métadonnées"]),
            ):
                if not idxs:
                    continue
                idx_arr = np.array(idxs, dtype=np.int64)
                by_origin[orig_label] = paired_bootstrap_rocchio(
                    [test_q[i].pair_idx for i in idxs],
                    init_r[idx_arr],
                    roc_ranks[rd][idx_arr],
                    ctl_ranks[rd][idx_arr],
                    n_corpus=N,
                    n_boot=n_boot,
                    seed=seed + rd,
                )
            rounds_out[str(rd)] = {
                "feedback": fb_stats[rd],
                "by_origin": by_origin,
            }

        # Détail par (origin, type) au dernier tour
        by_type: dict[str, dict] = {}
        type_groups: dict[tuple[str, str], list[int]] = defaultdict(list)
        for i, q in enumerate(test_q):
            type_groups[(q.origin, q.pair_type)].append(i)
        for (orig, ptype), idxs in sorted(type_groups.items()):
            idx_arr = np.array(idxs, dtype=np.int64)
            by_type[f"{ptype}|{orig}"] = paired_bootstrap_rocchio(
                [test_q[i].pair_idx for i in idxs],
                init_r[idx_arr],
                roc_ranks[rounds][idx_arr],
                ctl_ranks[rounds][idx_arr],
                n_corpus=N,
                n_boot=n_boot,
                seed=seed + 99,
            )

        report["spaces"][key] = {
            "params": {"alpha": alpha, "beta": beta, "gamma": gamma},
            "n_tune_queries": len(tune_q),
            "n_test_queries": len(test_q),
            "grid_top5": sorted(grid_table, key=lambda r: r["centile"], reverse=True)[:5],
            "rounds": rounds_out,
            "by_type_last_round": by_type,
        }
        del X
    return report
