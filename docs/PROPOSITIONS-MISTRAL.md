# Mistral Proposals — recent papers, ideas, skills / MCP / API

**English** · [Français](PROPOSITIONS-MISTRAL.fr.md)

*Last updated: 2026-12-08 (corrections: fruit-SALAD, APOLO, SAM 3; next review in [handoff/mistral-veille-2026-12.md](handoff/mistral-veille-2026-12.md)).*

This file collects the **proposals** discussed with Mistral Vibe: recent scientific papers, new
features, skills, MCP tools, API routes. It is not the roadmap — the [ROADMAP](../ROADMAP.md)
decides. This file keeps the memory of leads: a proposal that gets implemented leaves here
(CHANGELOG + ARCHITECTURE) and becomes "done"; a rejected proposal keeps its reasons and numbers.

## How to update this file

- Each entry has a **date**, a **source** (paper with arXiv/DOI, or discussion) and a
  **status**: `to test`, `in progress`, `done`, `rejected` (with the reason).
- Papers are grouped by theme, most recent first; those marked "read first" go on top.
- **Both languages are updated together** (`PROPOSITIONS-MISTRAL.fr.md` and
  `PROPOSITIONS-MISTRAL.md`), with the same section structure.
- New entries go on top of the tables; history is never rewritten.

Update format:

```text
- 2026-11-24 | emotion zones (APOLO masks × SigLIP 2 zones) | EmoSEM, arXiv 2504.14658 | to test (APOLO by access request, corrected 2026-12-08)
```

## Papers spotted (2025–2026)

| Paper (date) | Ref. | Why it matters for PixPlot | Status |
|---|---|---|---|
| Characterizing the Aesthetic Defaults of Generative Image Models (Dec. 2026) | arXiv 2612.07254 | Each text→image model's default "look"; benchmark for detecting AI-generated artworks | spotted (verified 2026-12-08) |
| Human-centric CBIR for the visual arts, interactive Rocchio re-ranking (Dec. 2026) | arXiv 2612.03723 | Relevance feedback re-ranking, testable **without GPU** on our vectors (WikiArt 81,444, 3 criteria) | read first |
| OpenEmbed: open multimodal embedders 0.8B–9B, open data + code + weights (Dec. 2026) | arXiv 2612.02432 | Open challenger for the "subject" gaze (MMEB-V2, grounding 97.6 at 9B); Apache 2.0 verified | read first |
| Paintscope: a readable picture per VLM layer (Dec. 2026) | arXiv 2612.01558 | Alternative to the "Why?" by model layers | spotted |
| Local-global SAEs: features decomposed at several spatial scales (Nov. 2026) | arXiv 2611.36612 | *Spatial* SAE notions (pattern, zone) linked to the "Why?" zones and zone search | read first |
| Beyond the Vocabulary: interpreting visual tokens in LVLMs (Nov. 2026) | arXiv 2611.36461 | Framework to name SAE notions | spotted |
| Granite Embedding Vision R2: global vector + region vectors, 748 M (Nov. 2026) | arXiv 2611.35217 | Competing embedder (document pages); Apache 2.0 verified | spotted |
| JONES-19: 1,901 ornaments from 19 cultures (Nov. 2026) | arXiv 2611.30558 | Small open corpus to test motif-by-zone search | spotted |
| Color Through Time: colour distributions over Western painting (Nov. 2026) | arXiv 2611.23139 | Extension of the "colour" gaze (fixed palette in a perceptual space) | spotted |
| MEDALLION: distill and attribute a UMAP map to its source variables (Nov. 2026) | arXiv 2611.08767 | Explain the 2D map (complements Leiden group names) | read first |
| Signed, Sealed, Leaked: trust in MCP toolchains (Nov. 2026) | arXiv 2611.06585 | Read before adding any third-party MCP server (a signature does not prove execution) | spotted |
| CAPTOR: text→patch grounding without a text tower, via co-occurrence (Nov. 2026) | arXiv 2611.05599 | DINOv3 zones directly queryable (bypasses SigLIP for some zone searches) | spotted |
| Computer Vision Applications for Art History: survey (Nov. 2026) | arXiv 2611.02649 | Art historians' debates and collaboration paths | spotted |
| Special and General Computational Aesthetics: survey (Nov. 2026) | arXiv 2611.01626 | Computational aesthetics (AI × philosophy of art) | spotted |
| ConstraintMatch: compositional image-text matching, **training-free** (Nov. 2026) | arXiv 2611.00784 | Multi-zone queries ("a blessing hand top right + a skull at the bottom") | read first |
| EmbeddingGemma 2: 740 M multimodal embedder, unified 768-dim space (Oct. 2026) | arXiv 2610.37364 | Top "subject" challenger (P1); Apache 2.0 verified | read first |
| Conducting Stylistic Analysis of Paintings through an Art-History Agent (Aug. 2026) | arXiv 2608.29644 | Name groups/notions other than with Iconclass (ViT features → descriptive terms) | spotted |
| Pre-viewing context and visual attention in museum scenes (May 2026) | DOI 10.3389/fpsyg.2026.1783603 | The pre-visit label/context changes the gaze in the room; protocol for the gaze study (HANDOFF) | spotted (CC BY, verified 2026-12-08) |
| Does AI See like Art Historians? (Mar. 2026) | arXiv 2603.11024 | Reading grid to critique our notions and group names | spotted |
| A Mixed Diet Makes DINO An Omnivorous Vision Encoder (Feb. 2026) | arXiv 2602.24181 | Cross-modal alignment of DINO features (if a "depth" gaze returns, § 28) | spotted |
| Qwen3-VL-Embedding & Qwen3-VL-Reranker 2B/8B (Jan. 2026) | arXiv 2601.04720 | Competing embedder for the P1 lead; Apache 2.0 verified | spotted |
| M-ArtAgent + WikiArt Influence Benchmark WIB-100 (2026) | arXiv 2604.07468 | Ready-made "filiation" benchmark on WikiArt | **WIB-100 not published**; protocol reused with Wikidata (`pixplot influence`, ARCHITECTURE § 48) |
| Sparse Autoencoders Learn Monosemantic Features in VLMs (Apr. 2025) | arXiv 2504.02821 | Tested on SigLIP SoViT-400m (our model); framework to score our SAE notions | **done**: blurry notions (`pixplot notions --coherence`, ARCHITECTURE § 49) |
| EmoSEM: segmenting the regions that trigger emotion (Apr. 2025); link with APOLO / ArtEmis unverified | arXiv 2504.14658 | Locate emotion inside the painting, crossed with our 1.6 M zones | read first |
| fruit-SALAD, Scientific Data 12:254 (2025) | DOI 10.1038/s41597-025-04529-4, arXiv 2406.01278 | **Corrected 2026-12-08**: 10,000 *generated* fruit images (10 categories × 10 styles), not human ratings of paintings | **dropped** for a "human perception" benchmark |
| Dare to Plagiarize? (June 2025) | arXiv 2506.23132 | Detection + retrieval of the authentic source (duplicates, filiation) | read first |
| SAM 3: Segment Anything with Concepts (Nov. 2025) | arXiv 2511.16719 | Segment a motif from a phrase ("halo"), already in the ROADMAP | **corrected 2026-12-08**: gated weights, non-commercial SAM licence (not Apache); read, local use only |
| ArtSeek: late-interaction retrieval for art (July 2025) | arXiv 2507.21917 | Fine-grained text search (zones), PaintingForm benchmark | read first |
| Patch-to-region, ColPali family (Dec. 2025); about documents, not art | arXiv 2512.02660 | Multi-zone text + spatial queries on our zone grid | read first |
| AVAtt: eye-tracking on paintings (Oct. 2026) | arXiv 2610.30481 | Painting-specific saliency (16 movements, 5 centuries) | read first |
| Uncertainty-Aware Art-Historical Dating with VLMs (2026) | arXiv 2608.18984 | Visual dating with confidence intervals | read first |
| Relational Visual Similarity (Dec. 2025) | arXiv 2512.07833 | Analogies A:B::C:? between artworks (disagreements, paragone) | spotted |
| jina-clip-v2, multilingual CLIP (Dec. 2024) | arXiv 2412.08802 | Challenger SigLIP 2 for French text search (textbench) | spotted; weights under CC BY-NC 4.0 (non-commercial) |
| Art Beyond Semantics: sheaf + WikiArt+, HertzianaDP benchmarks (2026) | arXiv 2607.16321 | Multi-relational representations artwork/artist/school | spotted |
| Automating Iconclass: LLM + RAG (Oct. 2025) | arXiv 2510.19986 | Name groups and notions without SigLIP, 92 % without fine-tuning | spotted |
| VQArt-Bench: art and heritage VQA (Oct. 2025) | arXiv 2510.12750 | Quantitatively evaluate the MCP server's answers | spotted |
| GeoToken: image geolocalization, local-first (Nov. 2025) | arXiv 2511.01082 | Estimate the depicted place of a landscape (complements the places view) | spotted |
| Revisiting Wölfflin in the Age of AI, J. Imaging (2025) | doi 10.3390/jimaging11050128 | Compare with our linear/painterly axis (§ 43) | **reference not verified** (page unreachable on 2026-11-24) |
| Two-by-two ordinal patterns in art paintings (Mar. 2025) | arXiv 2503.09844 | Extension of permutation entropy (`pixplot ordre`) | **measured, not kept** (ARCHITECTURE § 47) |
| Forensic Study of Paintings: canvas comparison (June 2025) | arXiv 2506.20272 | Material/workshop filiation (museum corpus, HD scans) | spotted |
| Curating art exhibitions using machine learning (2025) | arXiv 2506.19813 | Suggest a hang from the map (Research Pack) | spotted |
| DINOv3 (Meta, Aug. 2025) | arXiv 2508.10104 | Our "form" gaze; § 6.1.3 = part correspondences ("Why?") | spotted |
| SigLIP 2 (Feb. 2025) | arXiv 2502.14786 | Our "subject" gaze; NaFlex variant (native resolution, no letterbox) | spotted |

## Feature proposals

| Priority | Proposal | Based on | Acceptance benchmark | Effort | Status |
|---|---|---|---|---|---|
| P1 | Open challenger for the "subject" gaze: EmbeddingGemma 2 (740 M) first, then OpenEmbed-2B | arXiv 2610.37364 ; 2612.02432 | `textbench` FR/EN (median rank), `bench` + `pairs bench` with CIs, `zonebench` on a 10k sample | 15–60 min encoding + benches | to test (Apache 2.0 verified 2026-12-08) |
| P1 | Local-global SAEs (multiscale spatial notions) on our encoders | arXiv 2611.36612 | `notions --coherence` (§ 49) vs runs `notions_sujet_20261121-213443` / `notions_forme_20261123-132834`; cross test notion ↔ zone | ~3 h GPU (comparable run) | to test |
| P2 | Interactive search re-ranking (relevant/irrelevant feedback, Rocchio) | arXiv 2612.03723 | `pairs bench` + user review; testable **without GPU** on our existing vectors | 2–3 d | **done** (08/12/2026, ARCHITECTURE § 51: modest gain, clear only for "subject" on reviewed pairs) |
| P2 | Explain the 2D map: attribute each UMAP region to its source variables | MEDALLION, arXiv 2611.08767 | correlation attribution ↔ WikiArt labels; complements Leiden group names | ? | to test |
| P1 | Emotion zones: where in the painting the emotion sits | EmoSEM (arXiv 2504.14658) × APOLO × zone index (1.6 M) × ArtEmis (55,120 works) | predicted zone inside the annotated mask (vs chance); rank correlation zone ↔ dominant ArtEmis emotion; `zonebench` | ~1 d (+ 1–2 h GPU for EmoSEM) | to test (APOLO: access form — 6,781 stimuli in 4,718 works, Chen et al., ICMR 2024, corrected 2026-12-08; EmoSEM code/weights unconfirmed as of 2026-12-08) |
| P1 | "Human perception" benchmark: ~200 pairs rated by humans | ~~fruit-SALAD~~ (synthetic): a source of human ratings is still needed | gaze ranking on human ratings, with CIs (`pairs ci`) | 2–3 d | waiting for a real source |
| P1 | Predictive dating + CI for undated works | arXiv 2608.18984 | median error in years + calibrated CIs on the 56,794 dated works | 1–2 d | **done**: `pixplot dater`, ARCHITECTURE § 45 |
| P1 | French text search challenged (jina-clip-v2, SigLIP 2 NaFlex) | arXiv 2412.08802 | `textbench` FR/EN, CIs included | 1 d | to test |
| — | The 4 other Wölfflin pairs as concept axes | J. Imaging 2025 | same bench as § 43 (AUC + Spearman with dates) | — | **rejected**: already measured (§ 43, DeepSeek's benchmark); these four pairs do not hold, the result flips with the wording or the genre |
| P2 | Influence graph "who copies whom" as a node-link view | WIB-100, arXiv 2604.07468 | R@10 on WIB-100 + 9 filiation pairs | 1–2 wk | to test |
| P2 | Predicted saliency: "where do we look" (sheet + map layer) | AVAtt, SPGen | NSS/AUC vs human fixations | 3–5 d | to test |
| P2 | Visual analogies A is to B as C is to ? | arXiv 2512.07833 | "same composition" / "filiation" pairs | 3–5 d | to test |
| P2 | Motifs segmented by phrase (SAM 3), searched corpus-wide | arXiv 2511.16719 | RichArt + cross-corpus | 1–2 wk | to test (non-commercial SAM licence, gated) |
| P2 | Multi-zone query: "a blessing hand top right + a skull at the bottom" | ConstraintMatch (arXiv 2611.00784, training-free) + CAPTOR (arXiv 2611.05599); Patch-to-region 2512.02660 confirmed off-topic (scanned documents), ArtSeek | 50 composed queries, rank of target work | 1–2 wk | to test |
| P2 | Name SAE notions with LLM + Iconclass RAG | arXiv 2510.19986 | review of the 489 named notions (cf. § 23) | 2–3 d | to test |
| P3 | Wikidata knowledge graph (artists, movements, places) | source to find (arXiv 2602.19133 is a named-entity dataset, FRAME, not "ArtContext") | queries checkable on Wikidata | 1–2 wk | to test |
| P3 | VQA benchmark to evaluate the MCP server | VQArt-Bench | MCP score on art questions | 3–5 d | to test |
| P3 | Geolocalization of painted landscapes | GeoToken | estimated places vs `places` metadata | 3–5 d | to test |
| P3 | Exhibition hang proposal from the map | arXiv 2506.19813 | hang judged by the user | 1 wk | to test |
| P3 | AI-generated artwork detection in "To check" | source to find (arXiv 2511.22471 is about forgery detection with DINOv3, not art; "ArtUnmasked" not found) | labelled AI/human corpus | 3–5 d | to test |
| P3 | Canvas / workshop (material filiation) | arXiv 2506.20272 | museum corpus with HD scans (Paris Musées) | ? | rejected for WikiArt (no HD scans) |

## Skills, MCP and API

| Surface | Proposal | Acceptance criterion | Status |
|---|---|---|---|
| skill | `pixplot-bench`: create/extend a benchmark, 95 % CI, dated ARCHITECTURE § | an assistant runs a benchmark end to end | to test |
| skill | `pixplot-encoder`: evaluate a new encoder (licence, registry, NOT_KEPT, benches) | procedure followed for one encoder | to test |
| skill | `pixplot-release`: semver + 7 files + tag + bilingual release | `pytest` passes after bump | to test |
| skill | `pixplot-doc`: FR/EN parity, COMMANDS/FORMATS, HANDOFF at session end | parity tests pass | to test |
| skill | `pixplot-audit`: Argon-style review (verify before fixing) | numbered actionable report | to test |
| skill | `pixplot-papers`: literature watch (arXiv/HAL), reading note, ROADMAP proposal | one note per paper, link to a workstream | to test |
| skill | `pixplot-licences`: licence checklist before any download, data/ out of git | no download without a ticked box | to test |
| skill | `pixplot-mcp`: add an MCP tool in 6 steps (code → FR/EN doc → README → site → test) | one tool added end to end | to test |
| MCP | `estimate_date(id)`: visual dating + CI | calibrated CIs on dated works | to test |
| MCP | `emotion_zones(id)` / `saliency(id)` | APOLO masks / AVAtt fixations | to test |
| MCP | `find_influence(id, k)`: sources and derivatives | WIB-100 + filiation pairs | to test |
| MCP | `segment_motif(id, phrase)`: SAM 3 + cross-corpus search | RichArt | to test (licence) |
| MCP | `search_composed([{text, region}…])`: multi-zone query | 50 composed queries | to test |
| MCP | `analogy(a, b, c)`: A:B::C:? | composition/filiation pairs | to test |
| MCP | `bench_results()` / `run_bench(name)`: benchmarks from the LLM | VQArt-Bench for self-evaluation | to test |
| MCP | `list_runs()` / `run_status(name)`: drive long computations | run tracked without a terminal | to test |
| MCP | `save_pairs()` / `export_bench()`: copy pairs.csv, notebook, names to `bench/` | "save data/" workstream | **done differently**: `pixplot sauvegarde` command (2026-11-24) |
| API | `GET /api/runs` + `/api/runs/{id}/progress` (SSE) | progress visible in the Atlas | to test |
| API | `/api/artwork/{id}/emotion-zones`, `/saliency`, `/date-estimate` | panels in the artwork sheet | to test |
| API | `GET /api/analogy`, `POST /api/search/regions`, `POST /api/segment` | comparator + advanced search | to test |
| API | `GET /api/influence/graph`: node-link view of the influence graph | graph drawn in the Atlas | to test |
| API | `GET /api/export/iiif`: Research Pack as an IIIF Presentation 3 collection | pack reloadable via `import-iiif` | to test |
| API | `GET /api/bench`: benchmark results (CIs) for a "Metrics" panel | 95 % CIs displayed | to test |
| API | `GET /api/health` + pagination on `/api/map`, `/api/search` | fresh-machine test (1.0 condition) | to test |

## Update history

- 2026-11-24 — File created: read-only codebase analysis, 2025–2026 literature review, feature
  and skills / MCP / API proposals.
- 2026-11-24 — Reviewed by Claude: all 24 references checked at the source (arXiv, publishers). 19 correct;
  3 wrong ones fixed (SigLIP 2 = 2502.14786; 2602.19133 and 2511.22471 do not match "ArtContext" and
  "ArtUnmasked"); 2 unverifiable (fruit-SALAD, J. Imaging); EmoSEM with no established link to APOLO / ArtEmis.
  Wölfflin (4 other pairs) rejected as already measured (§ 43); backup done (`pixplot sauvegarde`).
- 2026-11-25 — Claude: ordinal patterns measured, not kept (§ 47); "influence" benchmark from Wikidata, WIB-100
  being unpublished (§ 48); notion coherence after Pach et al.: blurry notions (§ 49).
- 2026-12-08 — Mistral watch ([handoff/mistral-veille-2026-12.md](handoff/mistral-veille-2026-12.md), every reference re-opened
  at the source via the arXiv MCP): 21 verified papers added on top of "Papers spotted" (OpenEmbed, EmbeddingGemma 2,
  local-global SAEs, MEDALLION, ConstraintMatch, CAPTOR, Rocchio/CBIR…; off-topic excluded); corrections fruit-SALAD
  (10,000 *generated* fruit images, not human ratings), APOLO (access form), SAM 3 (gated, non-commercial licence);
  3 priority leads "to test" (EmbeddingGemma 2 / OpenEmbed "subject" challenger, local-global SAE notions, EmoSEM
  emotion zones — existing P1 line completed, not duplicated); Rocchio re-ranking and MEDALLION added,
  ConstraintMatch/CAPTOR merged with the existing "Multi-zone query" line, all "to test".
