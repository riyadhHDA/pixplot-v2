"""Tests de la formule Rocchio et du banc simulé (`pixplot pairs rocchio`)."""

from __future__ import annotations

import json

import numpy as np
import pytest

from pixplot.analysis.pairbench import Pair, add_pair, pairs_path
from pixplot.analysis.rocchio import (
    criterion_for_query,
    paired_bootstrap_rocchio,
    rocchio_query,
    run_rocchio_bench,
    split_pairs,
)


def test_rocchio_query_direction_et_norme():
    q = np.array([1.0, 0.0, 0.0], dtype=np.float32)
    pos = np.array([[0.0, 1.0, 0.0]], dtype=np.float32)
    neg = np.array([[0.0, 0.0, 1.0]], dtype=np.float32)

    q_only = rocchio_query(q)
    assert np.allclose(q_only, q)
    assert np.isclose(np.linalg.norm(q_only), 1.0, atol=1e-6)

    q_ref = rocchio_query(q, pos=pos, neg=neg, alpha=1.0, beta=0.75, gamma=0.5)
    assert np.isclose(np.linalg.norm(q_ref), 1.0, atol=1e-6)
    # Se rapproche de pos (composante y > 0) et s'éloigne de neg (composante z < 0)
    assert q_ref[1] > 0.0
    assert q_ref[2] < 0.0
    assert float(q_ref @ pos[0]) > float(q @ pos[0])
    assert float(q_ref @ neg[0]) < float(q @ neg[0])


def test_rocchio_query_multi_depart_et_annulation():
    seeds = np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32)
    q_m = rocchio_query(seeds)
    assert np.allclose(q_m, np.array([1.0, 1.0]) / np.sqrt(2), atol=1e-6)

    # Annulation exacte (q - q = 0) : repli propre sur q normalisé
    q = np.array([1.0, 0.0], dtype=np.float32)
    q_zero = rocchio_query(q, neg=np.array([[1.0, 0.0]], dtype=np.float32), alpha=1.0, beta=0.0, gamma=1.0)
    assert np.allclose(q_zero, q, atol=1e-6)

    with pytest.raises(ValueError):
        rocchio_query(np.zeros((0, 3), dtype=np.float32))


def test_criterion_et_split_pairs():
    assert criterion_for_query("meme_main", {"artist": "Monet", "style": "Imp"}) == ("artist", "Monet")
    assert criterion_for_query("meme_main", {"artist": "Unknown Artist"}) is None
    assert criterion_for_query("meme_facture", {"style": "Fauvism"}) == ("style", "Fauvism")
    assert criterion_for_query("meme_sujet", {"genre": "portrait", "style": "Baroque"}) == ("genre", "portrait")
    assert criterion_for_query("meme_sujet", {"genre": "Unknown Genre", "style": "Baroque"}) == ("style", "Baroque")
    assert criterion_for_query("temoin", {"artist": "A", "style": "S", "genre": "G"}) is None

    ps = [Pair(i, i + 100, "meme_main", "métadonnées", "validée") for i in range(10)]
    ps += [Pair(i, i + 200, "meme_sujet", "annotée", "validée") for i in range(6)]
    tune, test = split_pairs(ps, seed=0)
    assert len(tune) == 8 and len(test) == 8
    assert {(p.a, p.b) for p in tune}.isdisjoint({(p.a, p.b) for p in test})


def test_paired_bootstrap_rocchio():
    pair_ids = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4]
    before = np.array([50, 60, 40, 55, 70, 65, 45, 50, 80, 75], dtype=np.int64)
    rocchio = np.array([10, 12, 8, 15, 20, 18, 9, 11, 25, 22], dtype=np.int64)
    control = np.array([52, 58, 44, 54, 68, 67, 46, 51, 78, 76], dtype=np.int64)
    st = paired_bootstrap_rocchio(pair_ids, before, rocchio, control, n_corpus=100, n_boot=400, seed=0)
    assert st["n_pairs"] == 5 and st["n_queries"] == 10
    assert st["vs_before"]["centile"]["diff"] > 0.3
    assert st["vs_before"]["centile"]["excludes_zero"] is True
    assert st["vs_control"]["centile"]["excludes_zero"] is True
    assert st["rocchio"]["improved_share"] == 1.0


def test_rocchio_bench_et_cli_sur_corpus_synthetique(atlas_env):
    from pixplot.api.data import AtlasData
    from pixplot.catalog import db
    from pixplot.catalog.metadata import get_metadata
    from pixplot.cli import main

    s, _ = atlas_env
    data = AtlasData.load(s)
    ids = [int(i) for i in data.ids]
    conn = db.connect(s.catalog_path)
    meta = get_metadata(conn, ids)
    conn.close()

    # Crée des paires validées de même artiste (meme_main) et même style (meme_facture)
    by_artist: dict[str, list[int]] = {}
    for i in ids:
        by_artist.setdefault(meta[i]["artist"], []).append(i)
    p_csv = pairs_path(s)
    pairs_list = []
    for art_ids in by_artist.values():
        for k in range(0, len(art_ids) - 1, 2):
            p = Pair(art_ids[k], art_ids[k + 1], "meme_main", "annotée", "validée")
            add_pair(p_csv, p)
            pairs_list.append(p)

    # Banc direct avec min_init_rank=1 pour exercer toute la chaîne sur 18 œuvres
    rep = run_rocchio_bench(
        data.spaces, ids, pairs_list, meta,
        rounds=2, top_k=5, min_init_rank=1, n_boot=100, seed=0,
        grid=((1.0, 0.75, 0.25), (1.0, 1.0, 0.5)),
    )
    assert rep["n_pairs_total"] == len(pairs_list)
    assert rep["spaces"]
    first_space = next(iter(rep["spaces"].values()))
    assert first_space["n_test_queries"] > 0
    assert "1" in first_space["rounds"] and "2" in first_space["rounds"]

    # Commande CLI `pixplot pairs rocchio`
    rc = main(["--data", str(s.data_dir), "pairs", "rocchio", "--rounds", "2", "--boot", "100"])
    assert rc == 0
    reports = list((s.data_dir / "bench" / "rocchio").glob("rocchio_report_*.json"))
    assert len(reports) >= 1
    saved = json.loads(reports[-1].read_text(encoding="utf-8"))
    assert saved["rounds"] == 2


def test_api_refine_route(atlas_env):
    from fastapi.testclient import TestClient
    from pixplot.api.app import create_app
    from pixplot.api.data import AtlasData

    s, _ = atlas_env
    client = TestClient(create_app(AtlasData.load(s)))
    m = client.get("/api/map").json()
    ids = m["ids"]
    seed_id = ids[0]
    art = client.get(f"/api/artwork/{seed_id}").json()
    neigh_ids = [n["id"] for n in art["neighbors"]]
    assert len(neigh_ids) >= 3

    # Appel standard (anglais)
    r = client.post("/api/refine", json={
        "ids": [seed_id],
        "space": art["space"],
        "relevant": [neigh_ids[-1]],
        "irrelevant": [neigh_ids[0]],
        "k": 10,
    })
    assert r.status_code == 200
    body = r.json()
    assert body["space"] == art["space"]
    assert "piste" in body["note"].lower()
    returned_ids = [n["id"] for n in body["neighbors"]]
    assert seed_id not in returned_ids
    assert neigh_ids[0] not in returned_ids
    assert len(returned_ids) <= 10

    # Alias français (regard, pertinentes, non_pertinentes)
    r_fr = client.post("/api/refine", json={
        "ids": [seed_id],
        "regard": "couleur",
        "pertinentes": [neigh_ids[1]],
        "non_pertinentes": [neigh_ids[0]],
        "k": 5,
    })
    assert r_fr.status_code == 200
    assert r_fr.json()["space"] == "couleur"
    assert len(r_fr.json()["neighbors"]) == 5

    # Erreurs propres
    assert client.post("/api/refine", json={"ids": [seed_id], "space": "inexistant"}).status_code == 400
    assert client.post("/api/refine", json={"ids": [999999]}).status_code == 404

