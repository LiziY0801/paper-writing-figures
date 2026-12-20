---
name: paper-writing-figures
description: >-
  Draft, revise, or review evidence-based ML/NLP papers and their figures.
  Use for research storytelling, 中英文论文逐段改写、审稿、图表设计、参考图分析、插图复审、从首稿开始的双语 LaTeX 写作,
  多模态方法图、训练与推理路径、可编辑 Draw.io 和原生 PowerPoint (PPTX) 架构图, paired binary outcome analysis, or editable SVG diagrams showing a population and example (F),
  rank changes (H), ACL-style single-column cases (竖版案例图), or compact two-column
  pipelines (紧凑横版 I), Matplotlib interval and rate plots, and column-width PDF proofs.
  Includes scientific figure review, PDF checks and a 2026 ACL/ICML/ICLR figure atlas. For general translation or unrelated slide decks
  use the user's normal workflow.
---

# Paper Writing & Figures

Follow the requested scope and language. For a Chinese-speaking author collaborating on an English paper, discuss in Chinese, draft complete English paragraphs and provide natural Chinese counterparts. Keep evidence, symbols and qualifiers aligned.

## 论文源稿与排版

**论文从第一段起使用 LaTeX，以 `.tex` 为准。** 先预览，经作者确认或明确要求后落稿。讨论方法、审稿或只看预览时保留文件。Markdown 和 HTML 仅用于讨论或辅助预览。

- **开始落稿**　沿用现有工程和指定模板。新课题没有模板时，独立建立可编译的主文件、分节 `.tex` 和 BibTeX 文献库。同步维护英文正文与逐段中文对照。
- **正文排版**　行内数学和行间公式使用 LaTeX，多行公式按需使用 `amsmath`。章节、图表和公式用 `\label`、`\ref`、`\eqref` 交叉引用，文献用引文命令和文献键。表格用原生 LaTeX，插图优先用矢量文件。
- **交付**　提供可编辑源码和由该源码编译的 PDF。核对两版的公式对齐、编号、缺字、越界、图表及引用。若编译受阻，说明具体原因和未验证项。
- **新课题或换会话**　按[建稿与交接指南](references/project.md)使用 [project.py](scripts/project.py)。已有模板沿用原工程。没有模板时可初始化双语稿和共享文献库。按课题记录认可的段落、证据、待核事项和下一段起点。
- **补实验**　保存旧主张表，按[结果更新指南](references/results-update.md)运行 [claims_check.py](scripts/claims_check.py)。先核对评测口径，再追踪有标记的句子、旧数值和派生结论。
- **核对引文**　按[原文与文献总表核查指南](references/citation-check.md)逐条定位原文。用 [citation_check.py](scripts/citation_check.py) 对照文献表、BibTeX 和两版引用。只有读过对应原文才能标记已核。
- **模拟审稿**　按[三个审稿视角](references/review.md)分别检查贡献、推理和实验。用证据合并分歧，按影响排序。
- **准备投稿**　对照当年官方要求，按[投稿检查指南](references/preflight.md)运行 [preflight.py](scripts/preflight.py)。逐页核对版面、匿名性和模板要求。

## 先确定本轮交付

Read only the relevant materials for the selected project. Identify the active draft, comparison version, code or logs, and bibliography as needed. A question about an edit calls for an explanation. A request to see a draft calls for a preview. When asked to edit files, preserve a recoverable original, change the requested scope and check the resulting files. A named venue does not establish a mandatory structure. Verify current venue requirements from official instructions when they matter.

| Author's goal | Use when relevant | Return |
|---|---|---|
| Find the story, draft or revise a section, review or synchronize LaTeX | [Writing guide](references/writing.md) | A concrete argument, the requested prose or edits, and evidence locations |
| Check claims, comparison protocols, citations, tables, or updated results | [Evidence guide](references/evidence.md) | Recomputed differences, scope and uncertainties, or a ranked list of unresolved issues |
| Compare paired binary first attempts | [Paired analysis](references/paired.md) and [script](scripts/paired_outcomes.py) | Gains and losses, denominator, interval and limits of the sampling design |
| Decide what to draw or find relevant figure precedents | [Annotated atlas](references/atlas.md) and [local search](scripts/find_figures.py) | A few suitable examples, exact figure/page links, and the specific design idea worth borrowing |
| Review a figure for accuracy, spacing or legibility, or learn from a visual reference | [Figure review and six worked SVGs](references/figure-review.md) | Specific details to borrow or preserve, likely misreadings and the smallest useful fixes. Leave the artwork unchanged for review-only requests. |
| Deliver an editable PowerPoint method figure | [Native PPTX export](references/powerpoint.md), [script](scripts/method_pptx.py) and [example](assets/method/clip-training.pptx) | Keep related objects grouped, bind arrows to individual ports and test a move on a copy. |
| Draw a multi-branch architecture or a training graph | [Method diagrams](references/method-diagrams.md), [path checks](scripts/method_graph.py) and [Draw.io export](scripts/method_drawio.py) | Trace operations to evidence. Separate forward computation from supervision, label axes and verify editable connections at print width. |
| Produce or revise a figure | [Figure guide](references/figures.md), [composition examples](references/figure-review.md) and [SVG renderer](scripts/draw.py) | Editable source, rendered check, captions and the intended callout |
| Plot paired estimates, grouped rates or event breakdowns, change colors or export proofs | [Python and Matplotlib engine](references/engine.md) | Verified inputs, editable SVG and, when requested, vector PDF, color and grayscale checks, and a layout report |
| Draw an ACL-style vertical case or compact horizontal I | [Composition, inputs and checks](references/layouts.md) | A single-column decision with evidence, or a full-width computation with evidence aligned across steps |
| Reuse a gallery drawing or compute a new example | [Gallery and scope](references/figure-review.md) and [sources](references/methods.md) | Copy the exact editable SVG for an unchanged drawing. For new data, recompute the values and check the layout. |
| Provide a reusable prompt | [16 prompts](references/prompts.md) | Select and adapt only the relevant prompt |

## Put the claim, prose and figure in agreement

- Start with the question a reader should be able to answer. Connect an observation to the design choice it motivates, the comparison that tests it and the strongest boundary on the answer. A concrete sample explains a mechanism. Its frequency needs a denominator.
- For paragraph-by-paragraph review, give the whole passage, its translation, what changed from the supplied draft and why, verified references or data locations, and a natural bridge when useful. Preserve strong sentences. Do not slow a one-shot request with artificial approval rounds.
- When evidence is incomplete, finish supported work and state the precise gap. Distinguish observed, replayed, simulated, hypothetical and proved statements. Keep adverse findings. Never fill a gap with a sample from this skill.
- Decide whether a figure adds anything beyond a sentence or table. Choose [the layout](references/figures.md) from the claim. Align timing on a shared axis, parallel execution on separate tracks, and decisions at the first observed divergence. Use F for a subgroup and case, H for matched ranks, or I to expose an operation if those structures fit. Design a different layout when necessary.
- For a **vertical case**, put the task and short source excerpts above two alternatives. Follow one decision to an observed outcome or a defined subset. For **compact I**, follow one object through the computation. Prefer an aligned example, matrix, curve or vector to a label that merely names the operation. Expand details only where they clarify a transformation. See [worked layouts](references/layouts.md). Carry forward an approved layout when revising another one.
- Before drawing, consult any figure preferences in the project's working notes. An **introductory figure** can show a concrete failure and its consequence. A **method figure** can carry the same example through the operation that changes the outcome. Keep the object recognizable at publication size. Preserve its position and color where meaningful, emphasize what changes and put explanations in the caption. When given a visual reference, [compare the render with it](references/figure-review.md#从参考图学构图) at the same width. Check reading order and grayscale legibility.
- For requested mixed typography (混合字体、手写标注), use [the optional style](references/engine.md) with `--typography mixed`. Keep headers, operators, axes, numbers and units in their regular faces. Use handwriting for short prompts, tokens and interpretive notes. Preserve the current layout unless a change is requested. For the aligned [CLIP](assets/mixed/clip.svg) and [attention](assets/mixed/attention.svg) examples, add `--view focus`. Check fonts and spacing at print width. Default to `standard`.
- Distinguish a prediction from a verified outcome. Never attach a checkmark just because an item has the highest score. Use aggregate marks for counts and join individual items only by verified identities. Check a changed input or reversed order before reusing a template.
- For a public example, prefer an original rendering of a published method. Link the source table, figure or equation. Keep synthetic inputs labeled even when the formula comes from a paper. Check the SVG description and input files for stale attribution and private details.
- The [atlas](references/atlas.csv) is a targeted set of 94 design precedents. Its IDs are internal lookup keys. Keep manuscript citations separate and verify a source before attributing scientific claims. Distinguish a local index search from opening an original paper.
- In a manuscript, use geometry for the comparison or trend. Keep units, relevant thresholds, uncertainty and just the labels that aid interpretation. Place the population and protocol in the caption, exact values in a table when needed, and bookkeeping in the working files. Statistical plots default to `paper`. Use `--view audit` only for a separate detailed check.
- Before delivery, read the prose, caption and plotted values against their common source. Check bilingual scope, units, comparison direction, panel letters, references, document width and legibility. State what was actually run and what remains unverified.

## Running the helpers

Current [paper examples](assets/paper/) are generated from the six JSON inputs. Use the archived gallery only for an explicit historical match. Use paths relative to this SKILL.md or resolve absolute paths from the user's working directory. Atlas search, paired analysis and six diagram types use the Python 3.9+ standard library. Numeric plots use Matplotlib 3.6+. Optional `--proof` uses Node.js, Playwright and a local Chromium browser. Use `--final-width-pt` to proof at placement size. With PyMuPDF the PDF is checked separately. Verify the report and visually review the grayscale print at scale. See [engine options and checks](references/engine.md). Keep synthetic examples labeled, work on project copies, and save inputs alongside the final plots. Keep unpublished material local unless the user requests a specific transfer.
