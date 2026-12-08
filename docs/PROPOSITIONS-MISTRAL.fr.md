# Propositions Mistral — papiers récents, idées, skills / MCP / API

[English](PROPOSITIONS-MISTRAL.md) · **Français**

*Dernière mise à jour : 08/12/2026 (corrections : fruit-SALAD, APOLO, SAM 3 ; veille suivante dans [handoff/mistral-veille-2026-12.md](handoff/mistral-veille-2026-12.md)).*

Ce fichier recueille les **propositions** discutées avec Mistral Vibe : papiers scientifiques
récents, nouvelles fonctionnalités, skills, outils MCP, routes API. Ce n'est pas la feuille de
route — la [ROADMAP](../ROADMAP.fr.md) décide. Ce fichier garde la mémoire des pistes : une
proposition qui se fait sort d'ici (CHANGELOG + ARCHITECTURE) et passe en « fait » ; une
proposition écartée garde ses raisons et ses chiffres.

## Comment mettre à jour ce fichier

- Chaque entrée a une **date**, une **source** (papier avec arXiv/DOI, ou discussion) et un
  **statut** : `à tester`, `en cours`, `fait`, `écarté` (avec la raison).
- Les papiers sont rangés par thème, les plus récents d'abord ; ceux marqués « à lire en
  priorité » passent devant.
- On met à jour **les deux langues ensemble** (`PROPOSITIONS-MISTRAL.fr.md` et
  `PROPOSITIONS-MISTRAL.md`), avec la même structure de sections.
- On ajoute les nouvelles entrées en haut des tableaux ; on ne réécrit pas l'historique.

Format d'une mise à jour :

```text
- 2026-11-24 | zones émotionnelles (masques APOLO × zones SigLIP 2) | EmoSEM, arXiv 2504.14658 | à tester (APOLO sur demande d'accès, corrigé le 08/12/2026)
```

## Papiers repérés (2025–2026)

| Papier (date) | Réf. | Pourquoi pour PixPlot | Statut |
|---|---|---|---|
| Characterizing the Aesthetic Defaults of Generative Image Models (déc. 2026) | arXiv 2612.07254 | « Look par défaut » propre à chaque modèle texte→image ; banc de détection d'œuvres générées par IA | repéré (vérifié le 08/12/2026) |
| CBIR centré humain pour les arts visuels, re-classement interactif Rocchio (déc. 2026) | arXiv 2612.03723 | Re-classement pertinent/non pertinent testable **sans GPU** sur nos vecteurs (WikiArt 81 444, 3 critères) | à lire en priorité |
| OpenEmbed : encodeurs multimodaux ouverts 0,8B–9B, données + code + poids (déc. 2026) | arXiv 2612.02432 | Challenger ouvert du regard « sujet » (MMEB-V2, grounding 97,6 à 9B) ; licence Apache 2.0 vérifiée | à lire en priorité |
| Paintscope : une image lisible par couche de VLM (déc. 2026) | arXiv 2612.01558 | Alternative au « Pourquoi ? » par couches du modèle | repéré |
| SAE local-global : décompose les features à plusieurs échelles spatiales (nov. 2026) | arXiv 2611.36612 | Notions SAE *spatiales* (motif, zone) reliées aux zones du « Pourquoi ? » et de la recherche par zone | à lire en priorité |
| Beyond the Vocabulary : interpréter les tokens visuels des LVLM (nov. 2026) | arXiv 2611.36461 | Cadre pour nommer les notions SAE | repéré |
| Granite Embedding Vision R2 : vecteur global + vecteurs de régions, 748 M (nov. 2026) | arXiv 2611.35217 | Encodeur concurrent (orienté pages de documents) ; Apache 2.0 vérifié | repéré |
| JONES-19 : 1 901 motifs d'ornement de 19 cultures (nov. 2026) | arXiv 2611.30558 | Petit corpus ouvert pour tester la recherche de motif par zone | repéré |
| Color Through Time : distributions de couleur sur la peinture occidentale (nov. 2026) | arXiv 2611.23139 | Extension du regard « couleur » (palette fixe en espace perceptuel) | repéré |
| MEDALLION : distiller et attribuer une carte UMAP aux variables d'origine (nov. 2026) | arXiv 2611.08767 | Expliquer la carte 2D (complète les noms de groupes Leiden) | à lire en priorité |
| Signed, Sealed, Leaked : confiance des chaînes d'outils MCP (nov. 2026) | arXiv 2611.06585 | À lire avant tout ajout d'un serveur MCP tiers (la signature ne prouve pas l'exécution) | repéré |
| CAPTOR : grounding texte→patches sans tour texte, par co-occurrences (nov. 2026) | arXiv 2611.05599 | Zones DINOv3 interrogeables directement (évite SigLIP pour certaines recherches de zones) | repéré |
| Computer Vision Applications for Art History : survey (nov. 2026) | arXiv 2611.02649 | Débats des historiens de l'art et pistes de collaboration | repéré |
| Special and General Computational Aesthetics : survey (nov. 2026) | arXiv 2611.01626 | Esthétique computationnelle (IA × philosophie de l'art) | repéré |
| ConstraintMatch : appariement image-texte compositionnel **sans entraînement** (nov. 2026) | arXiv 2611.00784 | Requêtes multi-zones (« main bénissant en haut à droite + crâne en bas ») | à lire en priorité |
| EmbeddingGemma 2 : encodeur multimodal 740 M, espace unifié 768 dims (oct. 2026) | arXiv 2610.37364 | Challenger « sujet » prioritaire (P1) ; Apache 2.0 vérifié | à lire en priorité |
| Conducting Stylistic Analysis of Paintings through an Art-History Agent (août 2026) | arXiv 2608.29644 | Nommer groupes/notions autrement qu'avec Iconclass (features ViT → termes descriptifs) | repéré |
| Pre-viewing context and visual attention in museum scenes (mai 2026) | DOI 10.3389/fpsyg.2026.1783603 | Le cartel/contexte de pré-visite modifie le regard en salle ; protocole de l'étude du regard (HANDOFF) | repéré (CC BY, vérifié le 08/12/2026) |
| Does AI See like Art Historians? (mars 2026) | arXiv 2603.11024 | Grille de lecture pour critiquer nos notions et noms de groupes | repéré |
| A Mixed Diet Makes DINO An Omnivorous Vision Encoder (févr. 2026) | arXiv 2602.24181 | Alignement cross-modal des features DINO (si un regard « profondeur » revenait, § 28) | repéré |
| Qwen3-VL-Embedding & Qwen3-VL-Reranker 2B/8B (janv. 2026) | arXiv 2601.04720 | Encodeur concurrent pour la piste P1 ; Apache 2.0 vérifié | repéré |
| M-ArtAgent + WikiArt Influence Benchmark WIB-100 (2026) | arXiv 2604.07468 | Banc « filiation » équilibré, prêt à l'emploi sur WikiArt | **WIB-100 non publié** ; protocole repris avec Wikidata (`pixplot influence`, ARCHITECTURE § 48) |
| Sparse Autoencoders Learn Monosemantic Features in VLMs (avr. 2025) | arXiv 2504.02821 | Testé sur SigLIP SoViT-400m (notre modèle) ; cadre pour noter nos notions SAE | **fait** : notions floues (`pixplot notions --coherence`, ARCHITECTURE § 49) |
| EmoSEM : segmenter les zones qui suscitent l'émotion (avr. 2025) ; lien avec APOLO / ArtEmis non vérifié | arXiv 2504.14658 | Localiser l'émotion dans le tableau, croisé avec nos 1,6 M zones | à lire en priorité |
| fruit-SALAD, Scientific Data 12:254 (2025) | DOI 10.1038/s41597-025-04529-4, arXiv 2406.01278 | **Corrigé le 08/12/2026** : 10 000 images de fruits *générées* (10 catégories × 10 styles), pas des jugements humains sur des peintures | **écarté** pour un banc « perception humaine » |
| Dare to Plagiarize? (juin 2025) | arXiv 2506.23132 | Détection + retrieval de la source authentique (doublons, filiation) | à lire en priorité |
| SAM 3 : Segment Anything with Concepts (nov. 2025) | arXiv 2511.16719 | Découper un motif par une phrase (« auréole »), déjà dans la ROADMAP | **corrigé le 08/12/2026** : poids à accès sur demande, licence SAM non commerciale (pas Apache) ; à lire, usage local seulement |
| ArtSeek : retrieval late-interaction pour l'art (juil. 2025) | arXiv 2507.21917 | Recherche par texte fine (zones), benchmark PaintingForm | à lire en priorité |
| Patch-to-region, famille ColPali (déc. 2025) ; porte sur des documents, pas sur l'art | arXiv 2512.02660 | Requête multi-zones texte + spatial sur notre grille de zones | à lire en priorité |
| AVAtt : eye-tracking sur peintures (oct. 2026) | arXiv 2610.30481 | Saillance spécifique peintures (16 mouvements, 5 siècles) | à lire en priorité |
| Uncertainty-Aware Art-Historical Dating with VLMs (2026) | arXiv 2608.18984 | Datation visuelle avec intervalle de confiance | à lire en priorité |
| Relational Visual Similarity (déc. 2025) | arXiv 2512.07833 | Analogies A:B::C:? entre œuvres (désaccords, parangone) | repéré |
| jina-clip-v2, CLIP multilingue (déc. 2024) | arXiv 2412.08802 | Challenger SigLIP 2 pour la recherche en français (textbench) | repéré ; poids sous CC BY-NC 4.0 (non commercial) |
| Art Beyond Semantics : sheaf + benchmarks WikiArt+, HertzianaDP (2026) | arXiv 2607.16321 | Représentations multi-relationnelles œuvre/artiste/école | repéré |
| Automating Iconclass : LLM + RAG (oct. 2025) | arXiv 2510.19986 | Nommer groupes et notions sans SigLIP, 92 % sans fine-tuning | repéré |
| VQArt-Bench : VQA art et patrimoine (oct. 2025) | arXiv 2510.12750 | Évaluer quantitativement les réponses du serveur MCP | repéré |
| GeoToken : géolocalisation d'images, local-first (nov. 2025) | arXiv 2511.01082 | Estimer le lieu peint d'un paysage (complète la vue lieux) | repéré |
| Revisiting Wölfflin in the Age of AI, J. Imaging (2025) | doi 10.3390/jimaging11050128 | Comparer à notre axe linéaire/pictural (§ 43) | **référence non vérifiée** (page inaccessible au 24/11/2026) |
| Two-by-two ordinal patterns in art paintings (mars 2025) | arXiv 2503.09844 | Extension de l'entropie de permutation (`pixplot ordre`) | **mesuré, non retenu** (ARCHITECTURE § 47) |
| Forensic Study of Paintings : comparaison de toiles (juin 2025) | arXiv 2506.20272 | Filiation matérielle/atelier (corpus musée, scans HD) | repéré |
| Curating art exhibitions using machine learning (2025) | arXiv 2506.19813 | Proposer un accrochage depuis la carte (Research Pack) | repéré |
| DINOv3 (Meta, août 2025) | arXiv 2508.10104 | Notre regard « forme » ; § 6.1.3 = correspondances de parties (« Pourquoi ? ») | repéré |
| SigLIP 2 (févr. 2025) | arXiv 2502.14786 | Notre regard « sujet » ; variante NaFlex (résolution native, sans letterbox) | repéré |

## Propositions de fonctionnalités

| Priorité | Proposition | S'appuie sur | Banc de réussite | Effort | Statut |
|---|---|---|---|---|---|
| P1 | Challenger ouvert du regard « sujet » : EmbeddingGemma 2 (740 M) d'abord, puis OpenEmbed-2B | arXiv 2610.37364 ; 2612.02432 | `textbench` FR/EN (rang médian), `bench` + `pairs bench` avec IC, `zonebench` sur échantillon de 10k œuvres | 15–60 min d'encodage + bancs | à tester (Apache 2.0 vérifié le 08/12/2026) |
| P1 | Notions SAE local-global (multi-échelles spatiales) sur nos encodeurs | arXiv 2611.36612 | `notions --coherence` (§ 49) vs runs `notions_sujet_20261121-213443` / `notions_forme_20261123-132834` ; test croisé notion ↔ zone | ~3 h GPU (run comparable) | à tester |
| P2 | Re-classement interactif de la recherche (feedback pertinent/non pertinent, Rocchio) | arXiv 2612.03723 | `pairs bench` + relecture utilisateur ; testable **sans GPU** sur nos vecteurs existants | 2–3 j | **fait** (08/12/2026, ARCHITECTURE § 51 : gain modeste, net seulement pour « sujet » sur les paires relues) |
| P2 | Expliquer la carte 2D : attribuer chaque région de l'UMAP aux variables d'origine | MEDALLION, arXiv 2611.08767 | corrélation attribution ↔ étiquettes WikiArt ; complète les noms de groupes Leiden | ? | à tester |
| P1 | Zones émotionnelles : où dans le tableau se situe l'émotion | EmoSEM (arXiv 2504.14658) × APOLO × index de zones (1,6 M) × ArtEmis (55 120 œuvres) | zone prédite dans le masque annoté (vs hasard) ; corrélation de rang zone ↔ émotion dominante ArtEmis ; `zonebench` | ~1 j (+ 1–2 h GPU pour EmoSEM) | à tester (APOLO : formulaire d'accès — 6 781 stimuli dans 4 718 œuvres, Chen et al., ICMR 2024, corrigé le 08/12/2026 ; code/poids EmoSEM non confirmés au 08/12/2026) |
| P1 | Banc « perception humaine » : ~200 paires notées par des humains | ~~fruit-SALAD~~ (synthétique) : source de jugements humains à trouver | classement des regards sur jugements humains, avec IC (`pairs ci`) | 2–3 j | en attente d'une vraie source |
| P1 | Datation prédictive + IC pour les œuvres sans date | arXiv 2608.18984 | erreur médiane en années + IC calibrés sur les 56 794 datées | 1–2 j | **fait** : `pixplot dater`, ARCHITECTURE § 45 |
| P1 | Recherche en français challengée (jina-clip-v2, SigLIP 2 NaFlex) | arXiv 2412.08802 | `textbench` FR/EN, IC compris | 1 j | à tester |
| — | Les 4 autres paires de Wölfflin en axes conceptuels | J. Imaging 2025 | même banc que § 43 (AUC + Spearman dates) | — | **écarté** : déjà mesuré (§ 43, banc de DeepSeek) ; ces quatre couples ne tiennent pas, le résultat s'inverse selon la phrase ou le genre |
| P2 | Graphe d'influence « qui reprend qui » en vue node-link | WIB-100, arXiv 2604.07468 | R@10 sur WIB-100 + 9 paires filiation | 1–2 sem. | à tester |
| P2 | Saillance prédite : « où regarde-t-on » (fiche + couche carte) | AVAtt, SPGen | NSS/AUC vs fixations humaines | 3–5 j | à tester |
| P2 | Analogies visuelles A est à B comme C est à ? | arXiv 2512.07833 | paires « même composition » / « filiation » | 3–5 j | à tester |
| P2 | Motifs découpés par phrase (SAM 3), recherchés dans tout le corpus | arXiv 2511.16719 | RichArt + cross-corpus | 1–2 sem. | à tester (licence SAM non commerciale, accès sur demande) |
| P2 | Requête multi-zones : « main qui bénit en haut à droite + crâne en bas » | ConstraintMatch (arXiv 2611.00784, sans entraînement) + CAPTOR (arXiv 2611.05599) ; Patch-to-region 2512.02660 confirmé hors sujet (documents scannés), ArtSeek | 50 requêtes composées, rang de l'œuvre visée | 1–2 sem. | à tester |
| P2 | Nommer les notions SAE par LLM + RAG Iconclass | arXiv 2510.19986 | relecture des 489 notions nommées (cf. § 23) | 2–3 j | à tester |
| P3 | Graphe de connaissances Wikidata (artistes, mouvements, lieux) | source à trouver (arXiv 2602.19133 est un jeu de données d'entités nommées, FRAME, pas « ArtContext ») | requêtes vérifiables sur Wikidata | 1–2 sem. | à tester |
| P3 | Banc VQA pour évaluer le serveur MCP | VQArt-Bench | score du MCP sur questions d'art | 3–5 j | à tester |
| P3 | Géo-localisation des paysages peints | GeoToken | lieux estimés vs métadonnées `places` | 3–5 j | à tester |
| P3 | Proposition d'accrochage depuis la carte | arXiv 2506.19813 | parcours jugé par l'utilisateur | 1 sem. | à tester |
| P3 | Détection d'œuvres générées par IA dans « À vérifier » | source à trouver (arXiv 2511.22471 porte sur la détection d'images falsifiées avec DINOv3, pas sur l'art ; « ArtUnmasked » introuvable) | corpus étiqueté IA/humain | 3–5 j | à tester |
| P3 | Toile / atelier (filiation matérielle) | arXiv 2506.20272 | corpus musée avec scans HD (Paris Musées) | ? | écarté pour WikiArt (pas de scans HD) |

## Skills, MCP et API

| Surface | Proposition | Critère d'acceptation | Statut |
|---|---|---|---|
| skill | `pixplot-bench` : créer/étendre un banc, IC 95 %, § ARCHITECTURE datée | un assistant lance un banc de bout en bout | à tester |
| skill | `pixplot-encoder` : évaluer un nouvel encodeur (licence, registry, NOT_KEPT, bancs) | procédure suivie pour un encodeur | à tester |
| skill | `pixplot-release` : semver + 7 fichiers + tag + release bilingue | `pytest` passe après bump | à tester |
| skill | `pixplot-doc` : parité FR/EN, COMMANDS/FORMATS, HANDOFF en fin de session | tests de parité passent | à tester |
| skill | `pixplot-audit` : relecture façon Argon (vérifier avant corriger) | rapport numéroté actionnable | à tester |
| skill | `pixplot-papers` : veille littérature (arXiv/HAL), fiche de lecture, proposition ROADMAP | une fiche par papier, lien chantier | à tester |
| skill | `pixplot-licences` : checklist licence avant téléchargement, data/ hors git | aucun téléchargement sans case cochée | à tester |
| skill | `pixplot-mcp` : ajouter un outil MCP en 6 étapes (code → doc FR/EN → README → site → test) | un outil ajouté de bout en bout | à tester |
| MCP | `estimate_date(id)` : datation visuelle + IC | IC calibrés sur œuvres datées | à tester |
| MCP | `emotion_zones(id)` / `saliency(id)` | masque APOLO / fixations AVAtt | à tester |
| MCP | `find_influence(id, k)` : sources et dérivées | WIB-100 + paires filiation | à tester |
| MCP | `segment_motif(id, phrase)` : SAM 3 + recherche cross-corpus | RichArt | à tester (licence) |
| MCP | `search_composed([{text, region}…])` : requête multi-zones | 50 requêtes composées | à tester |
| MCP | `analogy(a, b, c)` : A:B::C:? | paires composition/filiation | à tester |
| MCP | `bench_results()` / `run_bench(name)` : bancs depuis le LLM | VQArt-Bench pour auto-évaluation | à tester |
| MCP | `list_runs()` / `run_status(name)` : piloter les calculs longs | run suivi sans terminal | à tester |
| MCP | `save_pairs()` / `export_bench()` : copier pairs.csv, notebook, noms vers `bench/` | chantier « sauvegarde data/ » | **fait autrement** : commande `pixplot sauvegarde` (24/11/2026) |
| API | `GET /api/runs` + `/api/runs/{id}/progress` (SSE) | progression visible dans l'Atlas | à tester |
| API | `/api/artwork/{id}/emotion-zones`, `/saliency`, `/date-estimate` | panneaux dans la fiche | à tester |
| API | `GET /api/analogy`, `POST /api/search/regions`, `POST /api/segment` | comparateur + recherche avancée | à tester |
| API | `GET /api/influence/graph` : vue node-link du graphe de filiation | graphe dessiné dans l'Atlas | à tester |
| API | `GET /api/export/iiif` : Research Pack en collection IIIF Présentation 3 | pack rechargeable par `import-iiif` | à tester |
| API | `GET /api/bench` : résultats des bancs (IC) pour un panneau « Mesures » | IC à 95 % affichés | à tester |
| API | `GET /api/health` + pagination sur `/api/map`, `/api/search` | test machine vierge (condition 1.0) | à tester |

## Historique des mises à jour

- 2026-11-24 — Création du fichier : analyse de la codebase en lecture seule, revue de
  littérature 2025–2026, propositions de fonctionnalités et de skills / MCP / API.
- 2026-11-24 — Relecture par Claude : les 24 références vérifiées à la source (arXiv, éditeurs). 19 justes ;
  3 fausses corrigées (SigLIP 2 = 2502.14786 ; 2602.19133 et 2511.22471 ne correspondent pas à « ArtContext » et
  « ArtUnmasked ») ; 2 non vérifiables (fruit-SALAD, J. Imaging) ; EmoSEM sans lien établi avec APOLO / ArtEmis.
  Wölfflin (4 autres paires) écarté car déjà mesuré (§ 43) ; sauvegarde faite (`pixplot sauvegarde`).
- 2026-11-25 — Claude : motifs ordinaux mesurés, non retenus (§ 47) ; banc « influence » d'après Wikidata, WIB-100
  n'étant pas publié (§ 48) ; cohérence des notions d'après Pach et al. : notions floues (§ 49).
- 2026-12-08 — Veille Mistral ([handoff/mistral-veille-2026-12.md](handoff/mistral-veille-2026-12.md), chaque référence rouverte
  à la source via le MCP arXiv) : 21 papiers vérifiés ajoutés en tête de « Papiers repérés » (OpenEmbed, EmbeddingGemma 2,
  SAE local-global, MEDALLION, ConstraintMatch, CAPTOR, Rocchio/CBIR… ; « hors sujet » exclus) ; corrections fruit-SALAD
  (10 000 images de fruits *générées*, pas des jugements humains), APOLO (formulaire d'accès), SAM 3 (gated, licence non
  commerciale) ; 3 pistes prioritaires « à tester » (challenger « sujet » EmbeddingGemma 2 / OpenEmbed, notions SAE
  local-global, zones émotionnelles EmoSEM — ligne P1 existante complétée, pas dupliquée) ; re-classement Rocchio et
  MEDALLION ajoutés, ConstraintMatch/CAPTOR fusionnés avec la ligne « Requête multi-zones » existante, le tout « à tester ».
