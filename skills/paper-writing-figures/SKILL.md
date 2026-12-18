---
name: paper-writing-figures
description: >-
  Draft, revise, or review evidence-based ML/NLP papers and their figures.
  Use for research storytelling, 中英文论文逐段改写、审稿、图表设计、双语 LaTeX,
  paired binary outcome analysis, or editable SVG diagrams showing a population and example (F),
  rank changes (H), ACL-style single-column cases (竖版案例图), or compact two-column
  pipelines (紧凑横版 I). Also use to search the annotated
  2026 ACL/ICML/ICLR figure atlas. For general translation or unrelated slide decks
  use the user's normal workflow.
---

# Paper Writing & Figures

Follow the requested scope and language. For a Chinese-speaking author collaborating on an English paper, discuss in Chinese, draft complete English paragraphs and provide natural Chinese counterparts. Keep evidence, symbols and qualifiers aligned.

## 先确定本轮交付

Read only the relevant materials for the selected project. Identify the active draft, comparison version, code or logs, and bibliography as needed. A question about an edit calls for an explanation. A request to see a draft calls for a preview. When asked to edit files, preserve a recoverable original, change the requested scope and check the resulting files. A named venue does not establish a mandatory structure. Verify current venue requirements from official instructions when they matter.

| Author's goal | Use when relevant | Return |
|---|---|---|
| Find the story, draft or revise a section, review or synchronize LaTeX | [Writing guide](references/writing.md) | A concrete argument, the requested prose or edits, and evidence locations |
| Check claims, comparison protocols, citations, tables, or updated results | [Evidence guide](references/evidence.md) | Recomputed differences, scope and uncertainties, or a ranked list of unresolved issues |
| Compare paired binary first attempts | [Paired analysis](references/paired.md) and [script](scripts/paired_outcomes.py) | Gains and losses, denominator, interval and limits of the sampling design |
| Decide what to draw or find relevant figure precedents | [Annotated atlas](references/atlas.md) and [local search](scripts/find_figures.py) | A few suitable examples, exact figure/page links, and the specific design idea worth borrowing |
| Produce or revise a figure | [Figure guide](references/figures.md) and [SVG renderer](scripts/draw.py) | Editable source, rendered check, captions and the intended callout |
| Draw an ACL-style vertical case or compact horizontal I | [Composition, inputs and checks](references/layouts.md) | A single-column decision with evidence, or a full-width computation with two details |
| Reproduce or adapt the six method examples | [Sources and scope](references/methods.md) | Published cases from DPR and CoT, the CLIP workflow, or labeled calculations for RRF and attention |
| Provide a reusable prompt | [15 prompts](references/prompts.md) | Select and adapt only the relevant prompt |

## Put the claim, prose and figure in agreement

- Start with the question a reader should be able to answer. Connect an observation to the design choice it motivates, the comparison that tests it and the strongest boundary on the answer. A concrete sample explains a mechanism. Its frequency needs a denominator.
- For paragraph-by-paragraph review, give the whole passage, its translation, what changed from the supplied draft and why, verified references or data locations, and a natural bridge when useful. Preserve strong sentences. Do not slow a one-shot request with artificial approval rounds.
- When evidence is incomplete, finish supported work and state the precise gap. Distinguish observed, replayed, simulated, hypothetical and proved statements. Keep adverse findings. Never fill a gap with a sample from this skill.
- Choose **F** to connect a subset to one documented member, **H** to follow the same items across two orderings, **I** to reveal the actual computation and an inset. Prefer a direct table, a statistical plot or a different topology if the evidence calls for it. These are editable starting points.
- For a **vertical case**, put the task and short source excerpts above two alternatives. Follow one decision to an observed outcome or a defined subset. For **compact I**, keep the computation horizontal and expand only the necessary details beneath it. See [worked layouts](references/layouts.md). Carry forward an approved layout when revising another one.
- For a public example, prefer an original rendering of a published method. Link the source table, figure or equation. Keep synthetic inputs labeled even when the formula comes from a paper. Check the SVG description and input files for stale attribution and private details.
- The [atlas](references/atlas.csv) is a targeted set of 94 design precedents. Its IDs are internal lookup keys. Keep manuscript citations separate and verify a source before attributing scientific claims. Distinguish a local index search from opening an original paper.
- Before delivery, read the prose, caption and plotted values against their common source. Check bilingual scope, units, comparison direction, panel letters, references, document width and legibility. State what was actually run and what remains unverified.

## Running the helpers

Use paths relative to this SKILL.md, or resolve them to absolute paths from the user's working directory. The Python 3.9+ scripts use only the standard library and run locally. Copy inputs into a working directory, keep demo data marked as synthetic and save new results with project files. The scripts do not require credentials or external services. Keep unpublished material local unless the user requests a specific transfer.
