# 新课题与会话交接

在技能目录调用脚本，将示例目录 `PaperA` 换成课题的绝对路径。需要 Python 3.9+。写作只看预览时留在对话中。作者已确认落稿或要求直接建立工程时按以下方式操作。

## 有项目或模板

先确认目标目录、模板、两种语言的入口、编译命令及当前分支。按原工程构建。若作者希望增加会话记录，且没有等价记录，可用下面的命令。它只新建工作记录，要求两个入口都在课题目录内，且 `project/` 为空或尚不存在。

```sh
python scripts/project.py track PaperA --en en/paper.tex --zh zh/paper.tex
```

## 没有模板的新项目

```sh
python scripts/project.py init PaperA --title "Working draft" --title-zh "论文工作稿"
python scripts/project.py build PaperA
```

- 只在空目录或新路径创建。两套 `main.tex` 分别位于 `English/` 和 `Chinese/`，各有 `sections/`。摘要与七节只提供可调整的起点。按证据改名、合并或删减，保持对应标签一致。标题参数只接受单行纯文本，含公式的题名在源码里编辑。
- 两版共享 `References/references.bib` 和 `Figures/`。录入首个已核文献并用引文键引用后，取消两个主文件末尾文献命令的注释。空库阶段保留注释。工作编号仅用于讨论。
- 只编译可信的工程。脚本优先 Tectonic，其次 latexmk 和 XeLaTeX。首次运行可能下载缺少的 TeX 资源。已有缓存可用 `--engine tectonic --cached`。中文默认用 Fandol。若明确使用操作系统字体，可在初始化时指定 `--fontset windows` 或 `--fontset mac`。
- 检查两个入口旁的 `main.log`、`main.pdf`。交付源码和本次生成的 PDF。若引擎缺失、交叉引用未解析或正文缺字，明确说明当前状态和需复核的位置。模板指定了其他工具链时沿用原命令。

## 只记录本课题

```sh
python scripts/project.py record PaperA --done "已确认引言第一段，尚未写入源码" --sync preview --evidence "见项目内记录 C01" --pending "等预算对照尚缺" --next "解释现有方案的代价"
python scripts/project.py resume PaperA
```

- `record` 只追加到当前项目的 `project/progress.md`，不改论文。状态由操作者据实填写。preview 表示仅预览，source 表示已落稿，compiled 表示已编译，checked 表示已复核。进度中可记认可的原句和位置，长期决定及理由写在 `project/decisions.md`。
- `resume` 按 `project/entries.json` 检查两个入口，显示决定与最近 4000 个字符的进度。先对照实际源码和实验版本，再从上轮认可的表述接续。发生冲突时以实际文件与最新作者指示为准。缺记录时从用户指定的材料恢复进度，避免在相邻课题中搜索补全。
- `project/claims.csv`、`sources.csv` 和 `terms.csv` 初始只有表头。保留历史实验的分母、划分和比较范围。未公开的进度、评审意见和实验记录应与投稿包分开。
