# 核查原文、文献总表和双语引用

**先查原文。** 打开作者给出的论文或出版社、会议官网上的正式版本。把稿中一句话拆成可核查的判断，逐项找原文页码、节、公式或表格。记录作者实际比较的对象、数据划分和适用条件。只读到标题、摘要、二手介绍或无法确认版本时，保持待核，并指出当前最稳妥的表述。

1. 每篇工作在 [sources.csv](../assets/sources.csv) 保留一个稳定的 `id` 和唯一的 `bibtex_key`，英中两版共用。填入原文网址、版本、题名、完整作者、年份和出处。同一来源支持多句话时，在同一行的 `page_or_section` 和 `supported_claim` 中用相同编号逐一对应，`first_use` 可记录首次引用位置。确认原文支持这些判断后再将 `verification_status` 标为 `verified` 或“已核”。
2. 从核实过的出版页面或作者提供的记录取得 BibTeX。保留条目类型、作者顺序和专名大小写，核对年份、出处和 DOI 后沿用项目键。仅有 CSV 时，先核实条目类型及元数据再生成条目，不推断缺失的卷期、页码或 DOI。将已核条目放入项目的 `.bib`，按模板在两版稿件中用同一键引用。第一次引用时检查两个主文件的文献库命令是否启用。
3. 用下面的只读检查定位不一致，核实后按作者授权修改，再编译两版并对读引用附近的句子。对于仍有争议的判断，交付原句、原文位置、实际支持的范围和建议改法。

## 本地检查

在含 `SKILL.md` 的目录运行，替换 `PROJECT` 为本次论文路径。

```bash
python scripts/citation_check.py --sources PROJECT/project/sources.csv --bib PROJECT/References/references.bib --tex PROJECT/English --other-tex PROJECT/Chinese
```

使用 Python 3.9+ 标准库。输入为 UTF-8。可以列出多个 `.bib` 文件，两组稿件分别接受多个 `.tex` 文件或目录。只看一版时省略 `--other-tex`。目录会递归扫描所有 `.tex`，包括备份与未启用章节。按文件检查时列出所有使用的分节文件。脚本不展开 `\input`、自定义宏、条件或 BibTeX 字符串。它识别常见的 `\cite`、`\citep`、`\citet`、`\textcite`、`\parencite` 等命令，假定 BibTeX 条目各从新行开始。

输出 JSON，含问题类型、键、文件位置和相关字段。退出码 0 表示所查范围内未发现冲突，1 表示有项目待复核，2 表示输入错误。空工程可通过，检查 `cited_keys` 是否符合预期。

| 提示 | 如何处理 |
|---|---|
| `only-in-tex` / `only-in-other-tex` | 某键仅出现在一版，回到同一段落核对。键集合相同也要核查每次引用的主张。 |
| `missing-bib` / `missing-source` | 检查键的大小写、文献库和总表。重复键及重复编号单独报告。 |
| `unverified` / `missing-evidence` | 已引用但尚未标为已核，或缺原文位置、支持的判断等字段。 |
| `metadata-difference` / `inspect-metadata` | 已引用记录的题名、作者、年份或出处有差异，或字段无法直接读取。核对原始版本，注意缩写和姓名格式。 |
| `inspect-citation` / `inspect-bib-field` | 复杂引用、通配符、空键或可疑书目字段需要手查。 |

本工具只比较本地记录，不访问网络、执行 TeX、改动文件或自动认证论文真实性。记录中的“已核”状态由维护者填写，检查通过不能证明引文支持稿中结论。
