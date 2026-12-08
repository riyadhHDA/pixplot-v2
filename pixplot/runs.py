"""Runs versionnés : chaque étape du pipeline écrit dans son propre dossier.

    data/runs/<étape>/<nom>_<horodatage>/manifest.json

Le manifest enregistre les paramètres, le run parent, les versions et le statut
(``running`` → ``complete`` ou ``failed``). Un run n'est jamais écrasé : c'est ce qui
rend chaque résultat traçable et reproductible.
"""

from __future__ import annotations

import json
import os
import platform
import sys
import tempfile
import warnings
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import __version__
from .config import get_settings

MANIFEST = "manifest.json"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _write_json(path: Path, data: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)  # écriture atomique


def atomic_save_npy(path: Path, arr: Any) -> None:
    """Écriture atomique d'un fichier ``.npy`` (temporaire dans le même dossier puis ``os.replace``)."""
    import numpy as np

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            "wb", dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False,
        ) as f:
            tmp_path = Path(f.name)
            np.save(f, arr)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
        tmp_path = None
    finally:
        if tmp_path is not None and tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


@dataclass
class Run:
    path: Path
    manifest: dict[str, Any]

    @property
    def id(self) -> str:
        return f"{self.manifest['stage']}/{self.path.name}"

    def save(self) -> None:
        _write_json(self.path / MANIFEST, self.manifest)

    def complete(self, **outputs: Any) -> None:
        self.manifest.update(status="complete", finished=_now())
        self.manifest.setdefault("outputs", {}).update(outputs)
        self.save()

    def fail(self, error: BaseException | str) -> None:
        self.manifest.update(status="failed", finished=_now(), error=str(error))
        self.save()

    @classmethod
    def load(cls, path: str | os.PathLike) -> "Run":
        path = Path(path)
        manifest = json.loads((path / MANIFEST).read_text(encoding="utf-8"))
        return cls(path=path, manifest=manifest)


def _stage_dir(stage: str, runs_dir: Path | None) -> Path:
    return (runs_dir or get_settings().runs_dir) / stage


def create_run(
    stage: str,
    name: str,
    params: dict[str, Any] | None = None,
    parent: Run | str | None = None,
    runs_dir: Path | None = None,
) -> Run:
    """Crée un nouveau dossier de run avec un manifest au statut ``running``."""
    base = _stage_dir(stage, runs_dir)
    base.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = base / f"{name}_{stamp}"
    n = 1
    while path.exists():
        n += 1
        path = base / f"{name}_{stamp}-{n}"
    path.mkdir()

    manifest = {
        "stage": stage,
        "name": name,
        "status": "running",
        "created": _now(),
        "params": params or {},
        "parent": parent.id if isinstance(parent, Run) else parent,
        "env": {
            "pixplot": __version__,
            "python": sys.version.split()[0],
            "platform": platform.platform(),
        },
    }
    run = Run(path=path, manifest=manifest)
    run.save()
    return run


def list_runs(
    stage: str,
    name: str | None = None,
    status: str | None = "complete",
    runs_dir: Path | None = None,
    include_zones: bool = False,
    include_notions: bool = False,
) -> list[Run]:
    """Runs d'une étape, du plus ancien au plus récent.

    Les runs de zones (``features/zones_*`` : 20 vecteurs par œuvre, pour chercher une zone
    avec des mots) ne sont pas des espaces de ressemblance : ils sont exclus sauf demande
    explicite (``include_zones``), pour qu'aucun regard ni recherche ne les prenne pour des
    vecteurs d'œuvres entières. De même, les runs de notions apprises (``analysis/notions_*``,
    auto-encodeur parcimonieux) ne sont pas des analyses de carte/groupes : ils sont exclus
    par défaut sauf ``include_notions`` ou demande explicite de ``name``."""
    base = _stage_dir(stage, runs_dir)
    if not base.exists():
        return []
    runs: list[Run] = []
    for p in base.iterdir():
        if not (p.is_dir() and (p / MANIFEST).exists()):
            continue
        try:
            run = Run.load(p)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            warnings.warn(f"Run ignoré (manifest.json illisible) : {p} ({exc})", RuntimeWarning, stacklevel=2)
            continue
        m = run.manifest
        if not isinstance(m, dict) or not all(isinstance(m.get(k), str) for k in ("name", "status", "created")):
            warnings.warn(f"Run ignoré (manifest.json incomplet) : {p}", RuntimeWarning, stacklevel=2)
            continue
        runs.append(run)
    runs = [
        r for r in runs
        if (name is None or r.manifest["name"] == name)
        and (status is None or r.manifest["status"] == status)
        and (include_zones or not (stage == "features" and r.manifest["name"].startswith("zones_")))
        and (include_notions or name is not None or not (stage == "analysis" and r.manifest["name"].startswith("notions_")))
    ]
    return sorted(runs, key=lambda r: (r.manifest["created"], r.path.name))


def latest_run(stage: str, name: str | None = None, runs_dir: Path | None = None) -> Run | None:
    runs = list_runs(stage, name=name, runs_dir=runs_dir)
    return runs[-1] if runs else None
