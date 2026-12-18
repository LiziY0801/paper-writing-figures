# Paper Writing & Figures

## Standalone writing skill

[**Paper Writing**](skills/paper-writing/SKILL.md) works independently for drafting, bilingual revision, citation checks and LaTeX updates. The [combined skill](skills/paper-writing-figures/SKILL.md) remains available for work with figures.

```text
$skill-installer Install https://github.com/LiziY0801/paper-writing-figures/tree/main/skills/paper-writing
```

```text
$paper-writing Revise this paragraph in English and Chinese. Compare it with the earlier draft, point to the evidence, and show how the next paragraph follows. Preview only.
```

[Worked example](skills/paper-writing/references/worked-example.md) · [11 writing prompts](skills/paper-writing/references/prompts.md) · [Source and evidence templates](skills/paper-writing/assets)

## Combined writing and figure skill

[中文说明](README.md) · [Skill entry point](skills/paper-writing-figures/SKILL.md) · [Figure atlas](skills/paper-writing-figures/references/atlas.csv)

A Codex skill for writing ML and NLP papers from evidence. Discuss a paper in Chinese, draft in English and compare the two versions paragraph by paragraph, or ask for English only. The detailed editorial guides and prompts are in Chinese. The scripts accept English labels and the atlas supports English search terms.

## Install and try it

Send this in a Codex environment with [Skill Installer](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md).

```text
$skill-installer Install https://github.com/LiziY0801/paper-writing-figures/tree/main/skills/paper-writing-figures
```

Alternatively, unpack the standalone skill from [Releases](https://github.com/LiziY0801/paper-writing-figures/releases) into your skills directory. Keep the folder containing SKILL.md intact. Start a new conversation and try a request like this one.

```text
$paper-writing-figures Draft one results paragraph from the attached paired outcomes.
Show the baseline, the denominator, gains and losses. Give an English paragraph,
a Chinese counterpart and a short note on what the comparison cannot establish.
```

## Six editable figures from five published methods

These original diagrams use published examples, a conceptual workflow and two worked calculations. The [source notes](skills/paper-writing-figures/references/methods.md) link each diagram to a specific table, figure or equation. Each SVG also carries its source in the description.

### Single-column cases

The [DPR example](https://aclanthology.org/2020.emnlp-main.550.pdf#page=13) compares two retrieved passages. The bars below it report a separate [Natural Questions development result](https://aclanthology.org/2020.emnlp-main.550.pdf#page=12). The [chain-of-thought example](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=3) follows one grocery order to identify the missing tip.

| [DPR · Retrieval and aggregate accuracy](skills/paper-writing-figures/assets/case.json) | [CoT · One order, two totals](skills/paper-writing-figures/assets/case-trace.json) |
| --- | --- |
| ![Passage titles and top-k retrieval accuracy](examples/case.svg) | ![A four-dollar difference between two PaLM answers](examples/case-trace.svg) |

### Compact I · Self-attention

Follow the [scaled dot-product attention equation](https://arxiv.org/pdf/1706.03762#page=4) across the top. For the query *fly*, the lower half shows how each weight contributes to the output. The projected vectors are synthetic.

![One unmasked self-attention head with a numerical example](examples/I-compact.svg)

[Layout guide](skills/paper-writing-figures/references/layouts.md) · [Compact input](skills/paper-writing-figures/assets/I-compact.json) · [Prompts 14 and 15](skills/paper-writing-figures/references/prompts.md)

### F · Which questions did the larger model answer correctly?

Of 45 PaLM 62B errors reviewed by [Wei et al.](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=2), 20 were semantic errors. PaLM 540B answered six of those 20 questions correctly. One example illustrates the unit conversion. [Edit the F input](skills/paper-writing-figures/assets/F.json).

![Twenty semantic errors and one wire-cutting problem](examples/F.svg)

### H · Which document moves to first place?

The [Reciprocal Rank Fusion](https://doi.org/10.1145/1571941.1572114) example uses invented lists. The third list adds a term to every score. Follow the rank of document C across the two columns. [Edit the H input](skills/paper-writing-figures/assets/H.json).

![Adding a third ranking moves document C from third to first](examples/H.svg)

### I · How does CLIP predict an image class?

The [CLIP workflow](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=2) follows image and text features into the cosine similarity calculation. Two insets show how class names become prompts and how the model compares vectors. [Edit the I input](skills/paper-writing-figures/assets/I.json).

![Zero-shot image classification with CLIP](examples/I.svg)

## Local tools

From the repository root, use Python 3.9 or later. The scripts use only the standard library.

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

Edit a copy of [F](skills/paper-writing-figures/assets/F.json), [H](skills/paper-writing-figures/assets/H.json) or [I](skills/paper-writing-figures/assets/I.json) and pass it to the renderer. Keep `demo` true for illustrative data. H expects the same items in both lists, higher scores first and no ties. I assumes a split and merge. Change the layout if these assumptions do not hold. SVGs retain live text and named groups. In a case, set `letters` or `icons` to false to hide panel letters or speaker icons. Supply exactly one of `rates` (reported percentages), `coverage` (counts) or `trace` (steps). The compact attention example requires three tokens and three 3 × 2 matrices. The renderer also accepts the earlier two-lookup format and direct H scores. Update `source` when adapting any example.

The separate paired demo uses 12 synthetic queries and two seeds. Each row needs `unit,seed,baseline,method` and an optional `stratum`. Outcomes are binary first attempts. The script resamples paired units within strata while keeping the observed training seeds fixed. Confirm that the sampling unit and matching assumptions fit your data before interpreting the interval.

The atlas covers 94 selected main-conference papers from [ACL](https://aclanthology.org/volumes/2026.acl-long/), [ICML](https://proceedings.mlr.press/v306/) and [ICLR](https://proceedings.iclr.cc/paper_files/paper/2026) in 2026. Each entry links to one original figure with a PDF page number and Chinese design notes. The sample focuses on agents, retrieval, planning and reasoning. The layout labels are editorial suggestions. The five method papers used for the gallery are separate from this atlas.
