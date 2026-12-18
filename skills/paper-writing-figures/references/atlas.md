# 如何借鉴 94 张会议论文插图

先用一句话写出读者看完图后应该能回答的问题，然后选择构图。若要比较方案，至少打开两篇原图，分别找出共同起点、发生变化的位置和结论落点。只借鉴与你的证据相符的结构，按自己的数据重新设计。

| 读者问题 | 可用构图 | 先看哪两张 | 需要的证据 |
|---|---|---|---|
| 这个例子在样本里占多大比例？ | F　总体与个例 | ICLR29、ICLR24 | 明确的统计单位、分母和可定位的案例 |
| 同一对象到下一阶段去了哪里？ | H　候选或路径追踪 | ICML14、ICML02 | 跨阶段稳定的对象标识或可核查的对应关系 |
| 图中哪一步真正做了额外计算？ | I　主流程与局部展开 | ICLR03、ACL01 | 模块输入、输出、依赖关系和生效阶段 |

## F　让个例和总体互相解释

[ReasoningBank 图 1，ICLR29](https://proceedings.iclr.cc/paper_files/paper/2026/file/980ea04d23d1f6908964eba2a74afe45-Paper-Conference.pdf#page=2) 从右侧曲线的一处差异引到左侧的三种记忆内容。[Just Do It!? 图 1，ICLR24](https://proceedings.iclr.cc/paper_files/paper/2026/file/ea7623ff02edffe68866f88da2667592-Paper-Conference.pdf#page=2) 先让读者看到界面局部和任务，随后展示类别、汇总数据和失败方式。这两种顺序分别适合“解释这个数据点”和“这个现象多常见”。

- 先圈定一个可核验的子集。正文中的分母、图中的计数单位和引线起点应当一致。点阵若只是按类别排布，在图注中写明点序无时间含义。
- 个例只展开关键一步。比如说明一次检索为何失误，可以在同一条查询下排印两个结果片段，并标出哪个词引起差异。
- 只有原始记录能将个案定位到某个统计单元时，才能从该点拉出引线。若个例取自另一个集合，单列来源并取消引线。只有个例时可用 [Action Boundary Blindness 图 2，ACL20](https://aclanthology.org/2026.acl-long.1711.pdf#page=5) 的共享输入与双分支结构。

**读图测试**　遮住正文，读者能否说出“分母是什么、选中了谁、还能对另外的样本作何判断”？

## H　把顺序变化和身份变化分开

[De-Linearizing Agent Traces 图 1，ICML14](https://raw.githubusercontent.com/mlresearch/v306/main/assets/li26x/li26x.pdf#page=2) 在多条顺序不同的轨迹中复用节点标签和描边色，再转为依赖图。[Agentic Monte Carlo 图 2，ICML02](https://raw.githubusercontent.com/mlresearch/v306/main/assets/hwang26i/hwang26i.pdf#page=2) 将采样步对齐，并在底部标出重采样的去向。前者靠重复标识追踪对象，后者需要额外显示分叉和保留关系。

- 在两阶段之间先按对象 ID 关联数据，再分别排序。将名次交给纵向位置，将身份交给名称、符号和颜色。相同名次的两个对象可能并非同一个。
- 连线穿插时，先减少无关标注，再决定是否只强调少数变化。若隐藏对象，交代筛选规则与总数量。颜色以外还要有一条识别线索。
- 对有复制、合并或缺失项的记录，明确画出对应关系。对并列名次标明处理规则。只有前后分布时，用并排分布图，无法追踪具体个体。
- 比较两条树路径时可参考 [ACL09 图 1](https://aclanthology.org/2026.acl-long.597.pdf#page=1)，锁定节点的位置，只改变走过的边。

**读图测试**　任取一个中间名次，从右向左能否找回原对象？打印成灰度后再试一次。

## I　把计算细节挂回主流程

[MEM1 图 1，ICLR03](https://proceedings.iclr.cc/paper_files/paper/2026/file/5fc8b3bdfbb9167b5144df5d3fae4616-Paper-Conference.pdf#page=4) 把任务到更新的路径放在上方，再用引线展开词元和矩阵。[EquivPruner 图 2，ACL01](https://aclanthology.org/2026.acl-long.100.pdf#page=4) 用上下两区区分训练和推理，并指出训练产物在哪些候选上起作用。

- 先画从输入到输出的一条连续路径。保留真正存在的跳接、共享模块和分支合并。隐藏细节后，这条路径应能独立读通。
- 局部展开优先解释容易误解的操作。若需点明中间量如何反馈到主线，可参考 [ICML03 图 3](https://raw.githubusercontent.com/mlresearch/v306/main/assets/jiang26y/jiang26y.pdf#page=5)。单纯放大用无箭头引线。传值或更新用带方向的箭头，并注明传递对象。
- 用阶段标签说明何时运行哪些模块。若一个框同时参与训练与推理，固定名称和标记，将训练专用的输入及更新箭头留在对应分区。

**读图测试**　只沿推理路径读一遍，是否会误以为每次运行都要重新训练？再沿训练路径核对每个更新目标。

## 何时组合，何时换图

- **F + H**　左侧列出汇总，右侧只展开一个有完整记录的样本。在右侧追踪同一项的去向。避免把单次顺序变化写成全体效果。
- **I + H**　上方保留整条方法路径，下方沿用相同的输入输出名称，展开一次真实候选变化。可看 [AutoTool 图 2，ICML19](https://raw.githubusercontent.com/mlresearch/v306/main/assets/zou26p/zou26p.pdf#page=4) 如何保留一条完整轨迹、压缩其余轨迹。
- **时序或系统开销**　若要表达并发和取消操作，参考 [ICLR09 图 1](https://proceedings.iclr.cc/paper_files/paper/2026/file/0d1986a61e30e5fa408c81216a616e20-Paper-Conference.pdf#page=2) 的分轨时间轴。只有实测起止时间才能支撑按比例长度编码。
- **长文本的逐项差异**　用 [AgentGym2 图 3，ACL24](https://aclanthology.org/2026.acl-long.2058.pdf#page=2) 的列对齐方式，重点短语局部加粗即可。若两次测量的差值和不确定性才是结论，优先考虑点区间图或表格。

## 离线检索

从技能根目录运行。脚本只读取 [atlas.csv](atlas.csv)，查看论文原图需联网。

```bash
python scripts/find_figures.py --style F --limit 3
python scripts/find_figures.py --style H --venue ICML ranking
python scripts/find_figures.py --style I 训练 --venue ACL
python scripts/find_figures.py ICLR29
python scripts/find_figures.py 时间轴 --limit 8 --json
```

空格分隔的关键词需同时命中，英文忽略大小写。可用英文题名、编号、中文笔记、双语标签或图型（case、workflow、hybrid）。默认显示前 5 条。指定风格后，优先列出适合作入门参照的几篇，再按库中顺序展示。无匹配时，普通模式给出提示，JSON 模式返回空数组。

## 样本范围与字段

定向选取 2026 年三场主会正式论文中的智能体、检索、规划和推理等主题。每篇选一张图，按主要表达任务做人工分类。选样和分类带有判断性，比例仅描述这批图例。图号按原文，页码从 PDF 首页算起。部分浏览器会直接下载 ICML 的 PDF，可用图号和页码定位。

| 正式论文集 | 案例 | 流程 | 混合 | 共计 |
|---|---:|---:|---:|---:|
| [ACL 主会长文](https://aclanthology.org/volumes/2026.acl-long/) | 6 | 7 | 11 | 24 |
| [ICML 主会 · PMLR 306](https://proceedings.mlr.press/v306/) | 5 | 15 | 8 | 28 |
| [ICLR 主会](https://proceedings.iclr.cc/paper_files/paper/2026) | 6 | 17 | 19 | 42 |
| 合计 | 17 | 39 | 38 | 94 |

- `id` 是本库的定位编号。正式引用请追溯 `official` 的论文元数据与原文，查看图用 `pdf`。引用设计先例时核查对应图号和页码，切勿直接拿图例作为实验论据。
- `kind` 指所选原图的用途。`observation_zh` 描述原图布局，`takeaway_zh` 给出迁移建议。`tags_zh` 和 `tags_en` 各自列出两个关键词。
- `styles` 是本库对可借鉴局部的编辑标注。F、H、I 由本技能定义，原作者并未采用这套分类。标签可重叠，也可留空，留空的论文仍可用关键词查找。所有多值字段均以 `|` 分隔。
- 本库只提供公开论文的定位信息、原创读图笔记和链接。若需改编或复用原图，另行核对论文的许可与署名要求。
