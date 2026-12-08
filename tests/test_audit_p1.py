"""Tests des corrections P1 (sécurité, intégrité et cas limites) sur le petit corpus synthétique."""

from __future__ import annotations

import json
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

pytest.importorskip("fastapi")
pytest.importorskip("faiss")
pytest.importorskip("umap")

from fastapi.testclient import TestClient  # noqa: E402

from pixplot.analysis import communities, order, pairbench, review, spacemaps  # noqa: E402
from pixplot.analysis.layout import cluster_hdbscan, reduce_pca  # noqa: E402
from pixplot.api.app import create_app  # noqa: E402
from pixplot.api.data import AtlasData  # noqa: E402
from pixplot.catalog import artemis, wikiart_names  # noqa: E402
from pixplot.catalog.ingest import thumb_path  # noqa: E402
from pixplot.imageio import open_image  # noqa: E402
from pixplot.index import textzones  # noqa: E402
from pixplot.runs import create_run, list_runs  # noqa: E402


@pytest.fixture(scope="module")
def audit_client(atlas_env):
    s, _ = atlas_env
    data = AtlasData.load(s)
    return TestClient(create_app(data)), data


# ------------------------------------------------------------------ 1. CSRF Origin: null
def test_csrf_rejects_origin_null(audit_client):
    c, _ = audit_client
    for bad_origin in ("null", "NULL", " null ", "", "https://evil.example"):
        r = c.post("/api/notebook", json={"kind": "note", "title": "csrf"}, headers={"origin": bad_origin})
        assert r.status_code == 403, f"Origin={bad_origin!r} aurait dû être refusé"
    # Même machine + même origine : autorisé
    ok = c.post("/api/notebook", json={"kind": "note", "title": "légitime"}, headers={"origin": "http://testserver"})
    assert ok.status_code == 200
    entry_id = ok.json()["id"]
    # DELETE avec Origin: null refusé, puis nettoyage légitime
    assert c.delete(f"/api/notebook/{entry_id}", headers={"origin": "null"}).status_code == 403
    assert c.delete(f"/api/notebook/{entry_id}", headers={"origin": "http://testserver"}).status_code == 200


# ------------------------------------------------------------------ 2. Traversée de chemin {space}
def test_space_path_traversal_blocked(audit_client):
    c, data = audit_client
    # Sous Windows, %5C est décodé en '\' dans le paramètre de route {space}
    for payload in ("..%5Ccoords", "..%5C..%5Cids", "a\\b", "foo.bar"):
        assert c.get(f"/api/layout/{payload}").status_code == 400
        assert c.get(f"/api/communities/{payload}").status_code == 400
    # Un nom syntaxiquement sain mais absent reste en 404
    assert c.get("/api/layout/regard_inexistant").status_code == 404
    assert c.get("/api/communities/regard_inexistant").status_code == 404
    # Défense en profondeur au niveau des chargeurs Python
    assert spacemaps.load_space_map(data.analysis, "..\\coords") is None
    assert communities.load(data.analysis, "..\\clusters") is None


# ------------------------------------------------------------------ 3. Écritures atomiques et verrous
def test_pairs_and_review_log_concurrent_atomic(tmp_path: Path):
    pairs_file = tmp_path / "bench" / "pairs.csv"
    log_file = tmp_path / "bench" / "review_log.csv"

    def add_one(i: int) -> None:
        pairbench.add_pair(pairs_file, pairbench.Pair(1, i + 2, "meme_sujet", "annotée", "validée"))

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(add_one, range(24)))

    loaded = pairbench.load_pairs(pairs_file)
    assert len(loaded) == 24
    assert {p.b for p in loaded} == set(range(2, 26))
    assert not list(pairs_file.parent.glob("*.tmp"))

    def log_one(i: int) -> None:
        review.log_decision(log_file, 10, i + 20, "pas de lien", "test")

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(log_one, range(20)))

    rows = review.load_log(log_file)
    assert len(rows) == 20
    review.unlog(log_file, 10, 25)
    assert len(review.load_log(log_file)) == 19
    assert not list(log_file.parent.glob("*.tmp"))


def test_atomic_save_npy_helpers(tmp_path: Path):
    arr_ordre = np.array([[0.5, 0.2], [0.9, 0.1]], dtype=np.float32)
    p_ordre = tmp_path / "ordre.npy"
    order._atomic_save_npy(p_ordre, arr_ordre)
    assert np.array_equal(np.load(p_ordre), arr_ordre)

    arr_done = np.array([True, False, True], dtype=bool)
    p_done = tmp_path / "done.npy"
    textzones._atomic_save_npy(p_done, arr_done)
    assert np.array_equal(np.load(p_done), arr_done)
    assert not list(tmp_path.glob("*.tmp"))


# ------------------------------------------------------------------ 4. list_runs sur manifest corrompu
def test_list_runs_ignores_corrupted_manifest(tmp_path: Path):
    runs_dir = tmp_path / "runs"
    good = create_run("analysis", "ok_run", {"k": 3}, runs_dir=runs_dir)
    good.complete(count=10)

    bad_json = runs_dir / "analysis" / "corrupted_20261201-000000"
    bad_json.mkdir(parents=True)
    (bad_json / "manifest.json").write_text("{json tronqué", encoding="utf-8")

    incomplete = runs_dir / "analysis" / "incomplete_20261201-000001"
    incomplete.mkdir(parents=True)
    (incomplete / "manifest.json").write_text(json.dumps({"stage": "analysis"}), encoding="utf-8")

    with pytest.warns(RuntimeWarning, match="manifest.json"):
        found = list_runs("analysis", runs_dir=runs_dir)
    assert [r.id for r in found] == [good.id]


# ------------------------------------------------------------------ 5. Unification émotion "excitement"
def test_artemis_emotion_excitement_unified(tmp_path: Path):
    assert wikiart_names.EMOTIONS_FR is artemis.EMOTIONS_FR
    assert artemis.EMOTIONS_FR["excitement"] == "excitation"

    # Vérifie que la recherche ArtEmis accepte anglais, français canonique et alias « enthousiasme »
    cat = sqlite3.connect(":memory:")
    cat.execute("CREATE TABLE metadata (artwork_id INTEGER, key TEXT, value TEXT, source TEXT)")
    cat.execute("INSERT INTO metadata VALUES (1, 'wikiart_file', 'Baroque/peintre_tableau', 'test')")
    csv_path = tmp_path / "artemis.csv"
    csv_path.write_text(
        "art_style,painting,emotion,utterance,repetition\n"
        "Baroque,peintre_tableau,excitement,Vibrant red colors make this scene energetic,1\n",
        encoding="utf-8",
    )
    db_path = tmp_path / artemis.ARTEMIS_DB
    artemis.build_artemis_db(cat, csv_path, db_path)
    # Réécriture atomique sur base existante
    artemis.build_artemis_db(cat, csv_path, db_path)
    cat.close()

    store = artemis.ArtEmisStore(tmp_path)
    for emo in ("excitement", "excitation", "enthousiasme"):
        res = store.search("vibrant", emotion=emo)
        assert res["emotion"] == "excitement"
        assert len(res["results"]) == 1
        assert res["results"][0]["emotion_fr"] == "excitation"


# ------------------------------------------------------------------ 6. Cas limites (petit corpus, EXIF, MCP)
def test_small_corpus_pca_and_hdbscan():
    rng = np.random.default_rng(0)
    # 1 seule œuvre : reduce_pca ne doit pas planter
    one = rng.standard_normal((1, 16)).astype(np.float32)
    assert reduce_pca(one, dims=8).shape == (1, 8)
    # 10 œuvres : HDBSCAN avec UMAP intermédiaire ne doit ni planter ni demander n_components >= N
    small = rng.standard_normal((10, 32)).astype(np.float32)
    Z = reduce_pca(small, dims=64)
    h = cluster_hdbscan(Z)
    assert h.shape == (10,)


def test_open_image_handles_corrupted_exif(tmp_path: Path):
    # Fabrique un JPEG valide puis injecte un segment APP1 Exif invalide
    p = tmp_path / "bad_exif.jpg"
    Image.new("RGB", (32, 24), (120, 80, 40)).save(p, format="JPEG")
    raw = p.read_bytes()
    bad_app1 = b"\xff\xe1\x00\x10Exif\x00\x00INVALID!!"
    p.write_bytes(raw[:2] + bad_app1 + raw[2:])

    im = open_image(p, target=64)
    assert im.mode == "RGB" and im.size == (32, 24)


def test_mcp_missing_thumbnail_fallback_and_clean_error(atlas_env, monkeypatch):
    pytest.importorskip("mcp")
    from pixplot.mcp.server import create_server

    s, _ = atlas_env
    data = AtlasData.load(s)
    server = create_server(data)
    tools = {t.name: t.fn for t in server._tool_manager.list_tools()}

    aid = int(data.ids[0])
    aid2 = int(data.ids[1])
    t1024 = thumb_path(s.thumbs_dir, aid, 1024)
    backup_1024 = t1024.read_bytes()
    try:
        t1024.unlink()
        # Repli sur la vignette 256 px ou l'originale : view_artwork et compare_artworks réussissent
        res_view = tools["view_artwork"](artwork_id=aid)
        assert len(res_view) == 2
        res_cmp = tools["compare_artworks"](artwork_ids=[aid, aid2])
        assert len(res_cmp) == 3

        # Si aucune image (ni vignettes ni originale) n'est accessible : ValueError propre
        t256 = thumb_path(s.thumbs_dir, aid, 256)
        backup_256 = t256.read_bytes()
        try:
            t256.unlink()
            monkeypatch.setattr(data, "original_path", lambda i: None if i == aid else data.original_path(i))
            with pytest.raises(ValueError, match="introuvable"):
                tools["view_artwork"](artwork_id=aid)
        finally:
            t256.write_bytes(backup_256)
    finally:
        t1024.write_bytes(backup_1024)
