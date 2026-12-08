"""La référence des commandes (`docs/COMMANDS.fr.md` / `.md`) suit le code : chaque commande de
`pixplot` y figure, dans les deux langues, et aucune commande décrite n'a disparu (condition de la
1.0 : des commandes stables et documentées)."""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import pytest

from pixplot.cli import build_parser

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / "docs" / "COMMANDS.fr.md", ROOT / "docs" / "COMMANDS.md"]


def _commands() -> set[str]:
    """Commandes du parseur ; pour `pairs`, chaque action (`pairs bench`…) compte à part."""
    parser = build_parser()
    sub = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    out: set[str] = set()
    for name, sp in sub.choices.items():
        action = next((a for a in sp._actions if a.dest == "action" and a.choices), None)
        out |= {f"{name} {c}" for c in action.choices} if action else {name}
    return out


def _documented(path: Path) -> set[str]:
    """Commandes écrites `pixplot …` en tête d'une ligne de tableau."""
    found = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| `pixplot ([a-z-]+(?: [a-z]+)?)`", line)
        if m:
            found.add(m.group(1))
    return found


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.name)
def test_chaque_commande_est_documentee(doc):
    manque = _commands() - _documented(doc)
    assert not manque, f"{doc.name} : commandes sans description : {sorted(manque)}"


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.name)
def test_aucune_commande_disparue(doc):
    disparues = _documented(doc) - _commands() - {"--version"}
    assert not disparues, f"{doc.name} : commandes décrites mais absentes du code : {sorted(disparues)}"


def _options_by_command() -> dict[str, set[str]]:
    parser = build_parser()
    sub = next(a for a in parser._actions if isinstance(a, argparse._SubParsersAction))
    out: dict[str, set[str]] = {}
    for name, sp in sub.choices.items():
        opts = {opt for a in sp._actions for opt in a.option_strings}
        action = next((a for a in sp._actions if a.dest == "action" and a.choices), None)
        if action:
            for c in action.choices:
                out[f"{name} {c}"] = opts
        else:
            out[name] = opts
    return out


@pytest.mark.parametrize("doc", DOCS, ids=lambda p: p.name)
def test_options_documentees_existent(doc):
    opts_map = _options_by_command()
    inconnues = []
    for line in doc.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| `pixplot ([a-z-]+(?: [a-z]+)?)` \|[^|]+\|([^|]+)\|", line)
        if not m or m.group(1) == "--version":
            continue
        cmd, col = m.group(1), m.group(2)
        known = opts_map.get(cmd, set())
        for opt in re.findall(r"(--?[a-zA-Z0-9-]+)", col):
            if opt not in known:
                inconnues.append((cmd, opt))
    assert not inconnues, f"{doc.name} : options absentes du code : {inconnues}"


def test_commandes_recentes_couvertes():
    recentes = {"oculometrie", "influence", "dater", "tiles", "sauvegarde"}
    assert recentes <= _commands()
    for doc in DOCS:
        assert recentes <= _documented(doc), doc.name


def test_pairs_list_status_filter(tmp_path, capsys):
    from pixplot.cli import main

    assert main(["--data", str(tmp_path), "pairs", "add", "1", "2", "--type", "meme_sujet"]) == 0
    assert main(["--data", str(tmp_path), "pairs", "add", "3", "4", "--type", "filiation",
                 "--status", "proposée"]) == 0
    assert main(["--data", str(tmp_path), "pairs", "add", "5", "6", "--type", "meme_geste",
                 "--status", "rejetée"]) == 0
    capsys.readouterr()

    assert main(["--data", str(tmp_path), "pairs", "list"]) == 0
    out_all = capsys.readouterr().out
    assert "3 paires" in out_all

    assert main(["--data", str(tmp_path), "pairs", "list", "--status", "validée"]) == 0
    out_val = capsys.readouterr().out
    assert "1 paires" in out_val and "validée" in out_val and "proposée" not in out_val

    assert main(["--data", str(tmp_path), "pairs", "list", "--status", "proposée"]) == 0
    out_prop = capsys.readouterr().out
    assert "1 paires" in out_prop and "proposée" in out_prop and "validée" not in out_prop
