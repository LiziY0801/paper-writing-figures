# 从一句话改到一段话

以下均为虚构示例。若记录只支持其中一半，就只用那一半。优先保留作者写得准确的好句。

## 让动作和对象可见

**原句**　The system demonstrated a lack of understanding of the reader’s intent.

**改写**　A reader asked where to return books after closing. The first result listed the service desk’s opening hours.

**中文**　读者要找闭馆后的还书地点，排在首位的结果却只列出了服务台的开放时间。

原句把检索现象归因于系统的理解能力。改句只写日志能证实的请求和返回内容。若接下来要报告回放，写清固定了什么，哪一步改用了另一个选项，以及实际完成的子目标。

## 连续出现 We 时，先找到执行者

**原句**　We build a synonym list. We look up the query. We merge the two result sets.

**改写**　We build a synonym list from the library catalog. When a query matches an entry, the search engine retrieves documents under both terms and merges the results.

**中文**　我们根据图书馆目录建立同义词表。查询命中词表后，检索引擎分别用两个词检索，再合并结果。

保留研究者的选择，后一句交给实际执行操作的系统。只有实现确实包含匹配条件和目录来源时才这样写。连续使用 We 本身无错，不为换主语而改成冗长的被动句。

## 一句话中的技术边界

| 要区分的意思 | 英文选词 | 中文复核 |
|---|---|---|
| 排名与先后顺序 | the second-ranked result / the second step | 排名第二的结果 / 操作的第二步 |
| 局部变化与最终效果 | changed the top result / improved accuracy | 首位变了 / 正确率提高了。后者需要正确性标注和总体对照 |
| 可能与保证 | may, permits / must, guarantees | 允许某个结果出现 / 条件成立时必然出现 |
| 必要与充分 | A only if B / A if B | A 成立需要 B / B 足以推出 A |
| 当前阶段与全部历史 | frozen during training of the new module | 训练新模块时冻结。不能推出基础模型从未微调 |
| 平均与一致 | on average / in each setting | 均值 / 每个设置。逐项核对例外 |
| 对照与因果 | was associated with / caused | 观察到相关 / 因果归因。若预算也变了，要保留替代解释 |

**公式后写什么**　假设两个候选各自的得分变动幅度不超过 $b$，二者的分差最多缩小 $2b$。原领先量严格大于 $2b$ 时，次位者不能追平。等于 $2b$ 时，若两端点都可达到，则可能追平，还需检查平分规则。领先量小于 $2b$ 只说明这个界无法排除换位。该推导谈排序，正确率仍需实验。写作时将这套检查应用到作者真正使用的约束。

## 过渡与收尾

- **前后是计算顺序**　The engine merges the lists and then removes duplicate records. 用动作顺序即可。先核对代码中合并、去重、截断的真实先后。
- **下一段换参照**　The comparison with a larger index leaves open how much latency expansion adds to the original search. 与大索引的比较仍未回答，扩展查询给原检索过程增加了多少延迟。下一段应当真的比较原系统与加入扩展后的系统。
- **读者面前只剩一串数字**　The two systems finished with the same accuracy, but one recovered twice as many missed queries and lost twice as many previous hits. 两个系统最终准确率相同，其中一个找回的漏检查询和丢掉的原有命中都达到另一个的两倍。只有配对计数确实支持时才这样概括。
- **结尾突然换人群或指标**　先问最后一句仍在回答本段的问题吗？若它带来新样本、新划分或新实验，把它移到下一段并给出比较动机。不要给逻辑断点直接补 Moreover。

## 终读

先把每段的第一句连起来，检查论点是否推进。再把上一段最后一句接到下一段第一句，确认基线、单位和时点的每次变化都有来由。最后对读译文，逐项核实名词所指、比较方向、条件、量词和不确定性。中文允许拆句，不能增加英文中没有的证据或因果。
