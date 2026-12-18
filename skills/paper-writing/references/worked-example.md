# 一轮完整交付示范

**以下是虚构的检索实验。** 索引、问题、数字和记录编号仅展示写作方式。只在作者需要逐段对照时给完整过程。

## 给定材料

作者请我们重写结果段，下一段准备讨论检索预算。旧段写道 “Our method consistently improves retrieval at negligible cost. We also evaluate efficiency.”

| 演示记录 | 可核查内容 |
|---|---|
| E01 | 同一批 50 条留出查询，原查询与扩展查询各取首位文档。两者都正确 27 条，都错误 13 条。仅扩展后正确 7 条，仅原查询正确 3 条。 |
| E02 | 词表命中时多执行一次检索，未记录延迟。 |
| E03 | 计划把相同的候选预算全部分配给原查询。尚无结果。 |

## 推荐稿

**English**

Query expansion increased first-rank accuracy from 60% to 68% on the same 50 held-out queries. It brought the correct document to the top for seven queries and displaced it for three. The net gain of four correct results came at the cost of an additional lookup whenever a query matched the synonym list.

**中文**

在同一批 50 条留出查询上，扩展查询将首位命中率从 60% 提高到 68%。它让 7 条查询的正确文档升至首位，也让另外 3 条查询原本排在首位的正确文档失去了这一位置。最终净增 4 条首位命中，代价是每当查询匹配到同义词表，系统就要多检索一次。

**与旧稿的差别**

原稿的 consistently 掩盖了 3 次退步。negligible cost 需要真实的耗时或资源测量。现在用一项可复核的操作成本收尾，下一段就有了比较预算的理由。若同页表格已经列出完整得失，可把第二句压缩为 “New hits outnumbered lost hits by more than two to one.”

**证据与核算**

演示记录 E01 支持前两句。原查询命中 27 + 3 = 30 条，扩展后命中 27 + 7 = 34 条。差值是 8 个百分点。只有两组总命中数时，无法反推 7 条新增与 3 条损失。E02 支持末句的额外检索。这里是本项目的观察，不需要借一篇外部论文证明本项目的结果。

**下段逻辑**

Could a deeper search with the original query recover the same documents under the same candidate budget?

在相同的候选预算下，只用原查询增加检索深度，能找回同一批文档吗？

如果只记录总命中率，把 “the same documents” 改成 “as many relevant documents”，并把中文改成“同样多的相关文档”。据 E03，这里只能提出待验证问题。若后文并无此实验，把它留在讨论中。

## 如果用户只问为什么

只回答具体疑问。例如作者问“为什么不能写 negligible cost”，可以回答“记录只告诉我们每次命中词表要多查一次，没有给出耗时。额外检索也可能并行执行。现在可以准确写出操作次数，等有相同输入下的延迟对照，再判断开销是否足够小。”此时无需再发整段或改动稿件。
