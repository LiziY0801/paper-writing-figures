# Paper Writing & Figures

Both skills use LaTeX from the first draft. Preview edits before applying them unless the author requests direct changes. Keep the English and Chinese sources in sync and deliver editable files with the PDFs compiled from them.

## Standalone writing skill

[**Paper Writing**](skills/paper-writing/SKILL.md) works independently for drafting, bilingual revision, citation checks and LaTeX updates. The [combined skill](skills/paper-writing-figures/SKILL.md) remains available for work with figures.

```text
$skill-installer Install https://github.com/LiziY0801/paper-writing-figures/tree/main/skills/paper-writing
```

```text
$paper-writing Revise this paragraph in English and Chinese. Compare it with the earlier draft, point to the evidence, and show how the next paragraph follows. Preview only.
```

[Worked example](skills/paper-writing/references/worked-example.md) · [11 writing prompts](skills/paper-writing/references/prompts.md) · [Source and evidence templates](skills/paper-writing/assets)

## From the first draft to submission

Both skills include the same helpers. Each paper keeps its own records.

| Task | What to expect |
|---|---|
| [Start or resume](skills/paper-writing/references/project.md) | Keep an existing template or start a bilingual LaTeX project. Record approved text, evidence, open issues and the next step. |
| [Refresh results](skills/paper-writing/references/results-update.md) | Compare two claim tables, flag changed protocols and locate affected passages in both drafts. |
| [Verify citations](skills/paper-writing/references/citation-check.md) | Reconcile source records, BibTeX and bilingual citation keys. Check the original paper for actual support. |
| [Review the draft](skills/paper-writing/references/review.md) | Read for novelty, reasoning and experimental evidence. Separate edits from recalculations and new experiments. |
| [Check the submission](skills/paper-writing/references/preflight.md) | Inspect references, logs, PDF page counts and optional anonymity signals. Check the final layout against the current venue rules. |

Use an empty project path from the repository root. The scripts use Python 3.9+. Compilation needs Tectonic or latexmk with XeLaTeX. PDF checks need PyMuPDF. Use `--source-only` to inspect just the sources.

~~~sh
python skills/paper-writing/scripts/project.py init PaperA
python skills/paper-writing/scripts/project.py build PaperA
python skills/paper-writing/scripts/project.py resume PaperA
python skills/paper-writing/scripts/preflight.py PaperA --json
~~~

## Combined writing and figure skill

[中文说明](README.md) · [Skill entry point](skills/paper-writing-figures/SKILL.md) · [Figure atlas](skills/paper-writing-figures/references/atlas.csv) · [Figure review](skills/paper-writing-figures/references/figure-review.md) · [16 prompts](skills/paper-writing-figures/references/prompts.md)

A Codex skill for writing ML and NLP papers from evidence. Discuss a paper in Chinese, draft in English and compare the two versions paragraph by paragraph, or ask for English only. The detailed editorial guides and prompts are in Chinese. The scripts accept English labels and the atlas supports English search terms.

## Editable method diagrams

This original illustration follows [Figure 3 of the CLIP paper](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=3) using synthetic inputs. In the second row, the highest score falls outside the outlined target. Dashed arrows lead to the training losses.

![CLIP training schematic](examples/method/clip-training.png)

[Method guide](skills/paper-writing-figures/references/method-diagrams.md) · [Editable PowerPoint](skills/paper-writing-figures/assets/method/clip-training.pptx) · [Editable SVG](skills/paper-writing-figures/assets/method/clip-training.svg) · [Draw.io source](skills/paper-writing-figures/assets/method/clip-training.drawio) · [Inputs and paths](skills/paper-writing-figures/assets/method/clip-training.json)

Inspired by [draw-in-method](https://github.com/Haohaha-11/draw-in-method), the workflow starts with a computational graph and checks directed connections and training paths against it. The implementation and example are original. The exporter supports the SVG subset used here.

The [PowerPoint exporter](skills/paper-writing-figures/references/powerpoint.md) preserves named groups, editable text and connectors with independent endpoints. Open the example directly in PowerPoint. Regeneration requires Node.js and a local `@oai/artifact-tool` runtime. Run this command from the repository root.

~~~sh
python skills/paper-writing-figures/scripts/method_pptx.py skills/paper-writing-figures/assets/method/clip-training.json out/clip-training.pptx
~~~

## Install and try it

Send this in a Codex environment with [Skill Installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md).

```text
$skill-installer Install https://github.com/LiziY0801/paper-writing-figures/tree/main/skills/paper-writing-figures
```

The installer above uses the main branch. For an earlier version, unpack a package from [Releases](https://github.com/LiziY0801/paper-writing-figures/releases) into your skills directory. Keep the folder containing SKILL.md intact. Start a new conversation and try a request like this one.

```text
$paper-writing-figures Draft one results paragraph from the attached paired outcomes.
Show the baseline, the denominator, gains and losses. Give an English paragraph,
a Chinese counterpart and a short note on what the comparison cannot establish.
```

## Six editable figures from five published methods

Three drawings illustrate published examples. The other three use synthetic inputs to demonstrate the methods. The [source notes](skills/paper-writing-figures/references/methods.md) link each diagram to a specific table, figure or equation. Each SVG also carries its source in the description.

Copy a file from the [editable gallery](skills/paper-writing-figures/assets/paper) to reuse the exact composition shown below. The Python scripts regenerate [the same six figures](examples) from JSON. For a critique without edits, ask for a column-width reading check, possible misinterpretations and the smallest useful changes.

<details>
<summary>Optional mixed typography · CLIP and self-attention</summary>

Use `--typography mixed` for handwritten prompts, tokens and short annotations. Headings, operators, axes and numbers retain their usual faces. The default is `standard`. Both synthetic examples also use the independent `--view focus` option to align rows.

[CLIP SVG](skills/paper-writing-figures/assets/mixed/clip.svg) · [Self-attention SVG](skills/paper-writing-figures/assets/mixed/attention.svg) · [Rendering guide](skills/paper-writing-figures/references/engine.md)

![Handwritten CLIP prompts and class labels](examples/mixed/clip.png)
![Handwritten tokens with regular numeric weights](examples/mixed/attention.png)

Run these commands from the repository root. SVG text uses local fonts, with Comic Sans MS preferred for the annotations. The PNG previews preserve their appearance on other systems.

```bash
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/I.json out/clip.svg --view focus --typography mixed
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/I-compact.json out/attention.svg --view focus --typography mixed
```

</details>

### Single-column cases

The [DPR example](https://aclanthology.org/2020.emnlp-main.550.pdf#page=13) compares two retrieved passages. Underlines mark matching words. An optional audit view includes a separate [Natural Questions development result](https://aclanthology.org/2020.emnlp-main.550.pdf#page=12). The [chain-of-thought example](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=3) branches from a shared subtotal to show where the tip was missed.

| [DPR · Word overlap and answer presence](skills/paper-writing-figures/assets/case.json) | [CoT · One order, two totals](skills/paper-writing-figures/assets/case-trace.json) |
| --- | --- |
| ![Retrieved titles and answer spans](examples/case.svg) | ![A four-dollar difference between two PaLM answers](examples/case-trace.svg) |

### Compact I · Self-attention

For the query *fly*, the scores on the left precede softmax. The matrix uses a single scale for the resulting [attention weights](https://arxiv.org/pdf/1706.03762#page=4). Follow the outlined row across the matrix, then add the three weighted value vectors head to tail. The projected vectors are synthetic.

![One unmasked self-attention head with a numerical example](examples/I-compact.svg)

[Layout guide](skills/paper-writing-figures/references/layouts.md) · [Compact input](skills/paper-writing-figures/assets/I-compact.json) · [Prompts 14 and 15](skills/paper-writing-figures/references/prompts.md)

### F · Which questions did the larger model answer correctly?

Of 45 PaLM 62B errors reviewed by [Wei et al.](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=2), 20 were semantic errors. PaLM 540B answered six of those 20 questions correctly. A bracket identifies the subgroup. Dots show counts grouped by outcome. The wire example shows how converting units changes the answer. [Edit the F input](skills/paper-writing-figures/assets/F.json).

![Twenty semantic errors and one wire-cutting problem](examples/F.svg)

### H · Which document moves to first place?

The [Reciprocal Rank Fusion](https://doi.org/10.1145/1571941.1572114) example uses invented lists. The third list adds a term to every score. Follow the rank of document C across the two columns. [Edit the H input](skills/paper-writing-figures/assets/H.json).

![Adding a third ranking moves document C from third to first](examples/H.svg)

### I · How does CLIP predict an image class?

The [CLIP workflow](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=2) follows image and text features into the cosine similarity calculation. A sailboat illustration and three text prompts take separate paths. Signed bars show the synthetic features before normalization. Top match identifies the prediction. The renderer normalizes them to compute cosine similarity. [Edit the I input](skills/paper-writing-figures/assets/I.json).

![Zero-shot image classification with CLIP](examples/I.svg)

Use `--proof --final-width-pt 218.27` to check a 77 mm column. Optional PyMuPDF checks the printed PDF separately.

## Local tools

From the repository root, use Python 3.9 or later. Search, paired statistics and the six diagrams below use only the standard library. The [current attention layout](examples/I-compact.svg) uses equal-width links for inputs and a shared weight scale for the matrix.

```bash
python skills/paper-writing-figures/scripts/find_figures.py --style H --venue ICML ranking
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/F.json out/F.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/H.json out/H.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/I.json out/I.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/case.json out/case.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/case-trace.json out/case-trace.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/I-compact.json out/I-compact.svg
python skills/paper-writing-figures/scripts/paired_outcomes.py skills/paper-writing-figures/assets/paired-demo.csv
python -m unittest discover -s tests
```

The optional [statistical plots](skills/paper-writing-figures/assets/plots) require Matplotlib 3.6+. Use `--palette` to choose pine, graphite, navy, plum or violet. With Node.js 18+, Playwright and Chromium, `--proof` also writes a vector PDF, color and grayscale PNGs and a layout report. Inspect the final print size and verify source data independently. See the [engine guide](skills/paper-writing-figures/references/engine.md) for dependencies, schema changes and limitations.

```bash
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/plots/interval.json out/interval.svg --palette graphite --proof
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/plots/rate-pair.json out/breakdown.svg --proof
```

Edit a copy of [F](skills/paper-writing-figures/assets/F.json), [H](skills/paper-writing-figures/assets/H.json) or [I](skills/paper-writing-figures/assets/I.json) and pass it to the renderer. Keep `demo` true for illustrative data. H pairs items by ID and requires unique scores within each ranking. Generic I accepts one to three paths and up to two optional insets. Change the layout if these assumptions do not hold. SVGs retain live text and named groups. In the generic case layout, set `letters` or `icons` to false to hide panel letters or speaker icons. Supply exactly one of `rates` (reported percentages), `coverage` (counts) or `trace` (steps). The DPR example uses `rates`. The receipt example takes four charges instead. The compact attention example requires three tokens and three 3 × 2 matrices. The renderer also accepts the earlier two-lookup format and direct H scores. Update `source` when adapting any example.

The separate paired demo uses 12 synthetic queries and two seeds. Each row needs `unit,seed,baseline,method` and an optional `stratum`. Outcomes are binary first attempts. The script resamples paired units within strata while keeping the observed training seeds fixed. Confirm that the sampling unit and matching assumptions fit your data before interpreting the interval.

The atlas covers 94 selected main-conference papers from [ACL](https://aclanthology.org/volumes/2026.acl-long/), [ICML](https://proceedings.mlr.press/v306/) and [ICLR](https://proceedings.iclr.cc/paper_files/paper/2026) in 2026. Each entry links to one original figure with a PDF page number and Chinese design notes. The sample focuses on agents, retrieval, planning and reasoning. The layout labels are editorial suggestions. The five method papers used for the gallery are separate from this atlas.
