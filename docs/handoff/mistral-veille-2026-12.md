# Veille Mistral — décembre 2026 (compte rendu de recherche)

*Rédigé le 08/12/2026 par Mistral Vibe, sous-agent recherche, à la demande du thread T3. Périmètre : ce qui est paru (ou a été remarqué) depuis le compte rendu du 24/11/2026 ([docs/PROPOSITIONS-MISTRAL.fr.md](../PROPOSITIONS-MISTRAL.fr.md)), et ce qui avait été manqué alors. Aucun calcul lancé, aucun modèle téléchargé, aucun autre fichier modifié.*

**Méthode de vérification.** Chaque référence ci-dessous a été ouverte et relue à la source le 08/12/2026 : page `arxiv.org/abs/<id>` (titre, auteurs, date de soumission), page DOI ou revue (titre, auteurs, date), ou carte Hugging Face / dépôt GitHub (licence). Les identifiants notés « non vérifié » n'ont pas pu être ouverts et ne sont pas des références sûres. Les licences des modèles ont été lues sur les cartes HF (champ `license` de l'API) ou le fichier LICENSE du dépôt.

---

## 1. Nouveautés depuis le 24/11/2026 (soumissions de novembre–décembre 2026)

Toutes les références de cette section ont été vérifiées sur arXiv le 08/12/2026.

| arXiv | Soumis | Titre (auteurs) | Ce que c'est |
|---|---|---|---|
| 2612.02432 | 01/12/2026 | OpenEmbed: A Family of Frontier Multimodal Embedding Models with Open Data, Code, and Weights (Liu, Zhang, Yao, Zheng, Zhou, Xie — UCSC/UNC/Berkeley) | Famille d'encodeurs multimodaux 0,8B–9B (base Qwen3.5), données + code + poids ouverts ; 81,1 sur MMEB-V2 à 9B dont 97,6 en grounding ; dépasse VLM2Vec-V2 de 14 points à 2B |
| 2612.03723 | 02/12/2026 (v2 07/12) | Human-centric Content-based Image Retrieval for the Visual Arts (Nadisic, Coudyzer, Pizurica — Univ. Gand) | CBIR pour l'art évalué sur WikiArt (81 444 peintures) selon 3 critères (style, artiste, iconographie chrétienne) ; encodeur auto-supervisé généraliste + re-classement interactif de type Rocchio (feedback positif/négatif) |
| 2612.01558 | 01/12/2026 | Paintscope: Every Layer Holds a Picture (Cheng, Qi, Fang, Zhu, Zhu, Zhou) | Interprétabilité des VLM : chaque couche du modèle, restreinte aux premières couches d'attention, produit une image lisible via un générateur partageant les poids du VLM |
| 2612.07254 | 04/12/2026 | Characterizing the Aesthetic Defaults of Generative Image Models (Bohacek, Panda, Fein, Singhal, Fiore, Freeman, Agrawala) | Caractérise le « look par défaut » propre à chaque modèle texte→image quand on ne demande aucun style |
| 2611.35217 | 25/11/2026 (v2 04/12) | Granite Embedding Vision R2 (Awasthy, Yang, Trivedi, Barker, et al. — IBM) | Encodeur d'embeddings 748 M multilingue pour la recherche de pages par image ; sort un vecteur global + des vecteurs de régions |
| 2611.36612 | 26/11/2026 | Local-Global Sparse Autoencoders for Multiscale Interpretability in Vision Models (Benou, Riklin Raviv) | SAE « local-global » : décompose les features d'un modèle de vision à plusieurs échelles spatiales en même temps, pour relire les concepts fins et globaux |
| 2611.36461 | 26/11/2026 | Beyond the Vocabulary: Interpreting Visual Tokens in Large-Scale Vision-Language Models (Kitano, Nishida, Sakajo, Kamigaito, Watanabe) | Interprète ce que représentent les tokens visuels à l'intérieur du modèle de langage d'un LVLM |
| 2611.23139 | 17/11/2026 | Color Through Time: Distributions, Sparsity and Dominance in Western Painting (Forni, Darmon, Benzaquen) | Évolution de la couleur dans la peinture occidentale sur un grand corpus : chaque tableau = distribution sur une palette fixe dans un espace perceptuellement uniforme |
| 2611.02649 | 02/11/2026 | Computer Vision Applications for Art History: Reflections and paradigms for future research (Foka) | Survey : débat entre historiens de l'art sur les méthodes computationnelles et pistes de collaboration |
| 2611.01626 | 01/11/2026 | Special and General Computational Aesthetics (Luo, Li, Zhang, Jin, et al.) | Survey de l'esthétique computationnelle (IA × philosophie de l'art) |
| 2611.30558 | 23/11/2026 | JONES-19: A Cultural Image Dataset Based on The Grammar of Ornament (Pham, Shieber, Alvarez-Melis, Haridis) | 1 901 motifs d'ornement de 19 cultures, d'après l'archive ouverte du *Grammar of Ornament* (Londres, 1856) |
| 2611.06585 | 04/11/2026 | Signed, Sealed, Leaked: Trust Beyond Signature for MCP Toolchains | Sécurité des chaînes d'outils MCP : la signature du serveur ne garantit pas que l'outil exécuté est celui annoncé |
| 2611.00784 | 31/10/2026 | ConstraintMatch: Compositional Image-Text Matching through Constrained Regional Evidence Selection (Zhou, Gao, Shu) | Appariement image-texte compositionnel (attributs + entités) par sélection d'évidences régionales contraintes, **sans entraînement** |
| 2611.05599 | 03/11/2026 | CAPTOR: text-encoder-free grounding by counting caption co-occurrence over the visual words of a frozen encoder (Yoshai, Shaked) | Localise un texte dans une image en comptant les co-occurrences légende/mots visuels d'un encodeur gelé, sans tour texte alignée |
| 2611.08767 | 05/11/2026 | MEDALLION: Manifold Embedding Distillation and Attributions for Low-dimensional Latent Interpretation (Jung, He, Chang, Allen) | Distille une carte de réduction de dimension (UMAP…) dans un modèle interprétable et attribue chaque position 2D aux variables d'origine |

Cherchées et écartées comme hors sujet (vérifiées aussi) : BEN3 `PramaLLC/BEN3` (HF, MIT, 01/12/2026 — débruitage de fond à base de DINOv3, sans invite texte, pas pour l'art) ; 2612.05811 (algèbre visuelle de Pollock) ; 2611.22486 (protection contre le mimétisme de style) ; 2611.38908 (style dans le code) ; 2611.06000, 2611.32074, 2612.05358 (attribution de source d'images générées) ; les bancs de regard médical/égocentrique (2612.00189, 2612.04747, 2611.31836…).

## 2. Ce qui avait été manqué ou mal noté le 24/11/2026

- **fruit-SALAD est synthétique, pas une vérité terrain humaine.** Vérifié le 08/12 : Ohm, Karjus, Tamm et al., *Scientific Data* 12:254 (2025), DOI 10.1038/s41597-025-04529-4, arXiv 2406.01278, dépôt `Style-Aligned-Artwork-Datasets/fruit-SALAD` — ce sont 10 000 **images générées** de fruits (10 catégories × 10 styles), pour tester ce que les embeddings confondent. Ce n'est pas un banc de jugements humains sur des peintures : **ne convient pas** au banc « perception humaine » prévu. (Le 24/11, la référence était notée « non vérifiée » ; elle est maintenant caractérisée et écartée pour cet usage.)
- **APOLO n'est pas en téléchargement libre.** Vérifié : Chen et al., « Emotional Stimuli Retrieval in Artworks », ICMR 2024, DOI 10.1145/3652583.3658102 ; article étendu *J. Imaging* 2024, 10(6):136, DOI 10.3390/jimaging10060136 (article CC BY) ; dépôt `Tianwei3989/apolo` — les données (6 781 stimuli émotionnels dans 4 718 œuvres) se demandent par formulaire avec approbation. Le banc « zones émotionnelles » devra donc demander l'accès, ou utiliser une autre vérité terrain.
- **Papiers pertinents parus avant le 24/11 mais absents du compte rendu précédent** (tous vérifiés le 08/12) :
  - 2601.04720 (08/01/2026) Qwen3-VL-Embedding & Qwen3-VL-Reranker (Li, Zhang, Long, et al. — Alibaba) : encodeurs 2B/8B pour le retrieval multimodal, 77,8 sur MMEB-V2 pour le 8B.
  - 2602.24181 (27/02/2026, v2 05/06) *A Mixed Diet Makes DINO An Omnivorous Vision Encoder* (Kabra, Ovsjanikov, Hudson, et al.) : aligne les features DINO entre modalités (RVB, profondeur…) — pas de modèle art-spécifique.
  - 2603.11024 (11/03/2026, v3 19/05) *Does AI See like Art Historians?* (Limpijankit, Alshomary, Oulad Daoud, et al.) : mécanismes internes des VLM pour reconnaître le style, comparés aux critères d'historiens de l'art.
  - 2608.29644 (30/08/2026) *Conducting Stylistic Analysis of Paintings through an Art-History Agent* (Walton, Harth — Northwestern) : agent « évidence stylistique » qui traduit des features de ViT en termes descriptifs.
  - 2610.37364 (27/10/2026, v2 09/11) *EmbeddingGemma 2* (Vera, Dua, Andonov, et al. — Google DeepMind) : encodeur multimodal **740 M**, espace unifié 768 dimensions (texte, image, audio, vidéo).
  - 2610.30481 (21/10/2026) AVAtt (Kerkouri, Tliba, Chetouani, Bruno) — déjà intégré au projet (§ 50).
  - Révisions récentes de pistes déjà connues : ArtSeek 2507.21917 v3 (22/10/2026) ; Patch-to-region 2512.02660 v3 (01/01/2026, **porté sur les documents**, confirmé) ; SAM 3 2511.16719 v2 (28/03/2026) ; Relational Visual Similarity 2512.07833 v2 (09/04/2026).
- **Étude oculométrique en musée publiée en 2026** : Li, Meng, Chen & Chen, « Pre-viewing context and visual attention in museum scenes », *Front. Psychol.* 17:1783603 (04/05/2026), DOI 10.3389/fpsyg.2026.1783603 (CC BY) — le cartel/contexte de pré-visite modifie le regard dans la salle ; utile pour le protocole d'étude du regard mené par l'utilisateur (HANDOFF, « Bloqué ou plus tard »).

## 3. Licences vérifiées le 08/12/2026 (cartes HF / dépôts)

| Modèle / donnée | Licence | Source vérifiée |
|---|---|---|
| UCSC-VLAA/OpenEmbed (0,8B–9B) | **Apache 2.0** (fichier LICENSE du dépôt GitHub) ; base Qwen3.5 elle-même apache-2.0 (carte HF `Qwen/Qwen3.5-2B`) | raw.githubusercontent.com/UCSC-VLAA/OpenEmbed/main/LICENSE ; HF |
| google/embeddinggemma-2 (740 M) | **Apache 2.0** | API HF `google/embeddinggemma-2` |
| ibm-granite/granite-embedding-748m-vision-r2 | **Apache 2.0** | API HF |
| Qwen/Qwen3-VL-Embedding-2B/8B | **Apache 2.0** (README du dépôt, champ `license: apache-2.0`) | HF `Qwen/Qwen3-VL-Embedding-8B` |
| google/siglip2-so400m-patch16-512 (notre « sujet ») | Apache 2.0 | API HF |
| PramaLLC/BEN3 | MIT | API HF |
| facebook/sam3 et facebook/sam3.1 | **Gated, licence « other » (licence SAM de Meta, usage recherche, non commerciale)** | API HF + LICENSE du dépôt |
| APOLO (données) | sur formulaire avec approbation ; article CC BY | github.com/Tianwei3989/apolo |
| AVAtt, JONES-19, EmoSEM (articles) | papiers ouverts (arXiv) ; données APOLO/EmoSEM : code à vérifier avant usage | arXiv, dépôts |

Rien de payant ni d'API cloud dans toutes les pistes ci-dessous : tout tourne en local.

## 4. Pistes classées

### 4.1 À tester en priorité (3)

**P1 — Un challenger ouvert pour le regard « sujet » : EmbeddingGemma 2 (740 M) d'abord, puis OpenEmbed-2B.**
- Ce que c'est : deux nouveaux encodeurs image+texte ouverts (arXiv 2610.37364 et 2612.02432), plus petits ou plus récents que SigLIP 2 So400m, qui calculent un vecteur par image et un par phrase dans le même espace — comme notre « sujet » actuel.
- Pourquoi pour PixPlot : SigLIP 2 a été retenu contre PE-Core sur la recherche en français (§§ 31–32) ; ces modèles sont publiés *après* cette évaluation et prétendent dépasser les meilleurs modèles ouverts sur MMEB-V2, avec une variante qui localise (grounding 97,6). Un meilleur encodeur de sujet améliore à la fois la carte, la recherche par phrase et l'index de zones.
- Coût estimé : EmbeddingGemma 2 (740 M) ≈ 15–25 min d'encodage des 81k images sur le GPU 16 Go ; OpenEmbed-2B ≈ 30–60 min ; index de zones complet à éviter pour un premier test (échantillon de 10k œuvres, ~30 min).
- Comment mesurer : `pixplot textbench` (descriptions MMArt, FR et EN, rang médian) ; `pixplot bench` et `pixplot pairs bench` (étiquettes style/genre/artiste, paires validées, avec `pairs ci`) ; `zonebench`/`search_zones` sur l'échantillon. Décider avec les IC (§ 38), pas sur un écart ponctuel.
- Risque : performance en français inférieure à SigLIP 2 (MMEB est anglo-centré) ; OpenEmbed hérite de la licence Qwen3.5 (apache-2.0, OK) mais le support ROCm de l'architecture Qwen3.5-VL reste à vérifier ; EmbeddingGemma 2 est généraliste, peu évalué sur l'art.
- Licence : Apache 2.0 pour les deux (vérifié § 3).

**P2 — Zones émotionnelles : où se situe l'émotion dans le tableau (EmoSEM × ArtEmis, vérité terrain APOLO si accordée).**
- Ce que c'est : EmoSEM (arXiv 2504.14658, vérifié) prédit, pour une œuvre, les régions qui provoquent une émotion donnée et les explique en texte ; APOLO (6 781 stimuli dans 4 718 œuvres) est la vérité terrain associée. Nous avons déjà l'émotion dominante par œuvre (ArtEmis, 55 120 œuvres) et 1,6 M de zones indexées.
- Pourquoi pour PixPlot : la fiche d'œuvre dit aujourd'hui *quelle* émotion ; on ne sait pas *où* elle se situe. Croiser « zone prédite émotionnelle » et émotion ArtEmis ouvrirait un panneau « Pourquoi cette émotion ? » dans l'esprit du « Pourquoi ? » existant.
- Coût estimé : inférence EmoSEM sur 81k ≈ 1–2 h GPU (petit VLM) ; vérité terrain APOLO limitée à 4 718 œuvres (demande d'accès à faire par l'utilisateur).
- Comment mesurer : nouveau banc « emotion zones » — NSS/AUC des zones prédites contre les masques APOLO (comme § 50 contre AVAtt) ; corrélation rang entre émotion prédite par zone et émotion dominante ArtEmis sur les 55 120 œuvres étiquetées ; `zonebench` pour la recherche de zones émotionnelles.
- Risque : APOLO n'est pas en libre téléchargement (formulaire) ; EmoSEM est entraîné sur des jeux généralistes, la qualité sur la peinture est inconnue ; le code ouvert d'EmoSEM reste à vérifier.
- Licence : articles ouverts ; données APOLO sur approbation.

**P3 — Notions multi-échelles : SAE local-global (arXiv 2611.36612) sur nos encodeurs.**
- Ce que c'est : une variante d'auto-encodeur parcimonieux qui décompose les features d'un modèle de vision à plusieurs échelles spatiales en même temps, au lieu d'une seule échelle globale comme notre SAE actuel (§ 37).
- Pourquoi pour PixPlot : nos notions apprises (1 792 vivantes en « sujet », 2 048 en « forme ») sont globales ; 16–18 % sont « floues » (§ 49). Un SAE local-global produirait des notions *spatiales* (un motif, une zone) reliables aux zones du « Pourquoi ? » et de la recherche par zone.
- Coût estimé : réentraînement comparable au run existant (3 h 28 pour le sujet) sur le même GPU ; pas de nouveau modèle de vision à télécharger.
- Comment mesurer : `pixplot notions --coherence` (§ 49) sur le nouveau run, comparé aux runs `notions_sujet_20261121-213443` et `notions_forme_20261123-132834` ; relecture des 489 notions nommées (§ 42) ; test croisé notion ↔ zone (les œuvres top d'une notion ont-elles la zone correspondante ?).
- Risque : reproductibilité inter-seeds (cf. 2611.34637, non retenu ici) ; le gain peut rester marginal si les notions floues viennent du corpus, pas de l'échelle.
- Licence : papier ouvert ; code à vérifier au dépôt des auteurs.

### 4.2 À suivre

| Piste | Réf. vérifiée | Pourquoi / mesure | Licence |
|---|---|---|---|
| Re-classement interactif Rocchio (feedback pertinent/non pertinent) dans l'Atlas | 2612.03723 (WikiArt 81 444, 3 critères dont iconographie) | Testable **sans GPU** sur nos vecteurs existants ; mesurer sur `pairs bench` + relecture utilisateur | papier ouvert |
| Expliquer la carte 2D : attribuer chaque région de l'UMAP aux variables d'origine (style, date, couleur…) | 2611.08767 (MEDALLION) | Complète les noms de groupes Leiden ; banc : corrélation attribution ↔ étiquettes WikiArt | papier ouvert |
| Requêtes composées multi-zones sans entraînement (« main bénissant en haut à droite + crâne en bas ») | 2611.00784 (ConstraintMatch, training-free) | Se teste sur `zonebench` avec 50 requêtes composées ; alternative document à Patch-to-region 2512.02660 | papier ouvert |
| Grounding texte→patches sans tour texte (zones DINOv3 interrogeables directement) | 2611.05599 (CAPTOR) | Évite SigLIP pour certaines recherches de zones ; banc `search_zones` | papier ouvert |
| Interprétabilité des couches de VLM (image par couche) | 2612.01558 (Paintscope) | Alternative au « Pourquoi ? » par zones ; nécessite un générateur à poids partagés | papier ouvert |
| Tokens visuels dans les LVLM | 2611.36461 | Cadre pour nommer les notions SAE | papier ouvert |
| Les VLM voient-ils comme les historiens ? (style) | 2603.11024 | Grille de lecture pour critiquer nos notions et noms de groupes | papier ouvert |
| Agent d'analyse stylistique (features ViT → termes descriptifs) | 2608.29644 (Walton & Harth) | Nommer groupes/notions autrement qu'avec Iconclass (§ 23) ; comparer aux 489 noms de § 42 | papier ouvert |
| Couleur : palettes fixes en espace perceptuel sur grand corpus | 2611.23139 | Extension du regard « couleur » (CIELAB) : distribution sur palette fixe ; banc : P@1 couleur sur `bench` | papier ouvert |
| Encodeurs concurrents restants : Qwen3-VL-Embedding-2B/8B, Granite Embedding Vision R2 | 2601.04720 ; 2611.35217 | Même protocole que P1 (textbench FR/EN) ; Granite est orienté pages de documents, à tester sur œuvres entières | Apache 2.0 (vérifié) |
| Alignement cross-modal des features DINO | 2602.24181 | Si un jour un regard « profondeur » revient (écarté § 28), cette piste devient pertinente | papier ouvert |
| Corpus d'ornements JONES-19 (1 901 motifs, 19 cultures) | 2611.30558 | Petit corpus ouvert pour tester la recherche de motif par zone (ornement vs figure) | archive ouverte (Grammar of Ornament) |
| Datation VLM avec incertitude (à comparer à `pixplot dater`, § 45) | 2608.18984 (Schneider & Bell) | Banc : erreur médiane + calibration IC sur les 23 922 œuvres sans date | papier ouvert |
| Analogies visuelles A:B::C:? | 2512.07833 v2 | Paires « même composition » / « filiation » du banc | papier ouvert |
| Détection de plagiat/retrieval de source | 2506.23132 | Complète `pixplot doublons` (SSCD, § 29) | papier ouvert |
| Segmentation par phrase (SAM 3 / sam3.1) | 2511.16719 v2 | Motif découpé par une phrase, recherché cross-corpus ; **licence SAM Meta : gated, recherche, non commerciale** — même statut que DINOv3 (poids jamais dans git), à confirmer avec l'utilisateur | gated, « other » (HF) |
| VQA art pour évaluer le serveur MCP | 2510.12750 (VQArt-Bench) | Score des 20 outils MCP sur questions d'art | papier ouvert |
| Géolocalisation de paysages peints | 2511.01082 (GeoToken) | Complète `places` (§ 21) ; banc : lieux estimés vs métadonnées | papier ouvert |
| LLM + RAG pour Iconclass | 2510.19986 | Nommer notions/groupes sans SigLIP (complète § 23) | papier ouvert |
| Représentations multi-relationnelles (sheaf) | 2607.16321 | Option lourde pour la carte « sujet » ; à suivre seulement | papier ouvert |
| Oculométrie en musée : effet du contexte de pré-visite | DOI 10.3389/fpsyg.2026.1783603 (CC BY) | Protocole de l'étude du regard utilisateur (HANDOFF) : le cartel change le regard | CC BY |
| Détection d'œuvres générées par IA dans « À vérifier » | 2612.07254 | Caractérise le « look » par modèle de génération ; banc : corpus IA/humain à construire | papier ouvert |
| Veille outillée : serveurs MCP de littérature (arxiv-mcp-server, PyPI) | pypi.org/project/arxiv-mcp-server | MCP local pour interroger arXiv depuis un agent ; **avant tout ajout d'un serveur MCP tiers, lire 2611.06585** (la signature ne prouve pas l'exécution) | outil public |

### 4.3 Écarté (avec la raison)

- **fruit-SALAD comme banc de perception humaine** — c'est un jeu synthétique de 10 000 images de fruits générées (DOI 10.1038/s41597-025-04529-4, vérifié), pas des jugements humains sur des peintures. Inutile pour classer nos regards sur des jugements humains.
- **Patch-to-region (2512.02660) pour les requêtes multi-zones sur peintures** — confirmé à la relecture : porte sur les pages de documents scannées. Remplacé par ConstraintMatch (2611.00784) pour notre cas.
- **BEN3 (PramaLLC/BEN3, MIT, 01/12/2026)** — segmentation de premier plan sans invite texte, à base de DINOv3 ; ne répond pas à « chercher un motif par une phrase » (SAM 3 reste le candidat, avec sa licence à confirmer).
- **Attribution de source d'images générées (2611.06000, 2611.32074, 2612.05358)** — cible les images produites par des modèles génératifs, pas les peintures ; sans objet tant que la détection d'œuvres IA n'est pas prioritaire.
- **Bancs de regard médical / égocentrique (2612.00189, 2612.04747, 2611.31836, 2611.36731…)** — hors corpus peinture.
- **Pollock, code comme style, protection anti-mimétisme (2612.05811, 2611.38908, 2611.22486)** — hors périmètre PixPlot.
- **Rappel des exclusions d'ARCHITECTURE non rouvertes ici** : TIPSv2 (§ 19), PE-Core et CSD (§§ 31–32), SSCD comme regard par défaut (§ 27), Depth Anything V2 (§ 28), LocalMAP comme carte principale (§ 29), posture comme regard par défaut (§ 35), Depth Pro 2 et OpenVisionBanana (§ 46), motifs ordinaux 2×2 (§ 47). Aucune raison nouvelle ne justifie de les rouvrir ; les challengers de P1 sont des poids publiés après ces évaluations.

## 5. Non vérifié (à ne pas citer comme sûr)

- EmoSEM : code et poids publiés ou non — non confirmé le 08/12 (page arXiv lue, dépôt non ouvert).
- SAE « Carrying Feature Ablations Across Seeds » (2611.34637) et « Separating Interpretability and Reconstruction in SAEs » (2611.25165) : titres vus, pages non rouvertes en entier — non cités comme références sûres.
- MCP-Eco (2611.06897) : page non relue correctement — non cité.
- Licences des jeux AVAtt (déjà en cache local, § 50) et JONES-19 : à confirmer sur les dépôts avant tout téléchargement nouveau.
