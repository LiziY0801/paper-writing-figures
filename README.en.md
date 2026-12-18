# Paper Writing & Figures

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

## Two layouts for different reading tasks

**Single-column cases** put the question and the source evidence above two alternatives. Show the decisive operation in one row. End with coverage for a fixed subset or a trace of one observed example. The synthetic library examples below show both options.

| [Cumulative coverage](skills/paper-writing-figures/assets/case.json) | [Observed steps](skills/paper-writing-figures/assets/case-trace.json) |
| --- | --- |
| ![Case with top-k coverage](examples/case.svg) | ![Case with a trace](examples/case-trace.svg) |

**Compact pipeline I** preserves a direct path for the original lookup. The expanded lookup meets it at the merge. Two details explain the matched phrase and the document scores.

![Compact retrieval pipeline](examples/I-compact.svg)

[Composition and color guide](skills/paper-writing-figures/references/layouts.md) · [Compact input](skills/paper-writing-figures/assets/I-compact.json) · [Prompts 14 and 15](skills/paper-writing-figures/references/prompts.md)

## One synthetic library search example, three questions

**F · How common is the problem?** Seven of the twenty queries that originally missed the target at rank one now succeed. The example on the right is drawn from those seven. A net gain also depends on how many prior hits were lost.

![Population and case](examples/F.svg)

**H · Where did the same item go?** Stable document IDs link the two rankings. The book drop guide moves from third to first. Colors and labels preserve identity even when paths cross.

![Rank changes](examples/H.svg)

**I · Which computation explains the change?** The expanded lookup supplies a higher score for the same document. The insets unpack the synonym match and the merge rule.

![Pipeline and details](examples/I.svg)

## Local tools

From the repository root, use Python 3.9 or later. The scripts use only the standard library.

```bash
python skills/paper-writing-figures/scripts/find_figures.py --style H --venue ICML ranking
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/H.json out/H.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/case.json out/case.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/case-trace.json out/case-trace.svg
python skills/paper-writing-figures/scripts/draw.py skills/paper-writing-figures/assets/I-compact.json out/I-compact.svg
python skills/paper-writing-figures/scripts/paired_outcomes.py skills/paper-writing-figures/assets/paired-demo.csv
python -m unittest discover -s tests
```

Edit a copy of [F](skills/paper-writing-figures/assets/F.json), [H](skills/paper-writing-figures/assets/H.json) or [I](skills/paper-writing-figures/assets/I.json) and pass it to the renderer. Keep `demo` true for illustrative data. H expects the same items in both lists, higher scores first and no ties. I assumes a split and merge. Change the layout if these assumptions do not hold. SVGs retain live text and named groups. In a case, set `letters` or `icons` to false to hide panel letters or speaker icons. Supply either `coverage` or `trace`. The compact pipeline implements the library lookup specifically. Adapt its operators and connections to your actual method.

The separate paired demo uses 12 synthetic queries and two seeds. Each row needs `unit,seed,baseline,method` and an optional `stratum`. Outcomes are binary first attempts. The script resamples paired units within strata while keeping the observed training seeds fixed. Confirm that the sampling unit and matching assumptions fit your data before interpreting the interval.

The atlas covers 94 selected main-conference papers from [ACL](https://aclanthology.org/volumes/2026.acl-long/), [ICML](https://proceedings.mlr.press/v306/) and [ICLR](https://proceedings.iclr.cc/paper_files/paper/2026) in 2026. Each entry links to one original figure with a PDF page number and Chinese design notes. The sample focuses on agents, retrieval, planning and reasoning. The layout labels are editorial suggestions. All six SVGs above are original synthetic illustrations.
