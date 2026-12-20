"""Start an empty bilingual LaTeX project, build it, or resume work in that project."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent.parent
LANGUAGES = ("English", "Chinese")
SECTIONS = [
    ("introduction", "Introduction", "引言"),
    ("related", "Related Work", "相关工作"),
    ("method", "Method", "方法"),
    ("setup", "Experimental Setup", "实验设置"),
    ("results", "Results", "实验结果"),
    ("analysis", "Analysis", "分析"),
    ("conclusion", "Conclusion", "结论"),
]
TABLES = ("claims.csv", "sources.csv", "terms.csv")


def safe(root, name):
    p = root / name
    if p.is_symlink() or not p.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path leaves project or is a symbolic link: {name}")
    return p


def create(p, text):
    with p.open("x", encoding="utf-8", newline="\n") as f:
        f.write(text)


def tex(title):
    if not title.strip() or not title.isprintable():
        raise ValueError("Supply a plain, single-line title")
    mapping = {"\\": r"\textbackslash{}", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}"}
    return "".join(mapping.get(c, "\\" + c if c in "&%$#_{}" else c) for c in title.strip())


def manuscript(zh, title, fontset):
    pre = "% !TeX program = xelatex\n\\documentclass[10pt]{article}\n"
    if zh:
        pre += "\\usepackage[UTF8,fontset=" + fontset + "]{ctex}\n"
    return (pre + r"""\usepackage{amsmath,amssymb,booktabs,graphicx}
\graphicspath{{../Figures/}}
\title{""" + tex(title) + r"""}
\author{}
\date{}
\begin{document}
\maketitle
\begin{abstract}
\input{sections/abstract}
\end{abstract}
""" + "".join("\\input{sections/" + slug + "}\n" for slug, _, _ in SECTIONS)
        + r"""% Uncomment both lines after adding the first verified citation.
%\bibliographystyle{plain}
%\bibliography{../References/references}
\end{document}
""")


def track(root, en, zh):
    # In an existing manuscript leave the sources, template and build files untouched.
    for name in (en, zh):
        if Path(name).is_absolute() or not safe(root, name).is_file() or Path(name).suffix != ".tex":
            raise ValueError(f"Use an existing project-relative .tex entry: {name}")
    if (root / en).resolve() == (root / zh).resolve():
        raise ValueError("Supply two distinct entry points")
    en, zh = Path(en).as_posix(), Path(zh).as_posix()
    folder = safe(root, "project")
    if folder.exists() and (not folder.is_dir() or any(folder.iterdir())):
        raise ValueError("Existing project/ records found. Use them in place.")
    folder.mkdir(exist_ok=True)
    for name in TABLES:
        create(folder / name, (HERE / "assets" / name).read_text(encoding="utf-8-sig"))
    create(folder / "entries.json", json.dumps(dict(zip(LANGUAGES, (en, zh))), indent=2,
                                                ensure_ascii=False) + "\n")
    create(folder / "progress.md", "# 论文进度\n\n本记录只适用于当前项目。每次接手先对照以下源码和当前证据。\n\n"
           + "".join(f"- {lang}　{name}\n" for lang, name in zip(LANGUAGES, (en, zh))))
    create(folder / "decisions.md", "# 已确认的决定\n\n| 日期 | 已认可表述或决定 | 理由与证据 | 影响位置 |\n"
           "|---|---|---|---|\n")


def init(root, args):
    if root.is_symlink() or (root.exists() and (not root.is_dir() or any(root.iterdir()))):
        raise ValueError("Choose an empty directory. For existing projects keep the template and use track.")
    for title in (args.title, args.title_zh):
        tex(title)
    root.mkdir(parents=True, exist_ok=True)
    for key in ("References", "Figures", "Experiments"):
        (root / key).mkdir()
    create(root / "References/references.bib", "% Add verified entries and activate both main files.\n")
    for i, lang in enumerate(LANGUAGES):
        folder = root / lang / "sections"
        folder.mkdir(parents=True)
        create(folder.parent / "main.tex", manuscript(i == 1, args.title_zh if i else args.title,
                                                       args.fontset))
        create(folder / "abstract.tex", "% Add the abstract after the main text is stable.\n")
        for slug, en, zh in SECTIONS:
            create(folder / (slug + ".tex"), "\\section{" + (zh if i else en) +
                   "}\\label{sec:" + slug + "}\n% Replace this comment with approved text.\n")
    track(root, "English/main.tex", "Chinese/main.tex")


def entries(root):
    obj = json.loads(safe(root, "project/entries.json").read_text(encoding="utf-8-sig"))
    if not isinstance(obj, dict) or set(obj) != set(LANGUAGES):
        raise ValueError("Invalid project/entries.json")
    paths = []
    for lang in LANGUAGES:
        name = obj[lang]
        if not isinstance(name, str) or Path(name).is_absolute() or Path(name).suffix != ".tex":
            raise ValueError(f"Invalid .tex entry for {lang}")
        p = safe(root, name)
        if not p.is_file():
            raise ValueError(f"Missing {lang} source: {name}")
        paths.append(p)
    if paths[0].resolve() == paths[1].resolve():
        raise ValueError("Supply two distinct entry points")
    return paths


def build(root, args):
    paths = entries(root)
    engine = args.engine
    if engine == "auto":
        engine = "tectonic" if shutil.which("tectonic") else "latexmk"
    if not shutil.which(engine):
        raise ValueError("Install Tectonic or latexmk with XeLaTeX, or use the project's own build.")
    if args.cached and engine != "tectonic":
        raise ValueError("--cached is available with Tectonic only")
    for main in paths:
        if main.name.startswith("-"):
            raise ValueError("Use an entry filename that does not begin with '-'")
        cmd = ([engine, "--untrusted", "--keep-logs"] + (["--only-cached"] if args.cached else [])
               if engine == "tectonic" else
               [engine, "-norc", "-xelatex", "-no-shell-escape", "-halt-on-error", "-interaction=nonstopmode"])
        subprocess.run(cmd + [main.name], cwd=main.parent, check=True)
        pdf = main.with_suffix(".pdf")
        if not pdf.is_file() or pdf.stat().st_size == 0:
            raise ValueError(f"No PDF at {pdf}")
        print(pdf)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    def command(name, help_text):
        item = sub.add_parser(name, help=help_text)
        item.add_argument("root", type=Path)
        return item
    setup = command("init", "Create a standalone draft in an empty directory")
    setup.add_argument("--title", default="Working draft")
    setup.add_argument("--title-zh", default="论文工作稿")
    setup.add_argument("--fontset", choices=("fandol", "windows", "mac"), default="fandol")
    record = command("track", "Add records only, leaving both existing sources unchanged")
    record.add_argument("--en", default="English/main.tex")
    record.add_argument("--zh", default="Chinese/main.tex")
    make = command("build", "Compile both entries in a trusted project")
    make.add_argument("--engine", choices=("auto", "tectonic", "latexmk"), default="auto")
    make.add_argument("--cached", action="store_true")
    log = command("record", "Append one project-scoped handoff")
    log.add_argument("--done", required=True, help="State what was approved or remains a preview")
    log.add_argument("--next", required=True)
    log.add_argument("--evidence", default="尚未提供")
    log.add_argument("--pending", default="待核对")
    log.add_argument("--sync", choices=("preview", "source", "compiled", "checked"), required=True)
    command("resume", "Read this project's decisions and recent progress")
    a = p.parse_args()
    root = a.root.absolute()
    try:
        if root.is_symlink():
            raise ValueError("Use the project directory directly")
        if a.command == "init":
            init(root, a)
        elif a.command == "track":
            track(root, a.en, a.zh)
        elif a.command == "build":
            build(root, a)
        else:
            paths = entries(root)
            progress = safe(root, "project/progress.md")
            if a.command == "record":
                fields = [a.done, a.evidence, a.pending, a.next]
                if not all(s.strip() and s.isprintable() for s in fields):
                    raise ValueError("Use nonempty single-line handoff fields")
                with progress.open("a", encoding="utf-8", newline="\n") as f:
                    f.write(f"\n## {datetime.now(timezone.utc).isoformat(timespec='seconds')} · {a.sync}\n\n")
                    for title, value in zip(["进度", "证据", "待核", "下一步"], fields):
                        f.write(f"- {title}　{value}\n")
            else:
                print(root, *paths, sep="\n")
                print(safe(root, "project/decisions.md").read_text(encoding="utf-8-sig"))
                print(progress.read_text(encoding="utf-8-sig")[-4000:])
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
