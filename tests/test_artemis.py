"""Tests pour la base plein texte ArtEmis (``pixplot/catalog/artemis.py``) et ses routes API."""

from __future__ import annotations

import csv
import json
import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

from pixplot.api.app import create_app
from pixplot.api.data import AtlasData
from pixplot.catalog.artemis import ARTEMIS_DB, ArtEmisStore, build_artemis_db


def _write_sample_csv(path: Path) -> None:
    rows = [
        {"art_style": "Impressionism", "painting": "monet_1", "emotion": "awe", "utterance": "The golden light over the water feels calm and luminous."},
        {"art_style": "Impressionism", "painting": "monet_1", "emotion": "contentment", "utterance": "A peaceful morning scene with soft reflections."},
        {"art_style": "Romanticism", "painting": "friedrich_1", "emotion": "sadness", "utterance": "A lonely figure watching a dark storm over the sea."},
        {"art_style": "Romanticism", "painting": "friedrich_1", "emotion": "fear", "utterance": "The storm clouds look threatening and cold."},
        {"art_style": "Baroque", "painting": "unmatched_1", "emotion": "anger", "utterance": "Should be ignored because not in catalog."},
    ]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["art_style", "painting", "emotion", "utterance"])
        w.writeheader()
        w.writerows(rows)


def test_build_and_search_artemis_db(tmp_path: Path):
    cat = tmp_path / "catalog.sqlite"
    conn = sqlite3.connect(cat)
    conn.execute("CREATE TABLE metadata (artwork_id INTEGER, key TEXT, value TEXT, source TEXT)")
    conn.executemany(
        "INSERT INTO metadata VALUES (?, 'wikiart_file', ?, 'test')",
        [(10, "Impressionism/monet_1"), (20, "Romanticism/friedrich_1")],
    )
    conn.commit()

    csv_path = tmp_path / "artemis.csv"
    _write_sample_csv(csv_path)
    db_path = tmp_path / ARTEMIS_DB
    info = build_artemis_db(conn, csv_path, db_path)
    conn.close()

    assert info["artworks"] == 2
    assert info["utterances"] == 4

    store = ArtEmisStore(tmp_path)
    assert store.has_db and store.available
    assert store.stats()["utterances"] == 4

    a10 = store.for_artwork(10)
    assert a10 is not None and a10["n"] == 2
    assert a10["counts"]["awe"] == 1
    assert a10["counts_fr"]["émerveillement"] == 1
    assert len(a10["utterances"]) == 2
    assert store.for_artwork(999) is None

    # Recherche plein texte (racinisation Porter + groupement par œuvre)
    res = store.search("storms")
    assert res["total_matches"] == 2
    assert len(res["results"]) == 1
    assert res["results"][0]["id"] == 20
    assert res["results"][0]["matches"] == 2

    # Filtre d'émotion en français
    res_fr = store.search("storm", emotion="peur")
    assert res_fr["total_matches"] == 1
    assert res_fr["results"][0]["emotion"] == "fear"

    # Requête avec ponctuation / caractères spéciaux FTS5 : ne plante jamais
    assert store.search("C++ / --- ()")["results"] == []


def test_artemis_json_fallback(tmp_path: Path):
    (tmp_path / "artemis.json").write_text(
        json.dumps({"5": {"n": 4, "counts": {"awe": 3, "sadness": 1}, "examples": [{"emotion": "awe", "text": "Great sky."}]}}),
        encoding="utf-8",
    )
    store = ArtEmisStore(tmp_path)
    assert store.available and not store.has_db
    a5 = store.for_artwork(5)
    assert a5 is not None and a5["n"] == 4 and a5["partial"] is True


def test_artemis_api_routes(atlas_env):
    s, _ = atlas_env
    conn = sqlite3.connect(s.catalog_path)
    aid = int(conn.execute("SELECT id FROM artworks WHERE status = 'ok' ORDER BY id LIMIT 1").fetchone()[0])
    conn.execute(
        "INSERT OR REPLACE INTO metadata(artwork_id, key, value, source) VALUES (?, 'wikiart_file', ?, 'test')",
        (aid, "Impressionism/monet_1"),
    )
    conn.commit()
    csv_path = s.data_dir / "sample_artemis.csv"
    _write_sample_csv(csv_path)
    build_artemis_db(conn, csv_path, s.data_dir / ARTEMIS_DB)
    conn.close()

    client = TestClient(create_app(AtlasData.load(s), local_only=False))
    st = client.get("/api/search/status").json()
    assert st["artemis"] is True and st["artemis_cards"] is True

    card = client.get(f"/api/artwork/{aid}/artemis").json()
    assert card["n"] == 2 and len(card["utterances"]) == 2

    srch = client.get("/api/search/artemis", params={"q": "golden light"}).json()
    assert srch["total_matches"] == 1
    assert srch["results"][0]["id"] == aid
    assert "label" in srch["results"][0] and "cluster" in srch["results"][0]
