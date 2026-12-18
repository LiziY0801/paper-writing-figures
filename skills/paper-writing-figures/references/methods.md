# Sources for the six editable figures

Each figure is a new drawing. The links in the headings open its editable inputs. The paper links point to the evidence or calculation behind it.

## [case](../assets/case.json) · Dense passage retrieval

Karpukhin et al. (EMNLP 2020) report two passages for a question about the water between England and Ireland. BM25 retrieves *British Cycling* and DPR retrieves *Irish Sea* ([Table 7, first example](https://aclanthology.org/2020.emnlp-main.550.pdf#page=13)). DPR ranks passages by the dot product of the question and passage vectors ([Eq. 1](https://aclanthology.org/2020.emnlp-main.550.pdf#page=3)).

The bars summarize a separate result. For the [8,757 questions in the Natural Questions development set](https://aclanthology.org/2020.emnlp-main.550.pdf#page=4), the [Gold row of Table 5](https://aclanthology.org/2020.emnlp-main.550.pdf#page=12) reports **44.9%, 66.8%, 78.1% and 85.0%** at *k* = 1, 5, 20 and 100, respectively. A [retrieval hit](https://aclanthology.org/2020.emnlp-main.550.pdf#page=2) means at least one of the first *k* passages contains an answer. Table 7 leaves the example's split unspecified.

## [case-trace](../assets/case-trace.json) · A missed tip

Wei et al. (NeurIPS 2022, [supplement, Fig. 10, third example](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=3)) show two PaLM outputs for one grocery order. The 62B model adds a 25% fee and \$3 for delivery to a \$40 order, reaching **\$53**. The 540B model includes the \$4 tip and reaches **\$57**. The steps summarize the arithmetic in each model's answer.

## [F](../assets/F.json) · From a reviewed subset to one example

Wei et al. (NeurIPS 2022, [supplement, Fig. 9](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=2)) reviewed 45 PaLM 62B errors and classified 20 as semantic errors. PaLM 540B answered **6 of those 20** correctly. The remaining 14 follow by subtraction. This comparison covers only questions the smaller model missed.

In [Fig. 10, first example](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=3), the 62B model multiplies 4 by 6 and reports 24 pieces. The 540B model converts 4 feet of wire to 48 inches, then divides by 6 inches per piece to get 8.

## [H](../assets/H.json) · Reciprocal rank fusion

[Cormack et al.](https://doi.org/10.1145/1571941.1572114) (SIGIR 2009, [§1, first formula](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf#page=1)) sum `1 / (60 + rank)` over lists, with ranks starting at 1. In this **synthetic example**, fusing `ABCD` and `BCAD` puts C third. Adding `CDAB` moves C to first. The figure multiplies scores by 1,000 for readability. Compare ranks across columns because the third list adds a positive term to every score.

## [I](../assets/I.json) · Zero-shot classification with CLIP

Radford et al. (ICML 2021) show how to turn class descriptions into a classifier in [Fig. 1, steps 2–3](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=2). The diagram uses the normalization and dot products from [Fig. 3](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=3). It shows inference with one prompt per class. The class whose text vector has the highest cosine similarity to the image vector wins.

## [I-compact](../assets/I-compact.json) · Scaled dot-product attention

Vaswani et al. (NeurIPS 2017, [§3.2.1, Eq. 1](https://arxiv.org/pdf/1706.03762#page=4)) define the operation used here for one unmasked head. The query, key and value matrices are **synthetic**. For *fly*, dividing the dot products `[2, −1, 1]` by √2 and applying softmax gives weights of approximately `[0.620, 0.074, 0.306]`. The weighted sum of the value vectors is approximately `[0.926, 0.380]`.
