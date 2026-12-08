# Compte rendu — re-classement interactif Rocchio (`t3/rocchio-reclassement-interactif`)

*Auteur : Gemini 4 Neon · 08/12/2026.*

## Ce qui a été fait

1. **Formule et banc simulé (`pixplot/analysis/rocchio.py`, `pixplot pairs rocchio`)** :
   - Formule vectorielle pure `rocchio_query(q, pos, neg, alpha, beta, gamma)` normalisée L2 (sans GPU), avec support d'une ou plusieurs œuvres de départ et repli propre si la somme s'annule.
   - Commande `pixplot pairs rocchio` (options `--spaces`, `--rounds`, `--pairs`, `--boot`, `--seed`), documentée dans `docs/COMMANDS.fr.md` et `docs/COMMANDS.md`.
   - Protocole : sur les 978 paires `validée` hors `temoin` de `data/wikiart81k/bench/pairs.csv` (128 annotées, incluant les 104 de `bench/wikiart81k_pairs.csv`, et 850 métadonnées), partage 50/50 stratifié par **paire** (487 réglage, 491 test, graine 0). Requêtes filtrées au rang initial > 10 ; top 20 jugé hors cible B (jamais divulguée) sur 1 à 3 tours selon le critère du type de paire (`artist` pour `meme_main`, `style` pour `meme_facture`/`meme_palette`, `genre` sinon avec repli `style`). Grille de 30 couples $(\alpha=1, \beta, \gamma)$ réglée sur la moitié 1, évaluée sur la moitié 2 face à un **témoin hasard à effectifs égaux** $(n_+, n_-)$, avec IC 95 % appariés par bootstrap sur les paires (2 000 tirages).
   - Rapport écrit dans `C:\Users\Riyadh\Documents\Pixplot V2\data\wikiart81k\bench\rocchio\rocchio_report_dinov3_vitb16_20261116-111508.json`.

2. **Mesures (moitié de test hors échantillon, tour 3)** :
   - **Sujet** (SigLIP 2, α=1,0, β=1,0, γ=0,75) :
     - Métadonnées ($n=848$, 425 paires) : rang médian **10 410 → 8 253** (témoin 10 250), centile 0,779 → **0,804**, Δ vs témoin **+0,0276 [+0,0227 ; +0,0327]**, *p* < 0,001.
     - Annotées ($n=106$, 60 paires) : rang médian **17 194 → 14 722** (11 642 au T1, témoin 16 652), centile 0,654 → **0,694** (0,707 au T2), Δ vs témoin **+0,0236 [+0,0116 ; +0,0367]**, *p* < 0,001 (IC exclut 0 aux trois tours).
   - **Forme** (DINOv3, α=1,0, β=0,75, γ=0,75) :
     - Métadonnées ($n=847$, 425 paires) : rang médian **16 054 → 13 618** (témoin 16 409), centile 0,726 → **0,749**, Δ vs témoin **+0,0215 [+0,0158 ; +0,0273]**, *p* < 0,001 (67–78 % améliorées).
     - Annotées ($n=106$, 60 paires) : centile 0,647 → 0,671, Δ vs avant +0,0223 [+0,0049 ; +0,0414], Δ vs témoin +0,0121 [−0,0065 ; +0,0315], *p* = 0,207.
   - **Touche** (DINOv3 L6, α=1,0, β=2,0, γ=0,75) :
     - Métadonnées ($n=845$, 423 paires) : rang médian **20 454 → 16 534** (témoin 19 997), centile 0,688 → **0,720**, Δ vs témoin **+0,0333 [+0,0266 ; +0,0401]**, *p* < 0,001.
     - Annotées ($n=113$, 62 paires) : Δ vs témoin +0,0076 [−0,0071 ; +0,0239], *p* = 0,335.
   - **Couleur** (CIELAB, α=1,0, β=1,0, γ=0,75) :
     - Métadonnées ($n=850$, 425 paires) : rang médian **31 334 → 28 888** (témoin 30 430), centile 0,590 → **0,600**, Δ vs témoin **+0,0096 [+0,0043 ; +0,0151]**, *p* = 0,001.
     - Annotées ($n=114$, 61 paires) : Δ vs témoin −0,0053 [−0,0167 ; +0,0062], *p* = 0,408.

3. **API et interface Atlas (critère rempli : IC exclut 0)** :
   - `Spaces.search_vector` (`pixplot/api/spaces.py`), `AtlasData.refine_neighbors` (`pixplot/api/data.py`), route `POST /api/refine` (`pixplot/api/app.py`, accepte `space`/`regard`, `relevant`/`pertinentes`, `irrelevant`/`non_pertinentes` ; défauts α=1,0, β=0,75, γ=0,5 ; exclut les œuvres de départ et les non pertinentes).
   - Atlas (`web/atlas-panneaux.js`, `web/atlas.css`) : boutons accessibles au clavier « + » et « − » (`aria-pressed`, `aria-label`, sans imbrication de `<button>`) sur chaque voisine hors regard `posture`, barre « Affiner » / « Réinitialiser » et bandeau rappelant que la liste affinée est une piste calculée d'après les choix de l'utilisateur. Carnet et export Research Pack reprennent la liste affinée si active.
   - Vérifié dans l'Atlas 81k sur le port 8770 (`#oeuvre-8038`) : 20 cartes voisines rendues, `+` / `−` / `Affiner` / `Réinitialiser` fonctionnels, bandeau « piste » affiché, **0 erreur console**, serveur arrêté après vérification.

4. **Documentation et tests** :
   - Section **§ 51** ajoutée dans `ARCHITECTURE.fr.md` et `ARCHITECTURE.md` (parité vérifiée par `test_doc_parity.py`).
   - `tests/test_rocchio.py` (6 tests couvrant formule, critère/partage, bootstrap apparié, banc + CLI sur `atlas_env`, et route `POST /api/refine`).

## Ce qui reste / décisions pour l'intégrateur

- Fusion dans `main`, mise à jour de `CHANGELOG.fr.md` / `.md`, `docs/HANDOFF.md` et `docs/PROPOSITIONS-MISTRAL.fr.md` / `.md` (laissés intacts selon les règles de copie de travail).
- Poids par défaut en interface fixés à $(\alpha=1{,}0, \beta=0{,}75, \gamma=0{,}5)$ (plus doux que $\gamma=0{,}75$ pour un historique de 1–2 rejets à la main) ; ajustables au besoin par paramètre API.
