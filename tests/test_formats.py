"""Les formats de fichiers décrits dans docs/FORMATS.fr.md et docs/FORMATS.md sont bien ceux que le
code écrit. Si ce test échoue, il faut soit corriger le code, soit mettre la doc à jour (et le
noter dans le CHANGELOG : un format qui change n'est plus stable)."""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

import numpy as np

from pixplot.analysis import pairbench
from pixplot.catalog.ingest import THUMB_FORMAT, THUMB_SIZES, thumb_path
from pixplot.notebook import KINDS, Notebook
from pixplot.runs import latest_run

DOCS = Path(__file__).resolve().parents[1] / "docs"
DOC_FR = (DOCS / "FORMATS.fr.md").read_text(encoding="utf-8")
DOC_EN = (DOCS / "FORMATS.md").read_text(encoding="utf-8")
MANIFEST_FIELDS = {"stage", "name", "status", "created", "params", "parent", "env"}


def _columns(db: Path, table: str) -> list[str]:
    with sqlite3.connect(db) as c:
        return [r[1] for r in c.execute(f"PRAGMA table_info({table})")]


def test_catalogue_conforme(atlas_env):
    from pixplot.catalog import places

    s, _ = atlas_env
    with sqlite3.connect(s.catalog_path) as c:  # la table des lieux naît au premier import de lieux
        places.ensure(c)
    for table in ("artworks", "metadata", "places"):
        cols = _columns(s.catalog_path, table)
        assert cols, table
        for col in cols:  # chaque colonne réelle est décrite, dans les deux langues
            assert f"`{col}`" in DOC_FR and f"`{col}`" in DOC_EN, (table, col)


def test_vignettes_conformes():
    p = thumb_path(Path("thumbs"), 41274, 256)
    assert p.as_posix() == "thumbs/256/0041/41274.webp" and "thumbs/256/0041/41274.webp" in DOC_FR
    assert THUMB_FORMAT == "webp" and tuple(THUMB_SIZES) == (64, 256, 1024)


def test_runs_conformes(atlas_env):
    s, n = atlas_env
    feats = latest_run("features", runs_dir=s.runs_dir)
    ana = latest_run("analysis", runs_dir=s.runs_dir)
    for run in (feats, ana):
        m = json.loads((Path(run.path) / "manifest.json").read_text(encoding="utf-8"))
        assert MANIFEST_FIELDS <= set(m) and m["status"] == "complete"
        assert re.fullmatch(r".+_\d{8}-\d{6}", Path(run.path).name)
    fp = Path(feats.path)
    assert np.load(fp / "ids.npy").dtype == np.int64
    g = np.load(fp / "global.npy")
    assert g.dtype == np.float16 and g.shape[0] == n
    assert np.load(fp / "status.npy").dtype == np.int8
    ap = Path(ana.path)
    expected = {"ids.npy": np.int64, "coords.npy": np.float32, "clusters.npy": np.int32,
                "neighbors.npy": np.int64, "neighbor_scores.npy": np.float32, "atypicality.npy": np.float32}
    for name, dtype in expected.items():
        arr = np.load(ap / name)
        assert arr.dtype == dtype and arr.shape[0] == n, name
        assert f"`{name}`" in DOC_FR and f"`{name}`" in DOC_EN
    # les voisines sont des identifiants d'œuvres (ou -1), pas des numéros de ligne
    ids = set(np.load(ap / "ids.npy").tolist()) | {-1}
    assert set(np.load(ap / "neighbors.npy").ravel().tolist()) <= ids


def test_paires_conformes():
    assert pairbench.FIELDS == ["a", "b", "type", "origin", "status", "source", "note"]
    assert "`a,b,type,origin,status,source,note`" in DOC_FR and "`a,b,type,origin,status,source,note`" in DOC_EN
    for t in pairbench.TYPES:
        assert f"`{t}`" in DOC_FR and f"`{t}`" in DOC_EN, t
    for st in pairbench.STATUSES:
        assert f"`{st}`" in DOC_FR and f"`{st}`" in DOC_EN, st
    versioned = Path(__file__).resolve().parents[1] / "bench" / "wikiart81k_pairs.csv"
    header = versioned.read_text(encoding="utf-8").splitlines()[0]
    assert f"`{header}`" in DOC_FR and f"`{header}`" in DOC_EN


def test_carnet_conforme(tmp_path):
    db = tmp_path / "notebook.sqlite"
    Notebook(db)
    for col in _columns(db, "entries"):
        assert f"`{col}`" in DOC_FR and f"`{col}`" in DOC_EN, col
    for k in KINDS:
        assert f"`{k}`" in DOC_FR and f"`{k}`" in DOC_EN, k


def test_artemis_conforme(tmp_path):
    from pixplot.catalog import db
    from pixplot.catalog.artemis import build_artemis_db

    cat = tmp_path / "catalog.sqlite"
    conn = db.connect(cat)
    conn.execute("INSERT INTO artworks (id, path, status) VALUES (1, 'a.jpg', 'ok')")
    conn.execute("INSERT INTO metadata (artwork_id, key, value, source) VALUES (1, 'wikiart_file', 'style/a', 'test')")
    conn.commit()
    csv_path = tmp_path / "artemis.csv"
    csv_path.write_text("art_style,painting,emotion,utterance,repetition\nstyle,a,awe,A bright sky.,1\n",
                        encoding="utf-8")
    art_db = tmp_path / "artemis.sqlite"
    res = build_artemis_db(conn, csv_path, art_db)
    conn.close()
    assert res["utterances"] == 1
    for col in _columns(art_db, "reactions"):
        assert f"`{col}`" in DOC_FR and f"`{col}`" in DOC_EN, col
    with sqlite3.connect(art_db) as c:
        tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"reactions", "reactions_fts"} <= tables
    for token in ("reactions", "reactions_fts"):
        assert f"`{token}`" in DOC_FR and f"`{token}`" in DOC_EN, token
    for name in ("artemis.sqlite", "artemis.json"):
        assert name in DOC_FR and name in DOC_EN, name


def test_coherence_conforme():
    from pixplot.analysis import sae

    rng = np.random.default_rng(0)
    ids = np.arange(1, 21, dtype=np.int64)
    X = rng.normal(size=(20, 8)).astype(np.float32)
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    index = {
        "n_features": 1,
        "offsets": np.array([0, 12], dtype=np.int64),
        "ids": ids[:12],
        "scores": np.ones(12, dtype=np.float32),
    }
    res = sae.coherence(index, ids, {"forme": X, "sujet": X}, own="forme", top=10, trials=20, seed=0, min_count=5)
    for key in ("own", "top", "threshold", "trials", "baseline", "features"):
        assert key in res and f"`{key}`" in DOC_FR and f"`{key}`" in DOC_EN, key
    feat = res["features"]["0"]
    assert {"class", "z"} <= set(feat)
    for token in (sae.COHERENCE_FILE, "nette", "un_regard", "floue"):
        assert f"`{token}`" in DOC_FR and f"`{token}`" in DOC_EN, token


def test_tuiles_conformes(atlas_env, tmp_path):
    from pixplot.analysis.tiles import build_tiles

    s, _ = atlas_env
    ana = latest_run("analysis", runs_dir=s.runs_dir)
    run = build_tiles(ana, s.thumbs_dir, tmp_path / "runs", max_level=0, tile_size=64, resume=False)
    meta_path = Path(run.path) / "tiles.json"
    assert meta_path.exists()
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    for key in ("format", "tile_size", "extent", "world", "min_level", "max_level",
                "background", "icon_size", "count", "analysis", "levels"):
        assert key in meta and f"`{key}`" in DOC_FR and f"`{key}`" in DOC_EN, key
    assert "`tiles.json`" in DOC_FR and "`tiles.json`" in DOC_EN
    first_tile = meta["levels"]["0"][0]
    tx, ty = first_tile.split("/")
    assert (Path(run.path) / "0" / tx / f"{ty}.{meta['format']}").exists()


def test_ordre_et_datation_conformes(atlas_env, tmp_path):
    import shutil

    from pixplot.analysis import dating, order
    from pixplot.runs import Run

    s, n = atlas_env
    ana_src = latest_run("analysis", runs_dir=s.runs_dir)
    ana_copy = tmp_path / ana_src.path.name
    shutil.copytree(ana_src.path, ana_copy)
    ana = Run(path=ana_copy, manifest=dict(ana_src.manifest))

    p_ord = order.compute(ana, s, workers=1, say=lambda *_: None)
    arr_ord = np.load(p_ord)
    assert p_ord.name == "ordre.npy" and arr_ord.dtype == np.float32 and arr_ord.shape == (n, 2)
    assert "`ordre.npy`" in DOC_FR and "`ordre.npy`" in DOC_EN

    arr_dat = np.full((n, 5), np.nan, dtype=np.float32)
    p_dat = dating.save(ana, arr_dat, {"space": "sujet", "margin": 2.0})
    loaded, meta = dating.load(ana)
    assert p_dat.name == "datation.npy" and loaded.dtype == np.float32 and loaded.shape == (n, 5)
    assert meta["space"] == "sujet"
    for token in ("datation.npy", "datation.json"):
        assert f"`{token}`" in DOC_FR and f"`{token}`" in DOC_EN, token


def test_research_pack_conforme(atlas_env, tmp_path):
    import zipfile

    from pixplot.api.data import AtlasData
    from pixplot.export.pack import build_pack

    s, _ = atlas_env
    data = AtlasData.load(s)
    pack_zip = build_pack(data, [int(i) for i in data.ids[:3]], tmp_path, title="Essai", question="Test")
    with zipfile.ZipFile(pack_zip) as zf:
        names = set(zf.namelist())
        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
    assert manifest["format"] == "pixplot-research-pack" and manifest["format_version"] == 1
    for required in ("manifest.json", "summary.md", "datasheet.md", "artworks.csv", "relations.csv"):
        assert required in names and f"`{required}`" in DOC_FR and f"`{required}`" in DOC_EN, required
    assert any(name.startswith("evidence/") for name in names)
    assert "`evidence/`" in DOC_FR and "`evidence/`" in DOC_EN


def test_bench_influence_et_oculometrie_documentes():
    for token in (
        "artists.json", "links.json", "controls.json", "relecture_p737_30.csv",
        "oculometrie_report.json", "avatt_extra_dino.npz", "avatt_extra_zones.npz",
        "planche_pourquoi.jpg", "planche_search_zones.jpg",
        "cell_means_4x4.npy", "centroids.npy", "hdbscan.npy", "sprites/",
    ):
        assert f"`{token}`" in DOC_FR and f"`{token}`" in DOC_EN, token
