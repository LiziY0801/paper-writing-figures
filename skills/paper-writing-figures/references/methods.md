# 六张示例图的来源与证据范围

[正文图与复审要点](figure-review.md)保留六张可编辑 SVG。下列标题链接到[绘图脚本](figures.md)的输入。复用时先区分论文报告的结果、据原文重构的计算和教学用的自构数据。

## [case](../assets/case.json) · 稠密段落检索

Karpukhin 等（EMNLP 2020）在[表 7 第一例](https://aclanthology.org/2020.emnlp-main.550.pdf#page=13)对比同一道水域问题。BM25 检索到 *British Cycling*，DPR 检索到 *Irish Sea*。DPR 用问题与段落向量的点积排序，见[公式 1](https://aclanthology.org/2020.emnlp-main.550.pdf#page=3)。图中改述问题，摘录保留省略标记。两条 `hit` 按原文标注，并与摘录中的答案短语核对。

仅在核数版另列 [Natural Questions 开发集的 8,757 道题](https://aclanthology.org/2020.emnlp-main.550.pdf#page=4)。[表 5 的 Gold 行](https://aclanthology.org/2020.emnlp-main.550.pdf#page=12)报告前 1、5、20、100 篇的检索准确率依次为 **44.9%、66.8%、78.1%、85.0%**。[命中](https://aclanthology.org/2020.emnlp-main.550.pdf#page=2)表示前 k 篇至少一篇包含答案。表 7 未注明该个案的数据划分。

## [case-trace](../assets/case-trace.json) · 漏计小费

Wei 等（NeurIPS 2022，[补充材料图 10 第三例](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=3)）给出两份作答。PaLM 62B 在 40 美元货款上加收 25% 服务费和 3 美元配送费，得到 **53 美元**。PaLM 540B 另计 4 美元小费，得到 **57 美元**。两路总额由公开算式重构。虚线标出遗漏的小费。

## [F](../assets/F.json) · 从错题总体到单位换算

Wei 等（NeurIPS 2022，[补充材料图 9](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=2)）复核了 PaLM 62B 答错的 45 道题。其中 20 道涉及语义理解，18 道漏了一步，另有 7 道其他错误。PaLM 540B 答对了 **20 道语义题中的 6 道**，余下 14 道由相减得到。括号只选中这 20 道。圆点按作答结果分组，位置不代表逐题编号。

[图 10 第一例](https://proceedings.neurips.cc/paper_files/paper/2022/file/9d5609613524ecf4f15af0f7b31abca4-Supplemental-Conference.pdf#page=3)中，PaLM 62B 将 4 与 6 相乘，答 24 段。PaLM 540B 将 4 英尺换为 48 英寸，再按每段 6 英寸相除，答 8 段。

## [H](../assets/H.json) · 倒数排名融合

[Cormack 等](https://doi.org/10.1145/1571941.1572114)（SIGIR 2009，[第 1 节首式](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf#page=1)）从第 1 名起，在各榜单上累加 `1 / (60 + 名次)`。本图使用**自构排名**。仅融合 ABCD 和 BCAD 时，C 排第三。加入 CDAB 后，C 升至第一。核数版下方展开 C 的三项贡献，分数统一乘以 1,000。新增榜单给每项都增加正值，跨列比较应看名次变化。

## [I](../assets/I.json) · CLIP 零样本分类

Radford 等（ICML 2021）在[图 1 第 2–3 步](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=2)用类别描述构建分类器，归一化和点积见[图 3](https://proceedings.mlr.press/v139/radford21a/radford21a.pdf#page=3)。帆船为原创矢量示意图，四个八维投影向量均为**自构数据**。正文用零线上下的短条展示归一化前的分量，核数版列出分量值，计算时把图像和文本向量分别归一化，再逐行点积。余弦相似度最高的类别标为 Top match，仅表示模型选择。示例未运行预训练编码器。

## [I-compact](../assets/I-compact.json) · 缩放点积注意力

Vaswani 等（NeurIPS 2017，[第 3.2.1 节公式 1](https://arxiv.org/pdf/1706.03762#page=4)）给出计算方法。这里用**自构的 Q、K、V 矩阵**演示单个无掩码注意力头。以 *fly* 为查询，点积 `[2, −1, 1]` 除以 √2 后逐行应用 softmax，得到权重约 `[0.620, 0.074, 0.306]`。当前脚本用等宽线列出查询对应的键，正文以零线两侧的短条表达缩放分数，中间矩阵只在选中行显示权重数值。核数版保留完整演算。正文的短箭头表示原始值向量，右侧在独立的统一比例尺下把加权后的值向量首尾相接，得到输出约 `[0.926, 0.380]`。
