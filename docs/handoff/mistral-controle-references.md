# Contrôle des références d'articles (Mistral) — 08/12/2026

Tâche de contrôle en lecture seule, demandée dans le fil T3 « 64a275bd-0179-4d69-b4a5-1a6f82d9db23 » :
vérifier toutes les références avec identifiant (`arXiv`, `doi.org`) citées dans `ARCHITECTURE.fr.md`,
`README.fr.md`, `ROADMAP.fr.md` et `pixplot/**/*.py` (`grep -rn -i "arxiv\|doi"`).
`ROADMAP.fr.md` ne contient aucun identifiant arXiv/DOI (seulement des citations par nom + conférence, voir annexe).

Méthode : chaque identifiant arXiv ouvert avec le serveur MCP `arxiv` (`get_abstract`, puis
`download_paper` + `search_paper_text` pour les détails chiffrés) ; le DOI ouvert via `open_url` sur
`https://doi.org/...` ; complément par recherche web pour la version publiée de CSD. Rien n'est cité de mémoire.

## Tableau de contrôle

| fichier:ligne | référence citée dans le dépôt | ce que dit la source ouverte | verdict |
|---|---|---|---|
| ARCHITECTURE.fr.md:1194 | PE-Core, « Perception Encoder », Bolya et al., Meta, 2025, `arXiv:2504.13181` | arXiv:2504.13181 = « Perception Encoder: The best visual embeddings are not at the output of the network », Daniel Bolya et al., publié 2025-04-17 (cs.CV) ; les poids « PE-Core » sont ceux publiés avec cet article (facebookresearch/perception_models) | juste |
| ARCHITECTURE.fr.md:1293 | CSD, « Contrastive Style Descriptors », Somepalli et al., ECCV 2024, `arXiv:2404.01292` | arXiv:2404.01292 = « Measuring Style Similarity in Diffusion Models », Gowthami Somepalli et al., 2024-04-01 ; la méthode s'appelle bien « Contrastive Style Descriptors (CSD) » dans l'article (section 5 ; LAION-Styles, 511 921 images) ; version publiée : « Investigating Style Similarity in Diffusion Models », ECCV 2024, LNCS 15124, doi:10.1007/978-3-031-72848-8_9 (vérifié via Springer / ML Anthology / ECVA) | juste (le titre de l'article est « Measuring Style Similarity in Diffusion Models » ; « Contrastive Style Descriptors » est le nom de la méthode — `csd.py` a le titre exact) |
| ARCHITECTURE.fr.md:2144 | Schneider et al., « Uncertainty-Aware Art-Historical Dating with Vision-Language Models », arXiv 2608.18984, 2026, « régressent la date depuis des vecteurs figés » | arXiv:2608.18984 = titre exact, Stefanie Schneider, Peter Bell, publié 2026-08-19 ; résumé : « uncertainty-aware regression task over frozen image embeddings » | juste |
| ARCHITECTURE.fr.md:2191 | Depth Pro 2 (Apple, novembre 2026, arXiv 2611.26603) | arXiv:2611.26603 = « Depth Pro 2: Sharp and Temporally Consistent Metric Monocular Depth », Peiyun Hu et al., publié 2026-11-19 ; code et poids sur apple-aiml-research.github.io/ml-depth-pro-2 (Apple) | juste |
| ARCHITECTURE.fr.md:2236 | Tarozo et al., « Two-by-two ordinal patterns in art paintings », *PNAS Nexus* 4, pgaf092, 2025, arXiv 2503.09844 | arXiv:2503.09844 = titre exact, Mateus M. Tarozo et al., publié 2025-03-12 ; la page arXiv indique « Journal reference: PNAS Nexus 4, pgaf092 (2025) » et DOI 10.1093/pnasnexus/pgaf092 (la page doi.org elle-même bloque la lecture automatisée ; la référence est confirmée par la page arXiv) | juste |
| ARCHITECTURE.fr.md:2274 | WIB-100 (M-ArtAgent, Liu et al., arXiv 2604.07468, 2026), 2 000 paires, « n'est pas publié » | arXiv:2604.07468 = « M-ArtAgent: Evidence-Based Multimodal Agent for Implicit Art Influence Discovery », Hanyi Liu et al., publié 2026-04-08 ; WIB-100 = 100 artistes, 2 000 paires dirigées équilibrées ; l'article ne publie ni code ni données (aucun lien github/release dans le texte) ; témoins « hard, medium, easy, temporal-impossible » conformes au protocole repris | juste |
| ARCHITECTURE.fr.md:2326 | Pach et al., « Sparse Autoencoders Learn Monosemantic Features in Vision-Language Models », arXiv 2504.02821, 2025 ; « ressemblance moyenne entre les images qui l'activent le plus, pondérée par leurs activations » | arXiv:2504.02821 = titre exact, Mateusz Pach et al., publié 2025-04-03 ; l'article définit la monosémantie comme « the similarity between inputs that strongly activate a neuron », pondérée par l'activation (MonoSemanticity score) | juste |
| ARCHITECTURE.fr.md:2367 | AVAtt (Kerkouri et al., arXiv 2610.30481, 2026) : « 282 peintures regardées librement (5,5 ou 15 s) par 152 volontaires, oculomètre Tobii, 121 002 fixations », données CC0, code MIT | arXiv:2610.30481 = « AVAtt: A Free-Viewing Eye-Tracking Dataset and Benchmark for Visual Attention on Paintings », Mohamed Amine Kerkouri et al., publié 2026-10-21 ; l'article donne **283 peintures, 4 505 scanpaths, 121 426 fixations, 152 participants**, oculomètre Tobii X2-30, affichage 5,5 s ou 15 s, « gaze data and annotations released under CC0, code under MIT ». 152 volontaires, Tobii, 5,5/15 s, CC0/MIT sont conformes ; **« 282 peintures » et « 121 002 fixations » n'apparaissent nulle part dans l'article** | **erreur** (mauvais chiffres : 282 → 283 peintures ; 121 002 → 121 426 fixations) |
| README.fr.md:12 | badge DOI `https://doi.org/10.5281/zenodo.24363789` | la page doi.org (Zenodo) s'ouvre : DOI concept 10.5281/zenodo.24363789, « PixPlot v2 : un laboratoire d'exploration visuelle pour l'histoire de l'art », type Software | juste |
| README.fr.md:189 | « Riyadh HADJBA, *PixPlot v2 : un laboratoire d'exploration visuelle pour l'histoire de l'art*, logiciel, Université de Strasbourg, 2026. DOI : 10.5281/zenodo.24363789 » | page Zenodo : titre exact, auteur HADJBA, Riyadh (affiliation Université de Strasbourg), publié 25/11/2026 | juste |
| README.fr.md:191-192 | « Ce DOI couvre toutes les versions ; chaque release a aussi le sien sur Zenodo » | confirmé sur la page du concept DOI (ex. version v0.24.0 = 10.5281/zenodo.24532494) | juste |
| pixplot/analysis/dating.py:4 | Schneider et al., « Uncertainty-Aware Art-Historical Dating with Vision-Language Models », arXiv 2608.18984, 2026 | idem ARCHITECTURE.fr.md:2144 | juste |
| pixplot/analysis/gaze.py:9 | AVAtt, Kerkouri et al., arXiv:2610.30481, 2026 — « 283 lignes (282 peintures uniques, 1 doublon avatt_0219 → avatt_0218), 152 volontaires, 121 426 fixations », CC0 1.0 | 283 peintures / 121 426 fixations / 152 volontaires conformes à l'article ; le doublon avatt_0219 → avatt_0218 est une observation locale sur les fichiers publiés (cohérent avec « 283 lignes ») | juste |
| pixplot/analysis/influence.py:3 | WIB-100, Liu et al., arXiv:2604.07468, non publié | idem ARCHITECTURE.fr.md:2274 | juste |
| pixplot/analysis/sae.py:273 | Pach et al., arXiv 2504.02821, score de monosémantie | idem ARCHITECTURE.fr.md:2326 | juste |
| pixplot/encoders/csd.py:3 | CSD, « Measuring Style Similarity in Diffusion Models », arXiv:2404.01292 | titre exact de arXiv:2404.01292 ; LAION-Styles (511 921 images tirées de LAION-Aesthetics 6+) et initialisation sur CLIP ViT-L/14 conformes au texte de l'article | juste |
| pixplot/encoders/pe_core.py:4 | Bolya et al., Meta, 2025, arXiv:2504.13181 | idem ARCHITECTURE.fr.md:1194 | juste |

## Erreurs trouvées (1 seule) et correction proposée

- **ARCHITECTURE.fr.md:2367** — mauvais chiffres attribués à AVAtt : l'article arXiv:2610.30481 donne
  **283 peintures et 121 426 fixations** (4 505 scanpaths, 152 participants), pas « 282 peintures » ni
  « 121 002 fixations ». Correction proposée : « AVAtt (Kerkouri et al., arXiv 2610.30481, 2026) :
  283 peintures regardées librement (5,5 ou 15 s) par 152 volontaires, oculomètre Tobii X2-30,
  121 426 fixations » — et si l'on veut conserver 282, écrire « 282 peintures uniques après retrait d'un
  doublon (avatt_0219 = avatt_0218) », comme le fait déjà `pixplot/analysis/gaze.py:9` (qui a les bons
  chiffres). Par ailleurs, « 25 images sous droits » n'est pas vérifiable depuis l'article (qui ne
  fournit qu'un champ « copyright status » par peinture) : à sourcer depuis les métadonnées du jeu si l'on
  conserve ce chiffre.

Aucune correction n'a été apportée dans les autres fichiers (contrôle en lecture seule).

## Annexe — citations sans identifiant (hors procédure demandée)

Le dépôt cite aussi des articles par nom + conférence, sans arXiv/DOI : Sigaki, Perc et Ribeiro, *PNAS* 2018
(vérifié par recherche arXiv : arXiv:1809.05760 « History of art paintings through the lens of entropy and
complexity », 2018 — conforme) ; Bandt et Pompe ; Lee et al., *PNAS* 2020 ; He et al., 2025 (AutoMalTool) ;
Pizzi et al., CVPR 2022 (SSCD) ; Yang et al., NeurIPS 2024 (Depth Anything V2) ; Wang et al., AAAI 2025 (PaCMAP) ;
Achlioptas et al., CVPR 2021 (ArtEmis) ; Wang et al., 2026 (MMArt) ; Bricken et al., 2023 ; Gao et al., 2024 ;
Bussmann et al., ICML 2025 (Matryoshka SAE) ; *Human-Art*, CVPR 2023 ; Madhu et al. ; Ohm et al., 2023
(Collection Space Navigator) ; TIPSv2, CVPR 2026. La procédure demandée ne s'applique qu'aux identifiants
arXiv/DOI ; ces citations par nom n'ont pas été vérifiées une à une (sauf Sigaki et al. ci-dessus).
