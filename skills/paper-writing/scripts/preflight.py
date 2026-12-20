"""Read-only checks on bilingual LaTeX sources and existing build outputs (Python 3.9+)."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys


# Literal LaTeX commands only. Keep line breaks intact so reports point to source lines.
SKIP = re.compile(
    r"\\begin\{(verbatim\*?|lstlisting|minted|comment)\}.*?\\end\{\1\}"
    r"|\\verb\*?([^\sA-Za-z])[^\n]*?\2|\\[%\\]|%[^\n]*", re.S
)
COMMAND = re.compile(
    r"\\(?P<cmd>input|include|label|[cC]?ref|[aA]utoref|eqref|pageref|nameref|"
    r"[cC]ite(?:p|t|alp|alt|author|year(?:par)?|num)?|parencite|textcite|autocite|nocite)\*?\s*"
    r"(?:\[[^\]]*\]\s*){0,2}\{(?P<keys>[^{}]*)\}"
)
LOG = re.compile(
    r"^!|(?:LaTeX|Package \S+|Class \S+) Error:|Undefined control sequence|"
    r"(?:Citation|Reference).*undefined|undefined (?:references|citations)|"
    r"multiply[- ]defined|Missing character:|Overfull \\[hv]box|Float too large|"
    r"Font .*not found|Float\(s\) lost|Too many unprocessed floats|"
    r"Rerun to get|Please \(re\)run|Emergency stop|Fatal error|No pages of output",
    re.I,
)
CONTACT = re.compile(r"[\w.+-]{1,64}@[\w.-]+\.\w+|orcid\.org/|(?:github|gitlab)\.com/", re.I)
IDENTITY = re.compile(
    r"\\(?:author|icmlauthor|affiliation|icmlaffiliation|institute|thanks|email)\s*"
    r"(?:\[[^\]]*\])?\s*\{(?!\s*(?:anonymous|匿名|[}]))", re.I
)


def inside(root, path):
    path = (root / path).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Keep sources, includes and outputs within PROJECT")
    return path


def sources(root, main, anonymous, issues):
    keys = {k: defaultdict(list) for k in ("labels", "refs", "citations")}
    pending, seen, newest = [main], set(), 0
    while pending:
        path = pending.pop()
        name = path.relative_to(root).as_posix()
        if path in seen:
            issues.append(f"{name} repeated or cyclic include, scanned once")
            continue
        seen.add(path)
        if not path.is_file() or (path == main and not path.stat().st_size):
            issues.append(f"{name} missing source or empty main file")
            continue
        newest = max(newest, path.stat().st_mtime_ns)
        text = path.read_text(encoding="utf-8-sig")
        text = SKIP.sub(lambda m: "\n" * m.group().count("\n"), text)
        text = text.split(r"\end{document}", 1)[0]
        if anonymous:
            for hit in list(IDENTITY.finditer(text)) + list(CONTACT.finditer(text)):
                issues.append(f"{name}:{text.count(chr(10), 0, hit.start())+1} review identity or link")
        for match in COMMAND.finditer(text):
            at = f"{name}:{text.count(chr(10), 0, match.start())+1}"
            cmd, value = match["cmd"].lower(), match["keys"].strip()
            if not value or any(c in value for c in "\\#"):
                issues.append(f"{at} unresolved argument for {cmd}")
                continue
            if cmd in ("input", "include"):
                value = value.strip('"')
                child = inside(root, main.parent / value)
                if not child.suffix:
                    child = inside(root, child.with_suffix(".tex"))
                if child.suffix.lower() != ".tex":
                    issues.append(f"{at} non-TeX input skipped")
                else:
                    pending.append(child)
                continue
            kind = "labels" if cmd == "label" else "citations" if "cite" in cmd else "refs"
            for key in value.split(","):
                keys[kind][key.strip()].append(at)
    for key, places in keys["labels"].items():
        if len(places) > 1:
            issues.append(f"{', '.join(places)} duplicate label {key}")
        if key.startswith(("fig:", "tab:")) and key not in keys["refs"]:
            issues.append(f"{places[0]} no literal reference to {key}")
    for key in sorted(keys["refs"].keys() - keys["labels"].keys()):
        issues.append(f"{keys['refs'][key][0]} unresolved reference {key}")
    return keys, newest


def inspect_pdf(path, maximum, anonymous, issues, name):
    try:
        import pymupdf
    except ImportError:
        issues.append(f"{name} PDF unchecked, install PyMuPDF >=1.24.3")
        return "skipped"
    try:
        with pymupdf.open(path) as doc:
            if not doc.is_pdf or doc.needs_pass or not len(doc):
                issues.append(f"{name} invalid, empty or encrypted PDF")
                return "invalid"
            if maximum and len(doc) > maximum:
                issues.append(f"{name} {len(doc)} total pages exceed {maximum}")
            if anonymous:
                author = (doc.metadata.get("author") or "").strip()
                if author and not author.lower().startswith(("anonymous", "匿名")):
                    issues.append(f"{name} review PDF author metadata")
                for page in doc:
                    text = page.get_text()
                    if not text.strip():
                        issues.append(f"{name} page {page.number+1} no extractable text")
                    if CONTACT.search(text) or any(CONTACT.search(link.get("uri") or "") for link in page.get_links()):
                        issues.append(f"{name} page {page.number+1} review contact or repository link")
            return f"{len(doc)} total pages"
    except (RuntimeError, ValueError, OSError) as exc:
        issues.append(f"{name} unreadable PDF ({type(exc).__name__})")
        return "unreadable"


def check(args):
    root = args.project.resolve()
    if not root.is_dir():
        raise ValueError("PROJECT must be a directory")
    entries = {"English": "English/main.tex", "Chinese": "Chinese/main.tex"}
    if not (args.en and args.zh):
        manifest = inside(root, "project/entries.json")
        if manifest.is_file():
            entries = json.loads(manifest.read_text(encoding="utf-8-sig"))
            if not isinstance(entries, dict) or not all(isinstance(entries.get(k), str) and
                                                       entries[k] for k in ("English", "Chinese")):
                raise ValueError("Invalid project/entries.json, supply --en and --zh")
    mains = {"en": inside(root, args.en or entries["English"]), "zh": inside(root, args.zh or entries["Chinese"])}
    if mains["en"] == mains["zh"]:
        raise ValueError("Supply distinct English and Chinese entry points")
    issues, source_keys, checks, outputs = [], {}, {}, set()
    for lang, main in mains.items():
        if main.suffix.lower() != ".tex":
            raise ValueError("Use a .tex entry point")
        keys, newest = sources(root, main, args.anonymous, issues)
        source_keys[lang] = keys
        status = checks[lang] = {k: len(v) for k, v in keys.items()}
        for ext in ("log", "pdf"):
            if args.source_only:
                status[ext] = "skipped (source only)"
                continue
            path = inside(root, getattr(args, lang+"_"+ext) or main.with_suffix("."+ext))
            if path.suffix.lower() != "."+ext:
                raise ValueError(f"Expected a .{ext} output")
            if path in outputs:
                raise ValueError(f"Supply separate English and Chinese .{ext} outputs")
            outputs.add(path)
            name = path.relative_to(root).as_posix()
            if not path.is_file() or not path.stat().st_size:
                issues.append(f"{name} missing or empty, {ext} unchecked")
                status[ext] = "missing"
                continue
            if path.stat().st_mtime_ns < newest:
                issues.append(f"{name} older than TeX source, rebuild")
            if ext == "pdf":
                status[ext] = inspect_pdf(path, args.max_pages if lang == "en" else None,
                                          args.anonymous, issues, name)
            else:
                status[ext] = "scanned"
                completed = False
                with path.open(encoding="utf8", errors="replace") as stream:
                    for line, msg in enumerate(stream, 1):
                        if "Output written on " in msg:
                            completed = True
                        if LOG.search(msg):
                            issues.append(f"{name}:{line} {msg.strip()[:160]}")
                if not completed:
                    issues.append(f"{name} cannot confirm compilation completed")
    for lang, other in (("en", "zh"), ("zh", "en")):
        for kind, mapping in source_keys[lang].items():
            for key in sorted(mapping.keys() - source_keys[other][kind].keys()):
                issues.append(f"{mapping[key][0]} {kind} only in {lang}: {key}")
    return {"checks": checks, "anonymous": args.anonymous, "max_en_pages": args.max_pages, "issues": issues}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__ + " Paths are relative to PROJECT.")
    parser.add_argument("project", type=Path, metavar="PROJECT")
    for lang, folder in (("en", "English"), ("zh", "Chinese")):
        parser.add_argument("--"+lang, metavar="MAIN", help=f"Default project/entries.json or {folder}/main.tex")
        parser.add_argument("--"+lang+"-log", metavar="LOG")
        parser.add_argument("--"+lang+"-pdf", metavar="PDF")
    parser.add_argument("--anonymous", action="store_true", help="Flag possible identities for human review")
    parser.add_argument("--max-pages", type=int, help="Total English PDF page budget, including bibliography")
    parser.add_argument("--source-only", action="store_true", help="Explicitly skip logs and PDFs")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.max_pages is not None and (args.max_pages <= 0 or args.source_only):
        parser.error("--max-pages requires a positive total and PDF inspection")
    try:
        result = check(args)
    except (OSError, RuntimeError, ValueError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for lang, counts in result["checks"].items():
            print(lang, " ".join(f"{k}={v}" for k, v in counts.items()))
        for issue in result["issues"]:
            print("-", issue)
        print(f"{len(result['issues'])} item(s) for review. Manual layout and venue checks still required.")
    return int(bool(result["issues"]))


if __name__ == "__main__":
    sys.exit(main())
