"""Read-only consistency checks across LaTeX citations, BibTeX and a human evidence log."""
import argparse
import csv
import json
import os
from pathlib import Path
import re
import stat
import sys

REQUIRED = "title authors year venue url version page_or_section supported_claim".split()
CHECKED = {"verified", "已核", "已核实", "已核验"}
CITE = re.compile(
    r"\\(?:cite(?:t|p|alt|alp|num|author|yearpar|year|title|url|fullauthor)?|"
    r"(?:no|auto|foot|full|super|text|paren|smart)cite)\*?(?![a-zA-Z])"
    r"\s*(?:\[(?:[^\]\\]|\\.)*\]\s*){0,2}(?:\{([^{}]*)\})?",
    re.I,
)
EXAMPLES = re.compile(
    r"\\begin\{(verbatim\*?|lstlisting|minted|comment)\}.*?\\end\{\1\}"
    r"|\\verb\*?([^\sA-Za-z])[^\n]*?\2|\\\\|\\%|%[^\n]*",
    re.S,
)


def linked(path):
    # os.walk can descend into Windows junctions even with followlinks=False.
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT


def tex_files(root):
    def fail(exc):
        raise exc

    for folder, dirs, files in os.walk(root, onerror=fail):
        base = Path(folder)
        dirs[:] = [d for d in dirs if not linked(base / d)]
        for name in files:
            path = base / name
            if path.suffix.lower() == ".tex" and not linked(path) and path.is_file():
                yield path


def citations(paths, report):
    found = {}
    files = set()
    for path in paths:
        if path.is_file() and path.suffix.lower() == ".tex":
            files.add(path)
        elif path.is_dir():
            matches = list(tex_files(path))
            if not matches:
                raise ValueError(f"No .tex files in {path}")
            files.update(matches)
        else:
            raise ValueError(f"Expected an existing .tex file or directory: {path}")
    for file in sorted(files):
        text = file.read_text(encoding="utf-8-sig")
        text = EXAMPLES.sub(lambda m: "\n" * m[0].count("\n"), text)
        text = text.split(r"\end{document}", 1)[0]
        for m in CITE.finditer(text):
            loc = f"{file}:{text.count(chr(10), 0, m.start())+1}"
            for part in (m[1] or "").split(","):
                key = part.strip()
                if not key or re.search(r"[\s\\{}#*]", key):
                    report("inspect-citation", "", loc)
                else:
                    found.setdefault(key, loc)
    return found


def bib_entries(path, report):
    """Read literal values without executing TeX or guessing BibTeX string expansions."""
    text = path.read_text(encoding="utf-8-sig")
    cursor = 0
    header = re.compile(r"(?m)^[ \t]*@(\w+)\s*([{(])")
    while True:
        m = header.search(text, cursor)
        if not m:
            return
        loc = f"{path}:{text.count(chr(10), 0, m.start())+1}"
        close = "}" if m[2] == "{" else ")"
        start = cursor = m.end()
        depth, quoted, parts = 0, False, []
        while cursor < len(text):
            ch = text[cursor]
            if ch == "\\":
                cursor += 2
                continue
            if not depth and ch == '"':
                quoted = not quoted
            elif not depth and not quoted and ch in (",", close):
                parts.append(text[start:cursor].strip())
                start = cursor + 1
                if ch == close:
                    cursor += 1
                    break
            elif ch == "{":
                depth += 1
            elif ch == "}" and depth:
                depth -= 1
            cursor += 1
        else:
            raise ValueError(f"Unterminated BibTeX entry at {loc}")
        if m[1].lower() in ("string", "preamble", "comment"):
            continue
        key, *fields = parts
        if not key or not fields or re.search(r"[\s{}]", key):
            raise ValueError(f"Invalid BibTeX entry at {loc}")
        values = {}
        for field in fields:
            if not field:
                continue
            name, _, value = field.partition("=")
            name, value = name.strip().lower(), value.strip()
            if not name or not value or name in values:
                report("inspect-bib-field", key, loc, name)
                continue
            if value.isdigit():
                values[name] = value
            elif (
                len(value) >= 2
                and (value[0], value[-1]) in (("{", "}"), ('"', '"'))
                and not re.search(r'["}]\s*#', value)
            ):
                values[name] = value[1:-1]
            else:
                values[name] = None
        yield key, values, loc


def norm(value):
    return " ".join(value.replace("{", "").replace("}", "").split()).casefold()


def audit(sources, bib, tex, other_tex=None):
    issues = []

    def report(code, key, location, field=""):
        item = dict(issue=code, key=key, location=location)
        if field:
            item["field"] = field
        issues.append(item)

    records, ids, entries = {}, {}, {}
    with sources.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        headers = rows.fieldnames or []
        if len(set(headers)) != len(headers) or not set(
            REQUIRED + ["id", "bibtex_key", "verification_status"]
        ) <= set(headers):
            raise ValueError("Use the sources.csv template with unique column names")
        for row in rows:
            loc = f"{sources}:{rows.line_num}"
            if None in row or None in row.values():
                raise ValueError(f"Unexpected number of CSV fields at {loc}")
            row = {k: v.strip() for k, v in row.items()}
            key, number = row["bibtex_key"], row["id"]
            if not number:
                report("missing-id", key, loc)
            elif number in ids:
                report("duplicate-id", key, [ids[number], loc])
            else:
                ids[number] = loc
            if key:
                if key in records:
                    report("duplicate-source-key", key, [records[key][1], loc])
                else:
                    records[key] = row, loc
            elif row["verification_status"].casefold() in CHECKED:
                report("missing-key", "", loc)
    for path in bib:
        for key, fields, loc in bib_entries(path, report):
            if key in entries:
                report("duplicate-bib-key", key, [entries[key][1], loc])
            else:
                entries[key] = fields, loc
    primary = citations(tex, report)
    secondary = citations(other_tex, report) if other_tex else {}
    if other_tex:
        for key in sorted(primary.keys() ^ secondary.keys()):
            report(
                "only-in-tex" if key in primary else "only-in-other-tex",
                key,
                primary.get(key) or secondary[key],
            )
    cited = {**secondary, **primary}
    for key, loc in sorted(cited.items()):
        if key not in entries:
            report("missing-bib", key, loc)
        if key not in records:
            report("missing-source", key, loc)
            continue
        row, origin = records[key]
        if row["verification_status"].casefold() not in CHECKED:
            report("unverified", key, [loc, origin])
        for field in REQUIRED:
            if not row[field]:
                report("missing-evidence", key, origin, field)
        if key in entries:
            fields, where = entries[key]
            for field, options in {
                "title": ["title"],
                "authors": ["author"],
                "year": ["year", "date"],
                "venue": ["booktitle", "journal", "publisher"],
            }.items():
                name = next((n for n in options if n in fields), None)
                value = fields.get(name)
                if not value:
                    report("inspect-metadata", key, where, field)
                elif row[field] and norm(value[:4] if name == "date" else value) != norm(row[field]):
                    report("metadata-difference", key, [origin, where], field)
    return {
        "scope": "Local records only. Verify support in the original paper separately.",
        "cited_keys": len(cited),
        "bib_entries": len(entries),
        "issues": issues,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources", type=Path, required=True)
    p.add_argument("--bib", type=Path, nargs="+", required=True)
    p.add_argument("--tex", type=Path, nargs="+", required=True)
    p.add_argument(
        "--other-tex", type=Path, nargs="+", help="Compare citation keys in a second language"
    )
    try:
        result = audit(**vars(p.parse_args()))
    except (csv.Error, ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    sys.exit(main())
