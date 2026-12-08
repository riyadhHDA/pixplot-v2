# Audit P2 — Atlas web et accessibilité WCAG 2.2

*Date : 08/12/2026 · Assistant : Gemini 4 Neon · Branche : `t3/audit-p2-atlas-web`*

Vérification dans le code et correction des 5 points P2 de l'audit avant la 1.0, sans framework et sans refaire le design.

---

## Bilan point par point

### 1. Compteur `state.measuresSeq` partagé (`#fiche-measures` / `#fiche-artemis`)
- **Verdict : VRAI.** Dans `web/atlas-panneaux.js`, les deux blocs dépliables incrémentaient et testaient le même `state.measuresSeq`. Ouvrir les deux coup sur coup faisait jeter la première réponse, laissant son bloc figé sur « Calcul… » / « Chargement… ».
- **Correction :** ajout de `state.artemisSeq` dans `web/atlas-base.js`, dédié à `#fiche-artemis` ; vérification de `state.selected !== d.id` étendue aussi aux blocs `catch` des deux panneaux (`web/atlas-panneaux.js`).
- **Vérification :** sur l'Atlas 81k (œuvre n° 1), ouverture simultanée de `#fiche-measures` et `#fiche-artemis` → les deux se chargent et s'affichent correctement.

### 2. Courses dans `openCompare` et `web/atlas-revue.js`
- **Verdict : VRAI.**
  - `openCompare` (`web/atlas-panneaux.js`) enchaînait `/api/compare` et `/api/pairs` sans numéro de séquence : une fermeture ou un retrait rapide pouvait laisser une réponse périmée écraser `#compare-body`.
  - Dans `web/atlas-revue.js`, les panneaux latéraux (`renderCorpus`, `renderPairs`, `renderDisagreements`, `renderSuspects`, `renderDuplicates`) utilisaient déjà `panelTurn()` / `panelStale(seq)`, mais la **relecture rapide** (`openReviewSession`, `loadReviewQueue`, `showReviewCard`, `reviewDecide`, `reviewUndo`) n'avait aucun numéro de session (`rv.seq`) et `openReviewSession` ne posait pas `rv.busy = true`. De plus, dans `renderPairs`, un clic sur « Valider » / « Rejeter » rappelait `renderPairs(status)` sans vérifier `panelStale(seq)`.
- **Correction :**
  - `state.compareSeq` + `closeCompare()` (`web/atlas-panneaux.js`, `web/atlas-ui.js`), appel de `clearWhy()` à l'ouverture et à la fermeture, abandons après chaque `await` si périmé.
  - `rv.seq` dans `web/atlas-revue.js` : chaque ouverture/fermeture incrémente `rv.seq` ; `loadReviewQueue`, `showReviewCard`, `reviewDecide` et `reviewUndo` ignorent toute réponse d'une session close ou remplacée ; bouton `[data-set]` de `renderPairs` désactivé pendant l'envoi et protégé par `!panelStale(seq)`.
  - *Note sur `web/atlas-recherche.js:97` :* cette branche partait avant le correctif P0 de `main` (`fmt` non défini dans `runArtemisSearch`). La ligne a été alignée à l'identique (`res.total_matches.toLocaleString("fr-FR")`) pour permettre la vérification sans erreur console dans l'Atlas 81k ; la fusion avec `main` sera sans conflit (ou triviale).

### 3. Survol en vue Tuiles : balayage linéaire $O(N)$ (`web/atlas-carte.js`)
- **Verdict : VRAI.** `pickRowAt(wx, wy)` parcourait les 80 716 positions à chaque mouvement de souris.
- **Correction :** grille spatiale uniforme 128 × 128 en tableaux typés (`Int32Array` `head`/`next`, liste chaînée par rang décroissant dans chaque case), construite paresseusement et reconstruite si `state.posVersion` change. Garantit exactement la même œuvre retournée (rang le plus élevé, dessinée au-dessus) que le balayage linéaire.
- **Mesure dans le navigateur (WikiArt 81k, `n = 80 716`, `useTiles() = true`, `zoom = -1,56`, mêmes 2 000 coordonnées déterministes graine 42) :**

| Mesure | Avant (linéaire) | Après (grille 128×128) | Gain |
|---|---|---|---|
| Construction de la grille (une fois) | — | **2,3 ms** | — |
| 2 000 appels mixtes (1 000 sur œuvres + 1 000 aléatoires) | 52,4 ms (0,0262 ms/appel) | **1,3 ms** (0,0006 ms/appel) | **× 40** |
| 1 000 appels sur œuvres (hits) | 3,5 ms (0,0035 ms/appel) | **0,5 ms** (0,0005 ms/appel) | **× 7** |
| 1 000 appels en zone vide (misses, pire cas) | 90,9 ms (0,0909 ms/appel) | **0,2 ms** (0,0002 ms/appel) | **× 455** |
| Résultats identiques (somme de contrôle `3473107386`, 1 431 hits) | oui | **oui (100 % identique)** | — |

### 4. `onerror` manquant sur les workers HD (`web/atlas-carte.js`)
- **Verdict : VRAI.** Les deux workers créés dans `hdWorker()` n'avaient ni `onerror` ni `onmessageerror` : une erreur de chargement ou un plantage laissait leurs lots bloqués dans `hdJobs`, `t.pending` et `hdActive`, finissant par bloquer tout chargement HD une fois `hdActive === HD_PARALLEL`.
- **Correction :** suivi de l'index du worker par lot dans `hdJobs`, ajout de `w.onerror`, `w.onmessageerror` et `hdFailWorker()` (libère `hdJobs`, décrémente `hdActive`, retire de `t.pending`, relance via `hdRetry` et `hdPump`), plus `try/catch` sur `new Worker` et `postMessage`.

### 5. Accessibilité WCAG 2.2 (sans refaire le design)
- **Verdict : VRAI.**
  - **Boîtes de dialogue modales (`#help`, `#compare`, `#review`) :** ajout de `aria-modal="true"`, `aria-labelledby="compare-title"` et `tabindex="-1"` (`web/index.html`) ; assistants `openDialog` / `closeDialog` / `trapModalFocus` (`web/atlas-base.js`, `web/atlas-ui.js`, `web/atlas-panneaux.js`, `web/atlas-revue.js`) qui posent `inert` sur l'arrière-plan (`.top`, `#layout-root` et dialogues sous-jacents), piègent `Tab` / `Shift+Tab`, déplacent le focus à l'ouverture et le rendent à l'élément déclencheur à la fermeture ; `Échap` ferme et restaure le focus (y compris pour `#view-menu`). Dans `reviewKeys`, `Entrée` et `Espace` laissent désormais agir les boutons/liens focalisés au clavier dans `#review` tout en gardant le flux rapide quand le focus est sur le dialogue.
  - **Éléments cliquables non-boutons atteignables au clavier :**
    - `<li class="group">` (`web/atlas-panneaux.js`) : `tabindex="0"`, `role="button"`, `aria-pressed` synchronisé, activation `Entrée`/`Espace` sans intercepter les liens Iconclass internes.
    - Lignes de légende `.legend .row[data-code]` (`web/atlas-couleurs.js`) : converties en `<button type="button" class="row">`.
    - Vignettes cliquables du carnet `.entry-thumbs` (`web/atlas-panneaux.js`) et des voisines suspectes `.s-neigh` (`web/atlas-revue.js`) : enveloppées dans `<button type="button" class="thumb-btn" aria-label="…">`.
    - Noms accessibles (`aria-label`) ajoutés aux boutons-vignettes sans texte (`.pair-thumbs button`, `.s-main`).
  - **`prefers-reduced-motion` :** règle `@media (prefers-reduced-motion: reduce)` dans `web/atlas.css` ; `flyTo()` passe `transitionDuration: 0` sans interpolateur et `scrollZoom.smooth` est désactivé si mouvement réduit (`web/atlas-carte.js`).
  - **Contrastes mesurés (WCAG 1.4.3 AA = 4,5:1) :**
    - `--text` (`#e9e6df`) sur `--bg` à `--panel-3` : **12,08:1 à 15,37:1** (conforme).
    - `--muted` (`#9b978e`) sur `--bg` à `--panel-3` : **5,17:1 à 6,58:1** (conforme).
    - `--accent` (`#e0b040`) et `--accent-2` (`#f2d98a`) sur surfaces sombres : **7,50:1 à 13,75:1** ; texte sombre sur `--accent` : **8,90:1 à 9,12:1** (conforme).
    - **Seul échec net :** `.rv-types-count .zero` (`--muted` à `opacity: 0.5` sur `#0a0a0b` ≈ `#53514d`) = **2,50:1** (< 4,5:1) → relevé à `opacity: 0.8` (**4,78:1**, conforme).
    - `.entry-title:focus` : suppression de `outline: none` pour conserver l'anneau `:focus-visible`.

---

## Vérification

- **Atlas 81k** (`pixplot --data data/wikiart81k serve --port 8770`, navigateur) :
  - Ouverture de l'aide, fermeture `Échap`, `inert` et retour du focus : OK.
  - Fiche d'œuvre n° 1 + ouverture simultanée `#fiche-measures` et `#fiche-artemis` : OK.
  - Comparateur (2 œuvres), `aria-modal`, `inert`, focus piégé, fermeture `Échap` et retour du focus : OK.
  - Relecture rapide (touche `R`), `aria-modal`, `inert`, carte chargée, fermeture `Échap` et retour du focus : OK.
  - Recherche ArtEmis (« lonely ») : 60 œuvres affichées · 2 366 phrases correspondantes : OK.
  - Vue Tuiles au zoom éloigné (`useTiles() === true`), benchmark `pickRowAt` avant/après : OK.
  - Console navigateur : **0 erreur**, **0 erreur réseau**.
- **Tests :** `pytest -q tests` → **174 passés**.

## Ce qui reste

- Rien de bloquant sur les 5 points P2.
- Hors périmètre P2 (à voir plus tard si souhaité) : navigation fléchée APG dans les onglets `role="tablist"` des regards (`.spaces`), et audit complet au lecteur d'écran (NVDA) non réalisable automatiquement.
