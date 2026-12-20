"""Compare two claims.csv snapshots and locate TeX lines for manual review."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
import re
import stat


COLUMNS = "id question claim unit split baseline method denominator estimate uncertainty scope source location status".split()
PROTOCOL = "unit split baseline method denominator scope".split()
CONFIG = "dataset metric budget seed seeds hardware config".split()
MEASURES = ("estimate", "uncertainty", "denominator")
MISSING = {"", "?", "-", "—", "nan", "na", "n/a", "null", "tbd", "unknown", "待补", "待核", "未知"}
VERIFIED = {"verified", "checked", "confirmed", "已核", "已核实", "已核验", "已确认"}
ID = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*")
TAG = re.compile(r"(?<![\w.-])claim\s*:\s*([A-Za-z0-9_.-]*)")
COMMENT = re.compile(r"(?<!\\)(?:\\\\)*%")
# Consume entire numbers, including signs, grouping and exponents. Do not split model IDs or decimals.
NUMBER = re.compile(r"[+-]?(?:(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?|\.\d+)(?:[Ee][+-]?\d+)?")


def snapshot(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        keys = [key.strip() for key in next(rows, [])]
        if not set(COLUMNS) <= set(keys) or "" in keys or len(keys) != len(set(keys)):
            raise ValueError("Use the assets/claims.csv columns once each and unique optional columns.")
        records = {}
        for row in rows:
            if not row:
                continue
            if len(row) != len(keys):
                raise ValueError(f"Line {rows.line_num}: wrong number of fields.")
            record = dict(zip(keys, (s.strip() for s in row)))
            key = record["id"]
            if not ID.fullmatch(key) or key in records:
                raise ValueError(f"Line {rows.line_num}: invalid or duplicate claim ID.")
            records[key] = record
    return records


def numbers(text):
    text = text.replace("−", "-").replace("{,}", ",").replace(r"\pm", "±")
    for match in NUMBER.finditer(text):
        left = text[match.start()-1] if match.start() else ""
        right = text[match.end():match.end()+1]
        if left == "." or re.search(r"[A-Za-z0-9_]", left + right):
            continue
        yield Decimal(match[0].replace(",", "")), match[0]


def linked(path):
    # Skip Windows junctions as well as symlinks, including on Python 3.9.
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT


def tex_files(project):
    if not project.is_dir():
        raise ValueError("PROJECT must be a directory containing the current paper.")

    def fail(exc):
        raise exc

    for folder, dirs, files in os.walk(project, onerror=fail):
        base = Path(folder)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and not linked(base / d))
        for name in sorted(files):
            path = base / name
            if path.suffix.lower() == ".tex" and not linked(path) and path.is_file():
                yield path


def check(old, new, project):
    issues, changes = [], {}
    owners = defaultdict(set)
    index = defaultdict(lambda: defaultdict(set))
    if not old and not new:
        issues.append({"issue": "no_claims"})
    for key in sorted(old.keys() | new.keys()):
        a, b = old.get(key, {}), new.get(key, {})
        for version, record in (("old", a), ("new", b)):
            if not record:
                continue
            missing = [k for k in (*PROTOCOL, "claim", "estimate", "source", "location")
                       if record[k].casefold() in MISSING]
            if missing or record["status"].casefold() not in VERIFIED:
                issues.append({"issue": "check_evidence", "id": key, "version": version,
                               "missing": missing, "status": record["status"]})
            for field in MEASURES:
                for value, _ in numbers(record[field]):
                    owners[value].add(key)
        if a == b:
            continue
        fields = {k: {"before": a.get(k), "after": b.get(k)}
                  for k in sorted(a.keys() | b.keys()) if k != "id" and a.get(k) != b.get(k)}
        changes[key] = {
            "id": key,
            "change": "added" if not a else "removed" if not b else "updated",
            "fields": fields,
            "protocol_changed": [k for k in PROTOCOL + CONFIG if a and b and k in fields],
            "tagged": [],
            "candidates": [],
        }
        # A changed protocol can invalidate a sentence even if its numbers stayed the same.
        for field in MEASURES:
            for value, _ in numbers(a.get(field, "")):
                index[value][key].add(field)

    count = 0
    for file in tex_files(project):
        count += 1
        with file.open(encoding="utf-8-sig") as source:
            for n, line in enumerate(source, 1):
                at = f"{file.relative_to(project).as_posix()}:{n}"
                marker = COMMENT.search(line)
                if marker:
                    comment, line = line[marker.end():], line[:marker.end()-1]
                    for key in sorted(set(TAG.findall(comment))):
                        if key in changes:
                            changes[key]["tagged"].append(at)
                        elif key not in new:
                            issues.append({"issue": "unknown_tag", "id": key, "at": at})
                if not index:
                    continue
                for value, spelling in numbers(line):
                    for key, fields in index.get(value, {}).items():
                        changes[key]["candidates"].append({
                            "at": at, "value": spelling, "fields": sorted(fields),
                            "shared_with": sorted(owners[value] - {key}),
                        })
    if not count:
        issues.append({"issue": "no_tex_files"})
    return {"status": "review" if changes or issues else "clean", "tex_files": count,
            "changes": list(changes.values()), "issues": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path, help="previous claims.csv")
    parser.add_argument("new", type=Path, help="updated claims.csv")
    parser.add_argument("project", type=Path, help="one project containing the English and Chinese .tex files")
    args = parser.parse_args()
    try:
        report = check(snapshot(args.old), snapshot(args.new), args.project)
    except (OSError, UnicodeError, csv.Error, InvalidOperation):
        report = {"status": "error", "error": "Check file access, UTF-8, CSV quoting and number formats."}
    except ValueError as exc:
        report = {"status": "error", "error": str(exc)}
    print(json.dumps(report, indent=2))
    return {"clean": 0, "review": 1, "error": 2}[report["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
