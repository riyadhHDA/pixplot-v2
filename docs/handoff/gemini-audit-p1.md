# Compte rendu — Audit P1 (sécurité, intégrité et cas limites)

*Assistant : Gemini 4 Neon · Branche : `t3/audit-p1-securite-integrite` · Date : 08/12/2026*

## Résumé

Les 6 points P1 de l'audit ont été vérifiés dans le code avant toute modification. Tous se sont révélés fondés (aucun faux positif) et ont été corrigés de façon courte et localisée, avec un test dédié pour chacun dans `tests/test_audit_p1.py` (sur le petit corpus synthétique de `tests/conftest.py`).

## Ce qui est corrigé

1. **CSRF avec `Origin: null` (`pixplot/api/app.py`)**
   - *Constat* : le middleware `same_machine_only` exemptait explicitement `origin != "null"` pour les méthodes d'écriture (`POST`, `PUT`, `PATCH`, `DELETE`), laissant passer les requêtes issues d'un `<iframe>` en bac à sable, d'une URI `data:` ou d'un fichier `file://`.
   - *Correction* : dès qu'un en-tête `Origin` est présent sur une requête d'écriture, `null` (quelle que soit la casse), une chaîne vide ou toute origine qui ne correspond pas exactement à l'hôte de l'Atlas est refusée (HTTP 403). Les appels sans `Origin` (scripts locaux, `curl`, tests) restent acceptés.

2. **Traversée de chemin sous Windows sur `{space}` (`pixplot/api/app.py`, `pixplot/analysis/communities.py`, `pixplot/analysis/spacemaps.py`)**
   - *Constat* : `/api/communities/{space}` et `/api/layout/{space}` construisaient directement `communities/{space}.npz` et `maps/{space}.npy`. Sous Windows, un paramètre comme `..%5Ccoords` (décodé en `..\coords`) permettait de sortir du sous-dossier et de lire un autre fichier `.npy`/`.npz` du run. Les autres routes de `app.py` (`/api/artwork/{id}`, `/api/correspond`, `/api/notions`, `/api/tiles/...`, `/api/thumb/...`, `/api/sprites/...`) ont été vérifiées et ne présentaient pas ce risque.
   - *Correction* :
     - Dans `app.py` : validation stricte du nom (`^[A-Za-z0-9_-]+$`, HTTP 400 sinon) et liste blanche des regards connus/disponibles (`data.spaces.runs`, `communities.available(...)`, `available_maps(...)`, `forme_localmap`), tout en conservant HTTP 404 pour un nom syntaxiquement valide mais absent.
     - Défense en profondeur : `communities.load` et `spacemaps.load_space_map` refusent aussi tout nom contenant des caractères hors `[A-Za-z0-9_-]`.

3. **Écritures non atomiques et accès concurrents (`pixplot/analysis/pairbench.py`, `pixplot/analysis/review.py`, `pixplot/analysis/order.py`, `pixplot/index/textzones.py`, `pixplot/catalog/artemis.py`, `pixplot/api/app.py`)**
   - *Constat* :
     - `pairs.csv` (`pairbench.save_pairs`) et `review_log.csv` (`review.unlog` / `log_decision`) écrivaient directement dans le fichier cible sans verrou ; deux requêtes rapides en mode relecture (threadpool FastAPI) pouvaient se chevaucher et tronquer ou perdre des annotations.
     - `done.npy` (`textzones.py`, écrit toutes les 60 s) et `ordre.npy` (`order.py`, écrit toutes les 10 000 œuvres) utilisaient `np.save` directement sur le fichier cible.
     - `artemis.sqlite` (`artemis.build_artemis_db`) faisait `unlink()` puis `rename()` au lieu de `os.replace()`.
   - *Correction* :
     - Écritures atomiques via fichier temporaire dans le même dossier, `flush()` + `os.fsync()`, puis `os.replace()` (avec nettoyage du temporaire en cas d'erreur) pour `pairs.csv`, `review_log.csv`, `ordre.npy` et `done.npy`.
     - Verrous `threading.RLock()` dans `pairbench.py` et `review.py`, plus un verrou `pairs_lock` dans `app.py` pour sérialiser les opérations composées de `/api/pairs`, `/api/review` et `/api/review/undo`.
     - Remplacement atomique `os.replace(tmp_path, db_path)` dans `artemis.py`.

4. **Robustesse de `list_runs` face à un `manifest.json` corrompu (`pixplot/runs.py`)**
   - *Constat* : un `manifest.json` tronqué, illisible ou incomplet faisait planter `list_runs()` (et par ricochet `pixplot serve`, `status`, etc.).
   - *Correction* : les dossiers dont `manifest.json` est illisible ou ne contient pas les clés minimales (`name`, `status`, `created`) sont ignorés avec un avertissement `RuntimeWarning` (`warnings.warn`).

5. **Divergence de l'émotion `"excitement"` (`pixplot/catalog/artemis.py`, `pixplot/catalog/wikiart_names.py`)**
   - *Constat* : `wikiart_names.py` traduisait `"excitement"` par `"excitation"` (déjà importé dans `catalog.sqlite` pour WikiArt 81k en 0.20.0), alors que `artemis.py` traduisait `"excitement"` par `"enthousiasme"`.
   - *Correction* : `artemis.EMOTIONS_FR` devient la source unique, importée par `wikiart_names.py` (plus de duplication). La valeur unifiée est `"excitation"` afin de rester cohérente avec les métadonnées déjà présentes dans `catalog.sqlite` ; `"enthousiasme"` reste accepté comme alias lors d'une recherche dans `ArtEmisStore.search()`.

6. **Cas limites (petit corpus, EXIF, vignettes absentes côté MCP)**
   - **Vignettes absentes côté MCP (`pixplot/mcp/server.py`)** : `view_artwork`, `compare_artworks` et `why_similar` ouvraient directement la vignette 1024 px et levaient `FileNotFoundError` si elle manquait. Un utilitaire `open_artwork_image()` tente désormais la vignette 1024 px, puis 256 px, puis l'image originale, et lève un `ValueError` explicite si aucune image n'est présente.
   - **EXIF corrompu (`pixplot/imageio.py`)** : `open_image()` intercepte désormais les erreurs de `ImageOps.exif_transpose()` (bloc EXIF abîmé) pour charger l'image telle quelle au lieu d'échouer, et force `im.load()` avant la fermeture du fichier.
   - **Petit corpus (`pixplot/analysis/layout.py`, `pixplot/index/textzones.py`)** :
     - `reduce_pca` gère le cas `len(X) < 2` sans demander `n_components=0`.
     - `run_umap` borne `n_components` à `len(Z) - 2` lorsque `len(Z) > 3` (évite l'échec d'initialisation spectrale avec HDBSCAN sur 10 œuvres).
     - `analyze` borne `n_clusters` à `len(ids)`.
     - `textzones.build_zone_index` borne le nombre de composantes PCA à `min(pca_dim, sample.shape[1], len(sample))` (évite un plantage sur un petit corpus de moins de 13 œuvres).

## Ce qui était faux dans l'audit

Aucun faux positif sur les 6 points vérifiés : tous correspondaient à un comportement réel dans le code.

## Ce qui reste / hors périmètre

- Les tests d'écriture atomique ne couvrent pas les écritures ponctuelles en fin de run de `layout.py` ou `spacemaps.py` (`coords.npy`, `clusters.npy`, etc.) car celles-ci se font dans un nouveau dossier de run au statut `running` (jamais lu par `list_runs(..., status="complete")` tant que `run.complete()` n'est pas appelé).
- Aucune modification de version, de `CHANGELOG`, de `docs/HANDOFF.md` ni de `catalog.sqlite`.

## Ce que l'utilisateur doit décider

- **Traduction française d'`"excitement"` (ArtEmis)** : nous avons unifié sur `"excitation"` pour ne pas créer d'écart avec `data/wikiart81k/catalog.sqlite` déjà importé. Si vous préférez `"enthousiasme"` (plus naturel en histoire de l'art), il suffira de modifier une ligne dans `pixplot/catalog/artemis.py` (`EMOTIONS_FR["excitement"]`) et de mettre à jour la clé `emotion` dans `catalog.sqlite`.

## Validation

- Suite de tests : `174 passed` (165 existants + 9 nouveaux dans `tests/test_audit_p1.py`).
