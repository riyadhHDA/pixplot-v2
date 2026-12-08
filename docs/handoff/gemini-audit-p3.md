# Audit P3 — Documentation, formats et tests avant la 1.0

*Date : 08/12/2026 · Assistant : Gemini 4 Neon · Branche : `t3/audit-p3-docs-formats`*

Vérification et correction des 4 points P3 de l'audit avant la 1.0 (hors blocs JSON de `docs/MCP*.md` et `docs/PROPOSITIONS-MISTRAL*.md`, traités par Mistral). Aucun changement de version, ni de `CHANGELOG*.md`, ni de `docs/HANDOFF.md`.

---

## Bilan point par point

### 1. Option fantôme `pixplot pairs list --status`
- **Verdict : VRAI (partiellement fantôme).** Dans `pixplot/cli.py`, `--status` existait bien sur le sous-parseur `pairs`, mais avec `default="validée"` et n'était utilisé que par `pairs add` ; `pairs list` l'ignorait totalement, alors que `docs/COMMANDS.fr.md` et `docs/COMMANDS.md` le documentaient sur `pairs list` (et l'omettaient sur `pairs add`).
- **Correction :**
  - `pixplot/cli.py` : passage de `--status` à `default=None`, `pairs add` conserve `"validée"` par défaut (`args.status or "validée"`), et `pairs list` filtre les paires sur `p.status == args.status` lorsque l'option est fournie.
  - `docs/COMMANDS.fr.md` et `docs/COMMANDS.md` : ajout de `--status` dans les options utiles de `pixplot pairs add` (et maintien sur `pixplot pairs list`).
  - `tests/test_commands_doc.py` : ajout de `test_options_documentees_existent` (vérifie que chaque option citée dans les tableaux de `COMMANDS*.md` existe dans `build_parser()`), `test_commandes_recentes_couvertes` (`oculometrie`, `influence`, `dater`, `tiles`, `sauvegarde`) et `test_pairs_list_status_filter`.

### 2. Chiffres périmés dans `README*.md` et `ARCHITECTURE*.md` § 3
- **Verdict : VRAI.**
  - `README.fr.md` / `README.md` (tableau d'usage, ligne 43) : indiquaient encore **4 884 étiquettes à vérifier** (chiffre d'avant le 19/11/2026, sur 129 artistes : 506 + 2 771 + 1 607). Vérifié dans `data/wikiart81k/runs/analysis/dinov3_vitb16_20261116-111508/suspects.json` (et HANDOFF) : après ajout des 35 185 artistes MMArt, le total est **5 584** (`artist`: 1 206, `style`: 2 771, `genre`: 1 607).
  - `README.fr.md` / `README.md` : exemple « une auréole » / `"a halo"` encore présent dans le bloc « Toutes les commandes » (ligne `pixplot zones`), et liste des modèles écartés limitée à `(TIPSv2, PE-Spatial)` dans « Choix techniques ».
  - `ARCHITECTURE.fr.md` / `ARCHITECTURE.md` § 3 étape ⑤ : indiquaient encore **16 outils** MCP au lieu des **20 outils** réels de `pixplot/mcp/server.py` (manquaient `find_duplicates`, `explore_notions`, `probe_concepts`, `measure_artwork`), en contradiction avec § 4 (qui disait déjà 20 outils). De plus, `datasheet.md` manquait dans l'arbre du Research Pack (§ 3 étape ⑦), et `Depth Pro 2` / `datation` dans l'arborescence (§ 4).
- **Correction :** alignement FR + EN sur les chiffres sourcés (5 584 étiquettes à vérifier, 20 outils MCP listés intégralement, modèles écartés à jour, `datasheet.md` dans le Research Pack).

### 3. Frise et guide du site datés (`site/*.html`)
- **Verdict : VRAI.**
  - `site/fr/index.html` et `site/index.html` : la frise `#avancement` / `#progress` s'arrêtait à **0.21–0.22** alors que la version publiée est **0.24.0** (`data-version` non modifié) ; dans `#mesures` / `#measures`, `Depth Pro 2` manquait parmi les exemples de modèles mesurés puis écartés.
  - `site/fr/guide/index.html` et `site/guide/index.html` :
    - « Avant de commencer » affirmait encore que sur WikiArt « la moitié des œuvres n'a pas d'artiste renseigné […] et il n'y a ni dates ni lieux » (vrai pour `huggan/wikiart` brut, mais périmé depuis `pixplot wikiart-noms` en 0.20.0 : ~8 % sans artiste, ~30 % sans date, lieux toujours absents) ;
    - « 3. Chercher un motif ou un détail » citait encore « une auréole » / `"a halo"` (exemple retiré de la page principale car inefficace en recherche de zone).
- **Correction :** ajout de l'étape **0.23–0.24** dans la frise FR/EN, mention de `Depth Pro 2`, nuance brute vs MMArt dans le guide FR/EN et remplacement de « une auréole » par « a golden halo around the head of a saint » (avec précision sur l'anglais pour les zones).

### 4. Fichiers écrits sur disque dans `docs/FORMATS*.md` et couverture `tests/test_formats.py` / `tests/test_commands_doc.py`
- **Verdict : PARTIELLEMENT VRAI.**
  - `artemis.sqlite`, `coherence.json`, `tiles/`, `datation.npy` et `bench/influence/` étaient déjà décrits dans `docs/FORMATS.fr.md` / `.md`, mais il manquait :
    - dans l'arborescence `<données>/` (§ 1) : `artemis.sqlite`, `artemis.json`, `maps/` ;
    - dans `features/…` (§ 4) : `cell_means_4x4.npy` (`float32` (16, D), § 40) ;
    - dans `analysis/…` (§ 4) : `centroids.npy` (`float32` (K, D)), `hdbscan.npy` (`int32` (N)), `sprites/` (`sheet-*.jpg`, `sprites.json`) ;
    - dans `bench/` (§ 5) : **`<données>/bench/oculometrie/`** (`oculometrie_report.json`, `avatt_extra_dino.npz`, `avatt_extra_zones.npz`, `planche_pourquoi.jpg`, `planche_search_zones.jpg`) ;
    - dans la section ArtEmis (numérotée `## 8.`) : `<données>/artemis.json` (`n`, `counts`, `examples`).
  - Tous ces formats ont été vérifiés en lecture seule sur `data/wikiart81k` (dtypes, formes et clés JSON).
  - `tests/test_formats.py` ne couvrait pas encore `artemis.sqlite` / `artemis.json`, `coherence.json`, `tiles/`, `ordre.npy`, `datation.npy` / `datation.json`, le Research Pack (`.zip`), ni la présence documentaire des fichiers d'influence, d'oculométrie, `cell_means_4x4.npy`, `centroids.npy`, `hdbscan.npy`, `sprites/`.
  - `tests/test_commands_doc.py` couvrait déjà dynamiquement toutes les commandes du parseur (dont `oculometrie`, `influence`, `dater`, `tiles`, `sauvegarde`), mais ne vérifiait pas les options documentées dans les tableaux.
- **Correction :** complétion de `docs/FORMATS.fr.md` et `docs/FORMATS.md` (parité FR/EN conservée), et ajout de 6 tests dans `tests/test_formats.py` couvrant ces formats de bout en bout.

---

## Ce qui reste

- Hors périmètre de cette branche : blocs JSON de `docs/MCP*.md` et `docs/PROPOSITIONS-MISTRAL*.md` (gérés par Mistral).
- Tout le reste des points P3 est vérifié et corrigé ; aucun point bloquant.
