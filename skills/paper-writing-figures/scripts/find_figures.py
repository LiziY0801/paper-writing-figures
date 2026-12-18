#!/usr/bin/env python3
"""Look up figure layouts in the local, hand-annotated 2026 atlas. Python 3.9+."""

import argparse
import csv
import json
from pathlib import Path
import sys
import unicodedata

ATLAS = Path(__file__).resolve().parents[1] / "references" / "atlas.csv"
# Lead with a few easy-to-read starting points when a style is selected.
START = {
    "F": ("ICLR29", "ICLR24", "ICLR36"),
    "H": ("ICML14", "ICML02", "ACL09", "ICLR04"),
    "I": ("ICLR03", "ACL01", "ICML03", "ICLR07"),
}
KINDS = {"案例": "case example", "流程": "workflow pipeline", "混合": "hybrid"}
DASHES = str.maketrans("‑–—’", "---'")


def normalize(text):
    return unicodedata.normalize("NFKC", text).casefold().translate(DASHES)


def search(rows, keywords, style=None, venue=None):
    words = normalize(" ".join(keywords)).split()
    matches = []
    for row in rows:
        if venue and row["venue"] != venue:
            continue
        if style and style not in row["styles"].split("|"):
            continue
        terms = [row[k] for k in ("id", "venue", "year", "title", "kind",
                                   "observation_zh", "takeaway_zh", "tags_zh", "tags_en")]
        text = normalize(" ".join(terms + [KINDS[row["kind"]]]))
        if all(word in text for word in words):
            matches.append(row)
    priority = {code: i for i, code in enumerate(START.get(style, ()))}
    return sorted(matches, key=lambda r: priority.get(r["id"], len(priority)))


def main():
    parser = argparse.ArgumentParser(description="本地检索论文图例 / Search the offline figure atlas")
    parser.add_argument("keywords", nargs="*", help="中英文关键词或编号，全部匹配 / All terms must match")
    parser.add_argument("--style", type=str.upper, choices=tuple(START),
                        help="F 总体与案例 / context, H 身份追踪 / tracking, I 计算展开 / detail")
    parser.add_argument("--venue", type=str.upper, choices=("ACL", "ICML", "ICLR"))
    parser.add_argument("--limit", type=int, default=5, help="最多显示条数 / Maximum hits (default 5)")
    parser.add_argument("--json", action="store_true", help="输出 JSON 数组 / Print a JSON array")
    args = parser.parse_intermixed_args()
    if args.limit < 1:
        parser.error("--limit 须为正整数 / expected a positive integer")
    try:
        with ATLAS.open(encoding="utf-8-sig", newline="") as fp:
            hits = search(csv.DictReader(fp), args.keywords, args.style, args.venue)
    except (OSError, UnicodeError, KeyError, csv.Error) as exc:
        parser.error(f"无法读取图例库 / Could not read references/atlas.csv ({exc})")
    shown = hits[:args.limit]
    if args.json:
        print(json.dumps(shown, ensure_ascii=False, indent=2))
        return
    if not hits:
        print("未找到匹配的图例。请减少关键词或放宽筛选条件。 / No matches. Try fewer filters.")
        return
    print(f"共 {len(hits)} 条，显示 {len(shown)} 条 / Showing {len(shown)} of {len(hits)}")
    for r in shown:
        print(f"\n{r['id']}  {r['venue']} {r['year']}  Fig. {r['figure']}  PDF p. {r['pdf_page']}")
        print(r["title"])
        print(f"{r['kind']}  {r['styles'] or '–'}  {r['tags_zh']}  {r['tags_en']}")
        print("原图  " + r["observation_zh"])
        print("借鉴  " + r["takeaway_zh"])
        print(r["official"])
        print(r["pdf"])


if __name__ == "__main__":
    # Keep redirected output UTF-8 on Windows too.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
