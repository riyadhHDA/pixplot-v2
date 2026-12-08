"""API FastAPI de PixPlot v2 + service de l'interface web (dossier ``web/``).

Local d'abord : le serveur n'écoute que sur 127.0.0.1 par défaut, et ne sert que les
images du catalogue, par identifiant (jamais un chemin fourni par le navigateur).
"""

from __future__ import annotations

import re
import threading
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ..analysis import connoisseur, critique
from ..catalog.ingest import THUMB_SIZES, thumb_path
from .data import AtlasData
from .search import SearchEngines, SearchUnavailable

WEB_DIR = Path(__file__).resolve().parents[2] / "web"
CACHE = {"Cache-Control": "public, max-age=86400"}


class PackQuery(BaseModel):
    ids: list[int] = Field(..., min_length=1, max_length=500)
    title: str = Field("Research Pack", max_length=200)
    question: str = Field("", max_length=2000)
    selection: dict[str, str] = Field(default_factory=dict)
    scores: dict[int, float] = Field(default_factory=dict)
    details: dict[int, list[float]] = Field(default_factory=dict)


class NoteIn(BaseModel):
    title: str = Field("", max_length=300)
    kind: str = Field("note", max_length=20)
    note: str = Field("", max_length=20000)
    artwork_ids: list[int] = Field(default_factory=list, max_length=5000)
    context: dict = Field(default_factory=dict)


class PairIn(BaseModel):
    a: int
    b: int
    type: str = Field(..., max_length=40)
    status: str = Field("validée", max_length=20)
    source: str = Field("", max_length=500)
    note: str = Field("", max_length=5000)


class ReviewIn(BaseModel):
    a: int
    b: int
    decision: str = Field(..., max_length=20)          # « valider » ou « rejeter »
    type: str = Field(..., max_length=40)
    origin: str = Field("proposée", max_length=20)     # « proposée » ou « désaccord »
    proposed_type: str = Field("", max_length=40)
    source: str = Field("", max_length=500)
    note: str = Field("", max_length=5000)


class NotePatch(BaseModel):
    title: str | None = Field(None, max_length=300)
    note: str | None = Field(None, max_length=20000)
    artwork_ids: list[int] | None = Field(None, max_length=5000)


class RegionQuery(BaseModel):
    id: int
    box: list[float] = Field(..., min_length=4, max_length=4, description="[x0, y0, x1, y1] en fractions de l'image")
    k: int = Field(30, ge=1, le=200)


class RefineBody(BaseModel):
    ids: list[int] = Field(..., min_length=1, max_length=50)
    space: str | None = None
    regard: str | None = None
    relevant: list[int] = Field(default_factory=list, max_length=100)
    pertinentes: list[int] = Field(default_factory=list, max_length=100)
    irrelevant: list[int] = Field(default_factory=list, max_length=100)
    non_pertinentes: list[int] = Field(default_factory=list, max_length=100)
    k: int = Field(20, ge=1, le=100)
    alpha: float = Field(1.0, ge=0.0, le=5.0)
    beta: float = Field(0.75, ge=0.0, le=5.0)
    gamma: float = Field(0.5, ge=0.0, le=5.0)


LOCAL_HOSTS = frozenset({"127.0.0.1", "localhost", "::1", "testserver"})
_SAFE_SPACE_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def _hostname(value: str) -> str:
    """« 127.0.0.1:8766 », « [::1]:8766 », « http://localhost:8766 » → nom d'hôte seul."""
    from urllib.parse import urlsplit
    v = value if "//" in value else "//" + value
    return (urlsplit(v).hostname or "").lower()


def create_app(data: AtlasData, web_dir: Path = WEB_DIR, engines: SearchEngines | None = None,
               local_only: bool = True) -> FastAPI:
    app = FastAPI(title="PixPlot v2", docs_url="/api/docs", redoc_url=None)
    app.add_middleware(GZipMiddleware, minimum_size=2048)

    @app.middleware("http")
    async def same_machine_only(request, call_next):
        # Protège un serveur local contre les autres sites ouverts dans le navigateur :
        # - « DNS rebinding » : un site dont le nom pointe vers 127.0.0.1 parlerait à l'Atlas
        #   comme s'il était chez lui ; on refuse tout nom d'hôte qui n'est pas cette machine ;
        # - écritures venues d'une autre page (formulaire ou fetch d'un autre site) : une requête
        #   qui modifie (carnet, paires, relecture) doit venir de l'Atlas lui-même.
        host = _hostname(request.headers.get("host", ""))
        if local_only and host not in LOCAL_HOSTS:
            return JSONResponse({"detail": "Hôte refusé : l'Atlas n'accepte que cette machine"}, status_code=403)
        origin = request.headers.get("origin")
        if request.method in ("POST", "PUT", "PATCH", "DELETE") and origin is not None:
            # Refuser aussi « Origin: null » (iframe en bac à sable, data:, file://) : un autre site
            # peut forger cet en-tête pour tenter une écriture CSRF sur l'Atlas local.
            same = (
                origin.strip().lower() != "null"
                and _hostname(origin) == host
                and origin.rstrip("/").endswith(request.headers.get("host", ""))
            )
            if not same:
                return JSONResponse({"detail": "Requête refusée : elle ne vient pas de l'Atlas"}, status_code=403)
        return await call_next(request)
    map_cache: dict = {}

    @app.middleware("http")
    async def no_stale_interface(request, call_next):
        # L'interface (HTML/JS/CSS) est toujours revalidée : après une mise à jour, le
        # navigateur ne mélange jamais une ancienne page et un nouveau script.
        response = await call_next(request)
        if not request.url.path.startswith("/api/") and not request.url.path.startswith("/vendor/"):
            response.headers["Cache-Control"] = "no-cache"
        return response
    engines = engines or SearchEngines(data)

    @app.post("/api/pack")
    def pack(q: PackQuery):
        from ..export.pack import build_pack

        try:
            path = build_pack(data, q.ids, data.settings.data_dir / "packs", q.title or "Research Pack",
                              question=q.question, selection=q.selection or {"méthode": "sélection dans l'Atlas"},
                              details={int(k): v for k, v in q.details.items() if len(v) == 4},
                              scores={int(k): v for k, v in q.scores.items()})
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return FileResponse(path, media_type="application/zip", filename=path.name)

    @app.get("/api/search/status")
    def search_status():
        return engines.status()

    @app.post("/api/search/region")
    def search_region(q: RegionQuery):
        try:
            return engines.region(q.id, q.box, k=q.k)
        except SearchUnavailable as exc:
            raise HTTPException(503, str(exc)) from exc
        except KeyError as exc:
            raise HTTPException(404, "Œuvre ou image originale introuvable") from exc
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc

    @app.get("/api/search/text")
    def search_text(q: str = Query(..., min_length=2, max_length=300), k: int = Query(60, ge=1, le=500)):
        try:
            return engines.text(q, k=k)
        except SearchUnavailable as exc:
            raise HTTPException(503, str(exc)) from exc

    @app.get("/api/search/zones")
    def search_zones(q: str = Query(..., min_length=2, max_length=300), k: int = Query(60, ge=1, le=300)):
        try:
            return engines.zones(q, k=k)
        except SearchUnavailable as exc:
            raise HTTPException(503, str(exc)) from exc

    @app.get("/api/search/artemis")
    def search_artemis(
        q: str = Query(..., min_length=2, max_length=300),
        emotion: str | None = None,
        k: int = Query(60, ge=1, le=300),
    ):
        if not data.artemis.has_db:
            raise HTTPException(503, "Base plein texte ArtEmis absente : lancez `pixplot wikiart-noms --artemis <csv>`.")
        res = data.artemis.search(q, emotion=emotion, limit=k, allowed_ids=set(data.row_of))
        for item in res["results"]:
            aid = item["id"]
            row = data.row_of[aid]
            item["label"] = data.label(aid)
            item["cluster"] = int(data.clusters[row])
        return res

    @app.get("/api/info")
    def info():
        return data.info()

    @app.get("/api/map")
    def map_():
        if "map" not in map_cache:
            map_cache["map"] = data.map_payload()
        return JSONResponse(map_cache["map"])

    @app.get("/api/places")
    def places():
        if "places" not in map_cache:
            map_cache["places"] = data.places_payload()
        return JSONResponse(map_cache["places"])

    @app.get("/api/corpus")
    def corpus():
        return {"report": data.corpus_report(), "spaces": data.spaces.list(), "principles": critique.PRINCIPLES}

    @app.get("/api/duplicates")
    def duplicates_list(level: str = Query("same", pattern="^(same|variant)$"), conflicts: bool = False,
                        offset: int = Query(0, ge=0), limit: int = Query(40, ge=1, le=200)):
        out = data.duplicates_payload(level, conflicts, offset, limit)
        if out is None:
            raise HTTPException(404, "Pas de doublons calculés : lancez `pixplot doublons`.")
        return out

    @app.get("/api/notions")
    def notions_list(space: str | None = Query(None, pattern="^(sujet|forme)$")):
        key = f"notions:{space or ''}"
        if key not in map_cache:
            out = data.notions_payload(space)
            if out is None:
                raise HTTPException(404, "Pas de notions calculées pour ce regard : lancez `pixplot notions`.")
            map_cache[key] = out
        return JSONResponse(map_cache[key])

    @app.get("/api/notions/{feature}")
    def notion_detail(feature: int, offset: int = Query(0, ge=0), limit: int = Query(40, ge=1, le=500),
                      highlight_limit: int = Query(500, ge=1, le=5000),
                      space: str | None = Query(None, pattern="^(sujet|forme)$")):
        out = data.notion_detail_payload(feature, offset=offset, limit=limit, highlight_limit=highlight_limit,
                                         space=space)
        if out is None:
            raise HTTPException(404, f"Notion n° {feature} introuvable.")
        return out

    @app.get("/api/disagreements")
    def disagreements_list(near: str, far: str, offset: int = Query(0, ge=0), limit: int = Query(40, ge=1, le=200)):
        out = data.disagreements_payload(near, far, offset, limit)
        if out is None:
            raise HTTPException(404, "Pas de désaccords pour ces regards : lancez `pixplot disagreements`.")
        return out

    @app.get("/api/communities/{space}")
    def space_communities(space: str):
        if not _SAFE_SPACE_RE.fullmatch(space):
            raise HTTPException(400, "Nom de regard invalide")
        from ..analysis import communities
        known = set(data.spaces.runs) | set(communities.available(data.analysis))
        if space not in known:
            raise HTTPException(404, f"Pas de groupes Leiden pour « {space} » : lancez `pixplot communities`.")
        key = f"communities:{space}"
        if key not in map_cache:
            out = data.communities_payload(space)
            if out is None:
                raise HTTPException(404, f"Pas de groupes Leiden pour « {space} » : lancez `pixplot communities`.")
            map_cache[key] = out
        return JSONResponse(map_cache[key])

    @app.get("/api/layout/concepts")
    def concept_layout(x: str = Query(..., min_length=2, max_length=600),
                       y: str = Query(..., min_length=2, max_length=600),
                       k: int = Query(8, ge=1, le=30)):
        try:
            return JSONResponse(engines.concept_axes(x, y, k=k, include_coords=True))
        except SearchUnavailable as exc:
            raise HTTPException(503, str(exc)) from exc

    @app.get("/api/layout/{space}")
    def space_layout(space: str):
        if not _SAFE_SPACE_RE.fullmatch(space):
            raise HTTPException(400, "Nom de regard invalide")
        from ..analysis.spacemaps import LOCALMAP_KEY, available_maps
        known = set(data.spaces.runs) | set(available_maps(data.analysis)) | {LOCALMAP_KEY}
        if space not in known:
            raise HTTPException(404, f"Pas de carte pour « {space} » : lancez `pixplot maps`.")
        if space not in map_cache:
            out = data.space_map_payload(space)
            if out is None:
                raise HTTPException(404, f"Pas de carte pour « {space} » : lancez `pixplot maps`.")
            map_cache[space] = out
        return JSONResponse(map_cache[space])

    @app.get("/api/clusters")
    def clusters():
        return data.clusters_payload()

    measures_cache: dict[int, dict] = {}

    @app.get("/api/artwork/{artwork_id}/measures")
    def artwork_measures(artwork_id: int):
        if artwork_id not in data.row_of:
            raise HTTPException(404, "Œuvre absente de cette analyse")
        if artwork_id in measures_cache:
            return measures_cache[artwork_id]
        path = thumb_path(data.settings.thumbs_dir, artwork_id, 256)
        if not path.exists():
            path = data.original_path(artwork_id)
        if path is None or not path.exists():
            raise HTTPException(404, "Image introuvable")
        out = {"id": artwork_id, **connoisseur.measure_path(path)}
        if len(measures_cache) >= 512:
            measures_cache.pop(next(iter(measures_cache)))
        measures_cache[artwork_id] = out
        return out

    @app.get("/api/artwork/{artwork_id}/artemis")
    def artwork_artemis(artwork_id: int, limit: int = Query(20, ge=1, le=100)):
        if artwork_id not in data.row_of:
            raise HTTPException(404, "Œuvre absente de cette analyse")
        out = data.artemis.for_artwork(artwork_id, limit=limit)
        if out is None:
            return {"id": artwork_id, "n": 0, "counts": {}, "counts_fr": {}, "utterances": [], "partial": False}
        return {"id": artwork_id, **out}

    @app.get("/api/artwork/{artwork_id}")
    def artwork(artwork_id: int, k: int = Query(20, ge=1, le=100), space: str | None = None):
        if space and space not in data.spaces.runs:
            raise HTTPException(400, f"Espace inconnu : {space}")
        out = data.artwork(artwork_id, k=k, space=space)
        if out is None:
            raise HTTPException(404, "Œuvre absente de cette analyse")
        return out

    @app.post("/api/refine")
    def refine(body: RefineBody):
        space = body.space or body.regard
        relevant = body.relevant or body.pertinentes
        irrelevant = body.irrelevant or body.non_pertinentes
        try:
            return data.refine_neighbors(
                body.ids, space=space, relevant=relevant, irrelevant=irrelevant,
                k=body.k, alpha=body.alpha, beta=body.beta, gamma=body.gamma,
            )
        except KeyError as exc:
            raise HTTPException(400, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        except LookupError as exc:
            raise HTTPException(404, str(exc)) from exc

    # ------------------------------------------------------------- carnet de recherche
    from ..notebook import Notebook
    notebook = Notebook(data.settings.data_dir / "notebook.sqlite")

    @app.get("/api/notebook")
    def notebook_list(q: str = ""):
        return {"entries": notebook.list(q)}

    @app.post("/api/notebook")
    def notebook_add(entry: NoteIn):
        try:
            return notebook.add(entry.title, entry.kind, entry.note, entry.artwork_ids, entry.context)
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc

    @app.patch("/api/notebook/{entry_id}")
    def notebook_update(entry_id: int, patch: NotePatch):
        out = notebook.update(entry_id, patch.title, patch.note, patch.artwork_ids)
        if out is None:
            raise HTTPException(404, "Entrée introuvable")
        return out

    @app.delete("/api/notebook/{entry_id}")
    def notebook_delete(entry_id: int):
        if not notebook.delete(entry_id):
            raise HTTPException(404, "Entrée introuvable")
        return {"deleted": entry_id}

    @app.get("/api/notebook/export.md")
    def notebook_export():
        from fastapi.responses import Response
        md = notebook.to_markdown(lambda i: data.label(i) if i in data.row_of else f"Œuvre {i}")
        return Response(md, media_type="text/markdown; charset=utf-8",
                        headers={"Content-Disposition": 'attachment; filename="carnet-pixplot.md"'})

    # ------------------------------------------------------------- paires du banc d'essai
    from ..analysis import pairbench

    pairs_file = pairbench.pairs_path(data.settings)
    pairs_lock = threading.Lock()

    @app.get("/api/pairs")
    def pairs_list(ids: str = ""):
        wanted = {int(x) for x in ids.split(",") if x.strip().isdigit()}
        pairs = [p for p in pairbench.load_pairs(pairs_file) if p.origin == "annotée"
                 and (not wanted or (p.a in wanted and p.b in wanted))]
        label = lambda i: data.label(i) if i in data.row_of else f"Œuvre {i} (hors analyse)"
        return {"types": [{"key": k, "label": v[0], "expected": v[1], "question": v[2]}
                          for k, v in pairbench.TYPES.items() if k != "temoin"],
                "statuses": list(pairbench.STATUSES),
                "pairs": [{**p.__dict__, "label_a": label(p.a), "label_b": label(p.b)} for p in pairs]}

    @app.post("/api/pairs")
    def pairs_add(pair: PairIn):
        if pair.a not in data.row_of or pair.b not in data.row_of:
            raise HTTPException(404, "Œuvre absente de cette analyse")
        try:
            with pairs_lock:
                p = pairbench.add_pair(pairs_file, pairbench.Pair(pair.a, pair.b, pair.type, "annotée",
                                                                  pair.status, pair.source, pair.note))
        except ValueError as exc:
            raise HTTPException(400, str(exc)) from exc
        return p.__dict__

    # ------------------------------------------------------------- relecture rapide (façon Anki)
    from ..analysis import review

    def review_stats() -> dict:
        done = [p for p in pairbench.load_pairs(pairs_file) if p.origin == "annotée" and p.status == "validée"]
        return {"validated": len(done), "goal": 100,
                "by_type": {t: sum(p.type == t for p in done) for t in review.REVIEW_TYPES}}

    @app.get("/api/review/queue")
    def review_queue(limit: int = Query(30, ge=1, le=200), exclude: str = ""):
        ex = set()
        for tok in exclude.split(","):
            a, _, b = tok.partition("-")
            if a.isdigit() and b.isdigit():
                ex.add((min(int(a), int(b)), max(int(a), int(b))))
        items = review.build_queue(data.analysis, data.settings, set(data.row_of), limit, ex)
        for x in items:
            x["label_a"], x["label_b"] = data.label(x["a"]), data.label(x["b"])
        return {"items": items, "stats": review_stats(),
                "types": [{"key": k, "label": pairbench.TYPES[k][0], "question": pairbench.TYPES[k][2]}
                          for k in review.REVIEW_TYPES]}

    def _apply_review(d: ReviewIn, undo: bool = False):
        log = review.log_path(data.settings)
        P = pairbench.Pair
        with pairs_lock:
            if d.decision == "valider":
                if undo:
                    pairbench.remove_pair(pairs_file, d.a, d.b, d.type)
                    if d.origin == "proposée":
                        pairbench.add_pair(pairs_file, P(d.a, d.b, d.proposed_type or d.type, "annotée", "proposée", d.source, d.note))
                else:
                    if d.origin == "proposée" and d.proposed_type and d.proposed_type != d.type:
                        pairbench.remove_pair(pairs_file, d.a, d.b, d.proposed_type)
                    pairbench.add_pair(pairs_file, P(d.a, d.b, d.type, "annotée", "validée", d.source, d.note))
            elif d.origin == "proposée":   # rejeter une paire proposée : elle reste, marquée « rejetée »
                pairbench.add_pair(pairs_file, P(d.a, d.b, d.type, "annotée", "proposée" if undo else "rejetée", d.source, d.note))
            elif undo:
                review.unlog(log, d.a, d.b)
            else:                           # une candidate sans lien : notée pour ne plus revenir
                review.log_decision(log, d.a, d.b, "pas de lien", d.source)
            return {"ok": True, "stats": review_stats()}

    @app.post("/api/review")
    def review_decide(d: ReviewIn):
        if d.a not in data.row_of or d.b not in data.row_of:
            raise HTTPException(404, "Œuvre absente de cette analyse")
        if d.decision not in ("valider", "rejeter") or d.type not in pairbench.TYPES:
            raise HTTPException(400, "Décision ou type inconnu")
        return _apply_review(d)

    @app.post("/api/review/undo")
    def review_undo(d: ReviewIn):
        return _apply_review(d, undo=True)

    # ------------------------------------------------------------- étiquettes à vérifier
    @app.get("/api/suspects")
    def suspects(key: str | None = None, offset: int = Query(0, ge=0), limit: int = Query(60, ge=1, le=500)):
        if not data.suspects:
            raise HTTPException(404, "Pas encore calculé : lancez `pixplot suspects`.")
        groups = data.suspects["suspects"]
        key = key or next(iter(groups), None)
        if key not in groups:
            raise HTTPException(400, f"Étiquette inconnue : {key} (disponibles : {', '.join(groups)})")
        items = [d for d in groups[key] if d["id"] in data.row_of]
        page = [{**d, **data.brief(d["id"])} for d in items[offset:offset + limit]]
        return {"key": key, "keys": list(groups), "total": len(items), "space": data.suspects["space"],
                "rule": data.suspects["rule"], "items": page}

    @app.get("/api/spaces")
    def spaces():
        return {"main": data.spaces.main, "spaces": data.spaces.list()}

    @app.get("/api/compare")
    def compare(ids: str = Query(..., description="identifiants séparés par des virgules")):
        try:
            wanted = [int(x) for x in ids.split(",") if x.strip()]
        except ValueError as exc:
            raise HTTPException(400, "Identifiants invalides") from exc
        if not 2 <= len(wanted) <= 6:
            raise HTTPException(400, "Comparer de 2 à 6 œuvres")
        missing = [i for i in wanted if i not in data.row_of]
        if missing:
            raise HTTPException(404, f"Œuvres absentes de cette analyse : {missing}")
        out = {"ids": wanted, "artworks": [data.artwork(i, k=0) for i in wanted],
               "spaces": data.spaces.list(), "similarity": data.spaces.pairwise(wanted)}
        pidx = data.spaces.posture_index("posture")
        if pidx is not None:
            matches = {}
            for a in range(len(wanted)):
                for b in range(a + 1, len(wanted)):
                    m = pidx.match_pair(wanted[a], wanted[b], allow_mirror=True)
                    if m is not None:
                        matches[f"{a},{b}"] = m
            out["posture_matches"] = matches
        return out

    @app.get("/api/posture/match")
    def posture_match(a: int, b: int):
        """Squelettes des deux œuvres (ramenés à l'image réelle) et paire de figures qui se répondent."""
        from ..encoders.posture import COCO_LIMBS, KPT_THRESHOLD

        pidx = data.spaces.posture_index("posture")
        if pidx is None:
            raise HTTPException(404, "Regard « posture » indisponible pour ce corpus")
        if a not in data.row_of or b not in data.row_of:
            raise HTTPException(404, "Œuvre absente de cette analyse")
        sizes = data.sizes([a, b])
        figs_a = pidx.figures(a, size=sizes.get(a))
        figs_b = pidx.figures(b, size=sizes.get(b))
        m = pidx.match_pair(a, b, allow_mirror=True)
        return {
            "a": a, "b": b,
            "matched": m is not None,
            "score": m["score"] if m else None,
            "fig_a": m["fig_a"] if m else None,
            "fig_b": m["fig_b"] if m else None,
            "mirrored": m["mirrored"] if m else False,
            "figures_a": figs_a,
            "figures_b": figs_b,
            "limbs": [list(pair) for pair in COCO_LIMBS],
            "kpt_threshold": KPT_THRESHOLD,
            "experimental": True,
            "note": "Regard spécialisé (en essai). Une pose semblable est une piste, pas la preuve qu'un artiste a vu l'autre.",
        }

    @app.get("/api/posture/{artwork_id}")
    def posture_artwork(artwork_id: int):
        """Squelettes (17 points COCO ramenés à l'image réelle) des figures détectées dans une œuvre."""
        from ..encoders.posture import COCO_LIMBS, KPT_THRESHOLD

        pidx = data.spaces.posture_index("posture")
        if pidx is None:
            raise HTTPException(404, "Regard « posture » indisponible pour ce corpus")
        if artwork_id not in data.row_of:
            raise HTTPException(404, "Œuvre absente de cette analyse")
        sizes = data.sizes([artwork_id])
        figs = pidx.figures(artwork_id, size=sizes.get(artwork_id))
        return {
            "id": artwork_id,
            "count": len(figs),
            "figures": figs,
            "limbs": [list(pair) for pair in COCO_LIMBS],
            "kpt_threshold": KPT_THRESHOLD,
            "experimental": True,
            "note": "Regard spécialisé (en essai). Une pose semblable est une piste, pas la preuve qu'un artiste a vu l'autre.",
        }

    @app.get("/api/correspond")
    def correspond(a: int, b: int, space: str | None = None, k: int = Query(4, ge=1, le=8)):
        """Zones qui se répondent entre deux œuvres, selon un regard qui garde des vecteurs par zone."""
        from ..analysis.correspondences import correspondences

        available = data.spaces.region_spaces()
        if not available:
            raise HTTPException(404, "Aucun regard n'a de vecteurs par zone")
        space = space or ("forme" if "forme" in available else available[0])
        if space not in available:
            raise HTTPException(400, f"Regards possibles : {available}")
        ra, rb = data.spaces.regions(space, a), data.spaces.regions(space, b)
        if ra is None or rb is None:
            raise HTTPException(404, "Œuvre absente de ce regard")
        sizes = data.sizes([a, b])
        vecs = data.spaces.vectors(space, [a, b])
        pairs = correspondences(
            ra[0], rb[0], sizes.get(a, (1, 1)), sizes.get(b, (1, 1)),
            grids=ra[1], patches=ra[2], k=k,
            cell_means=data.spaces.cell_means(space), global_a=vecs[0], global_b=vecs[1],
        )
        return {"a": a, "b": b, "space": space, "spaces": available, "grid": "4 × 4", "pairs": pairs,
                "note": "Zones qui se ressemblent le plus (correspondances mutuelles centrées par position "
                        "et pondérées par l'alignement global). Une piste à regarder, pas une explication."}

    @app.get("/api/search")
    def search(q: str = Query(..., min_length=1, max_length=200)):
        hits = data.search(q)
        return {"query": q, "count": len(hits), "ids": hits}

    sprite_lock = threading.Lock()

    def sprites_meta() -> Path:
        from ..analysis.sprites import build_sprites
        with sprite_lock:  # construites une seule fois, à la première demande si besoin
            return build_sprites(data.analysis, data.settings.thumbs_dir)

    @app.get("/api/sprites")
    def sprites():
        return FileResponse(sprites_meta(), media_type="application/json", headers=CACHE)

    @app.get("/api/sprites/{n}.jpg")
    def sprite_sheet(n: int):
        p = sprites_meta().parent / f"sheet-{n}.jpg"
        if not p.exists():
            raise HTTPException(404, "Planche inexistante")
        return FileResponse(p, media_type="image/jpeg", headers=CACHE)

    TILE_MEDIA = {"webp": "image/webp", "jpg": "image/jpeg", "png": "image/png"}

    @app.get("/api/tiles")
    def tiles_info():
        trun = data.tiles_run()
        if trun is None:
            raise HTTPException(404, "Aucune pyramide de tuiles : lancez `pixplot tiles`.")
        return FileResponse(trun.path / "tiles.json", media_type="application/json", headers=CACHE)

    @app.get("/api/tiles/{level}/{x}/{y}.{ext}")
    def tile_image(level: int, x: int, y: int, ext: str):
        trun = data.tiles_run()
        if trun is None:
            raise HTTPException(404, "Aucune pyramide de tuiles")
        if level < 0 or x < 0 or y < 0 or ext not in TILE_MEDIA:
            raise HTTPException(404, "Tuile inexistante")
        p = trun.path / str(level) / str(x) / f"{y}.{ext}"
        if not p.exists():
            raise HTTPException(404, "Tuile inexistante")
        return FileResponse(p, media_type=TILE_MEDIA[ext], headers=CACHE)

    @app.get("/api/thumb/{size}/{artwork_id}")
    def thumb(size: int, artwork_id: int):
        if size not in THUMB_SIZES:
            raise HTTPException(400, f"Tailles disponibles : {THUMB_SIZES}")
        if artwork_id not in data.row_of:
            raise HTTPException(404, "Œuvre inconnue")
        p = thumb_path(data.settings.thumbs_dir, artwork_id, size)
        if not p.exists():
            raise HTTPException(404, "Vignette absente")
        return FileResponse(p, media_type="image/webp", headers=CACHE)

    @app.get("/api/thumbs/{size}")
    def thumbs(size: int, ids: str = Query(..., max_length=2000)):
        """Plusieurs vignettes en une réponse (l'Atlas en demande des centaines d'un coup ; le
        navigateur n'ouvre que 6 connexions à la fois). Corps : les fichiers WebP bout à bout ;
        en-tête ``X-Lengths`` : la taille de chacun, 0 si absent, dans l'ordre de ``ids``."""
        if size not in THUMB_SIZES:
            raise HTTPException(400, f"Tailles disponibles : {THUMB_SIZES}")
        try:
            wanted = [int(x) for x in ids.split(",") if x][:128]
        except ValueError as exc:
            raise HTTPException(400, "ids : des numéros séparés par des virgules") from exc
        parts = []
        for i in wanted:
            p = thumb_path(data.settings.thumbs_dir, i, size) if i in data.row_of else None
            parts.append(p.read_bytes() if p is not None and p.exists() else b"")
        return Response(b"".join(parts), media_type="application/octet-stream",
                        headers={**CACHE, "X-Lengths": ",".join(str(len(b)) for b in parts),
                                 "Access-Control-Expose-Headers": "X-Lengths"})

    @app.get("/api/image/{artwork_id}")
    def image(artwork_id: int):
        p = data.original_path(artwork_id)
        if p is None or not p.exists():
            raise HTTPException(404, "Image originale introuvable")
        return FileResponse(p, headers=CACHE)

    if web_dir.exists():
        app.mount("/", StaticFiles(directory=web_dir, html=True), name="web")
    return app
