"""Phrases et réactions des spectateurs d'ArtEmis (Achlioptas et al., CVPR 2021).

Les réactions complètes sont indexées localement dans ``<données>/artemis.sqlite`` avec une table
plein texte FTS5 (``reactions_fts``), pour :
- afficher dans la fiche d'œuvre les phrases réelles des spectateurs et la répartition des émotions ;
- chercher un mot ou une expression dans l'ensemble des phrases (quelques millisecondes sur 400 000 phrases).

Usage de recherche non commerciale : ce fichier reste strictement en local dans ``data/`` (jamais dans git).
"""

from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
from collections import Counter
from pathlib import Path

ARTEMIS_DB = "artemis.sqlite"
ARTEMIS_JSON = "artemis.json"
SOURCE_LABEL = "ArtEmis (Achlioptas et al., 2021, recherche non commerciale)"

# Source unique des traductions françaises d'ArtEmis (importée aussi par wikiart_names.py).
EMOTIONS_FR: dict[str, str] = {
    "amusement": "amusement",
    "awe": "émerveillement",
    "contentment": "contentement",
    "excitement": "excitation",
    "anger": "colère",
    "disgust": "dégoût",
    "fear": "peur",
    "sadness": "tristesse",
    "something else": "autre chose",
}
_EMOTION_ALIASES_FR: dict[str, str] = {
    "enthousiasme": "excitement",
}

_TOKEN_RE = re.compile(r'"[^"]+"|[A-Za-z0-9_]+(?:\*)?')


def _fts_query(raw: str) -> str:
    """Transforme une requête utilisateur en requête FTS5 sûre (sans erreur de syntaxe)."""
    parts = _TOKEN_RE.findall(raw.strip())
    if not parts:
        return ""
    cleaned: list[str] = []
    for p in parts:
        if p.startswith('"') and p.endswith('"'):
            inner = p[1:-1].strip()
            if inner:
                cleaned.append('"' + inner.replace('"', ' ') + '"')
        elif p.endswith("*"):
            stem = p[:-1]
            if stem:
                cleaned.append(f'"{stem}"*')
        else:
            cleaned.append(f'"{p}"')
    return " ".join(cleaned)


def build_artemis_db(conn: sqlite3.Connection, csv_path: Path, db_path: Path) -> dict:
    """Indexe toutes les phrases ArtEmis des œuvres rattachées dans ``artemis.sqlite`` (FTS5)."""
    files = dict(conn.execute("SELECT value, artwork_id FROM metadata WHERE key = 'wikiart_file'").fetchall())
    db_path = Path(db_path)
    tmp_path = db_path.with_suffix(".sqlite.tmp")
    if tmp_path.exists():
        tmp_path.unlink()

    c = sqlite3.connect(tmp_path)
    try:
        c.execute("PRAGMA journal_mode = OFF")
        c.execute("PRAGMA synchronous = OFF")
        c.execute(
            """CREATE TABLE reactions (
                id INTEGER PRIMARY KEY,
                artwork_id INTEGER NOT NULL,
                emotion TEXT NOT NULL,
                utterance TEXT NOT NULL
            )"""
        )
        batch: list[tuple[int, str, str]] = []
        seen_artworks: set[int] = set()
        n_rows = 0
        with Path(csv_path).open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                key = f"{r['art_style']}/{r['painting']}"
                aid = files.get(key)
                if aid is None:
                    continue
                utt = (r.get("utterance") or "").strip()
                emo = (r.get("emotion") or "").strip()
                if not utt:
                    continue
                batch.append((aid, emo, utt))
                seen_artworks.add(aid)
                n_rows += 1
                if len(batch) >= 20_000:
                    c.executemany(
                        "INSERT INTO reactions(artwork_id, emotion, utterance) VALUES (?, ?, ?)",
                        batch,
                    )
                    batch.clear()
        if batch:
            c.executemany(
                "INSERT INTO reactions(artwork_id, emotion, utterance) VALUES (?, ?, ?)",
                batch,
            )
        c.execute("CREATE INDEX idx_reactions_artwork ON reactions(artwork_id)")
        c.execute("CREATE INDEX idx_reactions_emotion ON reactions(emotion)")
        c.execute(
            """CREATE VIRTUAL TABLE reactions_fts USING fts5(
                utterance,
                content='reactions',
                content_rowid='id',
                tokenize='porter unicode61'
            )"""
        )
        c.execute("INSERT INTO reactions_fts(reactions_fts) VALUES('rebuild')")
        c.commit()
    finally:
        c.close()

    os.replace(tmp_path, db_path)
    return {"artworks": len(seen_artworks), "utterances": n_rows, "db_path": str(db_path)}


class ArtEmisStore:
    """Accès en lecture aux réactions et phrases des spectateurs d'ArtEmis."""

    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.db_path = self.data_dir / ARTEMIS_DB
        self.json_path = self.data_dir / ARTEMIS_JSON
        self._json_cache: dict[str, dict] | None = None

    @property
    def has_db(self) -> bool:
        return self.db_path.exists()

    @property
    def available(self) -> bool:
        return self.db_path.exists() or self.json_path.exists()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(f"file:{self.db_path}?mode=ro", uri=True)
        return conn

    def _load_json(self) -> dict[str, dict]:
        if self._json_cache is None:
            if self.json_path.exists():
                self._json_cache = json.loads(self.json_path.read_text(encoding="utf-8"))
            else:
                self._json_cache = {}
        return self._json_cache

    def for_artwork(self, artwork_id: int, *, limit: int = 20) -> dict | None:
        """Réactions et phrases de spectateurs pour une œuvre, ou ``None`` si absente."""
        if self.has_db:
            conn = self._connect()
            try:
                rows = conn.execute(
                    "SELECT emotion, utterance FROM reactions WHERE artwork_id = ? ORDER BY id",
                    (int(artwork_id),),
                ).fetchall()
            finally:
                conn.close()
            if not rows:
                return None
            counts = Counter(e for e, _ in rows)
            utterances = [
                {"emotion": e, "emotion_fr": EMOTIONS_FR.get(e, e), "text": u}
                for e, u in rows[:limit]
            ]
            return {
                "n": len(rows),
                "counts": dict(counts.most_common()),
                "counts_fr": {EMOTIONS_FR.get(k, k): v for k, v in counts.most_common()},
                "utterances": utterances,
                "partial": len(rows) > len(utterances),
                "source": SOURCE_LABEL,
            }
        entry = self._load_json().get(str(artwork_id))
        if not entry:
            return None
        counts = entry.get("counts", {})
        sorted_c = sorted(counts.items(), key=lambda kv: -kv[1])
        examples = entry.get("examples", [])[:limit]
        return {
            "n": int(entry.get("n", len(examples))),
            "counts": dict(sorted_c),
            "counts_fr": {EMOTIONS_FR.get(k, k): v for k, v in sorted_c},
            "utterances": [
                {"emotion": ex.get("emotion", ""), "emotion_fr": EMOTIONS_FR.get(ex.get("emotion", ""), ex.get("emotion", "")), "text": ex.get("text", "")}
                for ex in examples
            ],
            "partial": int(entry.get("n", 0)) > len(examples),
            "source": SOURCE_LABEL,
        }

    def search(
        self,
        query: str,
        *,
        emotion: str | None = None,
        limit: int = 60,
        allowed_ids: set[int] | None = None,
    ) -> dict:
        """Recherche plein texte (FTS5) dans toutes les phrases ArtEmis."""
        if not self.has_db:
            raise RuntimeError(
                "Base plein texte ArtEmis absente : lancez `pixplot wikiart-noms --artemis <csv>`."
            )
        fts = _fts_query(query)
        if not fts:
            return {"query": query, "emotion": emotion, "total_matches": 0, "results": []}

        # Accepte un nom d'émotion en anglais ou en français (y compris alias)
        emo_filter = None
        if emotion:
            low = emotion.strip().lower()
            rev = {v.lower(): k for k, v in EMOTIONS_FR.items()}
            rev.update(_EMOTION_ALIASES_FR)
            emo_filter = rev.get(low, low)

        conn = self._connect()
        try:
            if emo_filter:
                total = int(
                    conn.execute(
                        "SELECT COUNT(*) FROM reactions_fts f JOIN reactions r ON r.id = f.rowid "
                        "WHERE reactions_fts MATCH ? AND r.emotion = ?",
                        (fts, emo_filter),
                    ).fetchone()[0]
                )
                rows = conn.execute(
                    "SELECT r.artwork_id, r.emotion, r.utterance, bm25(reactions_fts) AS rank "
                    "FROM reactions_fts f JOIN reactions r ON r.id = f.rowid "
                    "WHERE reactions_fts MATCH ? AND r.emotion = ? "
                    "ORDER BY rank LIMIT ?",
                    (fts, emo_filter, max(limit * 8, 400)),
                ).fetchall()
            else:
                total = int(
                    conn.execute(
                        "SELECT COUNT(*) FROM reactions_fts WHERE reactions_fts MATCH ?",
                        (fts,),
                    ).fetchone()[0]
                )
                rows = conn.execute(
                    "SELECT r.artwork_id, r.emotion, r.utterance, bm25(reactions_fts) AS rank "
                    "FROM reactions_fts f JOIN reactions r ON r.id = f.rowid "
                    "WHERE reactions_fts MATCH ? "
                    "ORDER BY rank LIMIT ?",
                    (fts, max(limit * 8, 400)),
                ).fetchall()
        finally:
            conn.close()

        grouped: dict[int, dict] = {}
        order: list[int] = []
        for aid, emo, utt, rank in rows:
            aid_i = int(aid)
            if allowed_ids is not None and aid_i not in allowed_ids:
                continue
            if aid_i not in grouped:
                if len(order) >= limit:
                    continue
                order.append(aid_i)
                grouped[aid_i] = {
                    "id": aid_i,
                    "emotion": emo,
                    "emotion_fr": EMOTIONS_FR.get(emo, emo),
                    "text": utt,
                    "matches": 1,
                    "score": round(max(0.0, -float(rank)), 4),
                }
            else:
                grouped[aid_i]["matches"] += 1

        return {
            "query": query,
            "emotion": emo_filter,
            "total_matches": total,
            "results": [grouped[aid] for aid in order],
        }

    def stats(self) -> dict:
        """Comptes globaux de la base ArtEmis."""
        if not self.has_db:
            return {"available": self.available, "has_db": False, "artworks": 0, "utterances": 0}
        conn = self._connect()
        try:
            n_utt = int(conn.execute("SELECT COUNT(*) FROM reactions").fetchone()[0])
            n_art = int(conn.execute("SELECT COUNT(DISTINCT artwork_id) FROM reactions").fetchone()[0])
        finally:
            conn.close()
        return {"available": True, "has_db": True, "artworks": n_art, "utterances": n_utt}
