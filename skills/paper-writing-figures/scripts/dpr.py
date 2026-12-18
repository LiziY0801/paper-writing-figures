"""Two retrieval results and a separate top-k evaluation, with explicit evidence."""
import re

if __package__:
    from .svg_core import Canvas, element, label, need, strings, INK, GREY, LINE, TEAL, WHITE, RUST, BLUE
    from .vertical_case import rate_rows
else:
    from svg_core import Canvas, element, label, need, strings, INK, GREY, LINE, TEAL, WHITE, RUST, BLUE
    from vertical_case import rate_rows

PLUM = "#8C365C"
SERIF = "Georgia, Times New Roman, serif"


def _marked(c, y, text, marks, size, left=5):
    """Use live inline spans so emphasis follows the text when font metrics change."""
    c.text(left, y, text, size, INK, width=467-left, font=SERIF)
    line = c.g[-1]
    rest = line.text
    node = line
    for phrase, color in marks:
        prefix, sep, rest = rest.partition(phrase)
        need(sep, f"Missing or out-of-order highlight {phrase!r} in {text!r}")
        if node is line:
            node.text = prefix
        else:
            node.tail = prefix
        node = element(line, "tspan", fill=color, font_weight="bold")
        if color == BLUE:
            node.set("text-decoration", "underline")
        node.text = phrase
    if node is not line:
        node.tail = rest


def _passage(c, y, row, places, answer, paper):
    method = label(row["method"])
    title, excerpt = label(row["title"]), label(row["excerpt"])
    hit = row.get("hit")
    need(type(hit) is bool, f"Give a verified boolean hit for {method}")
    # Check the submitted annotation against the actual quoted span. A mention
    # alone cannot establish the label, so never guess it from method or order.
    match = answer.search(excerpt)
    need(hit == bool(match), f"Check {method}: hit conflicts with the answer span in the excerpt")
    if hit:
        marks = [(match.group(), TEAL)]
    else:
        mentions = sorted((excerpt.find(p), p) for p in places if p in excerpt)
        marks = [(p, BLUE if paper else PLUM) for _, p in mentions]
    col = TEAL if hit else RUST if paper else PLUM
    key = re.sub(r"[^a-z0-9]+", "-", method.lower()).strip("-")
    need(key, "Use a short method ID with at least one ASCII letter or number")
    c.group(key + "-passage")
    if paper:
        # These names describe retrieval families. Underlines mark literal matches,
        # never learned salience, and the verdict is attached to the cited excerpt.
        family = {"bm25": "lexical", "dpr": "dense"}.get(method.casefold())
        c.text(28, y, method, 16, INK, bold=True, width=55 if family else 109)
        if family:
            c.text(83 if key == "bm25" else 70, y, family, 16, GREY)
        c.arrow(139, y, 157, GREY)
        c.text(167, y, title, 16, INK, bold=True, width=145)
        c.path(f"M330 {y}l4 4 8 -10" if hit else f"M331 {y-5}l9 9m0 -9l-9 9", col, 2.2)
        c.note(350, y, "Answer present" if hit else "Answer absent", 15.5, col)
        _marked(c, y+24, excerpt, marks, 16, left=25)
        return key
    c.text(5, y, method, 16, col, bold=True, width=65)
    c.path(f"M73 {y}h13m-5 -4l5 4 -5 4", GREY, 1.6)
    c.text(95, y, title, 17, INK, bold=True, width=223)
    c.path(f"M334 {y}l4 4 8 -10" if hit else f"M335 {y-5}l9 9m0 -9l-9 9", col, 2.4)
    c.note(354, y, "Answer present" if hit else "Answer absent", 14, col, bold=True)
    _marked(c, y+24, excerpt, marks, 17)
    return key


def dpr(d):
    """Compare two annotated excerpts independently of the aggregate data."""
    need(d["style"] == "case" and d["operator"] == "dpr", "Expected case with operator dpr")
    paper = d.get("view", "paper") == "paper"
    need("coverage" not in d and "trace" not in d, "Use a separate generic case for a trace or coverage")
    rates = d.get("rates")
    need(paper or isinstance(rates, dict), "Supply independent rates for the DPR audit chart")
    if "rates" in d:
        need(isinstance(rates, dict), "Expected an aggregate data object")
    rows = rate_rows(rates) if rates is not None else []
    passages = d["passages"]
    need(isinstance(passages, list) and len(passages) == 2 and
         all(isinstance(p, dict) for p in passages), "Supply two method records")
    if rates is not None:
        method = label(rates.get("method"))
        need(method in [p["method"] for p in passages], "rates.method must name the evaluated retriever")
    need(isinstance(d.get("answer"), str), "Supply the answer phrase for evidence verification")
    answer = re.compile(r"(?<!\w)" + re.escape(label(d["answer"])) + r"(?!\w)", re.IGNORECASE)
    places = strings(d["places"], 2) if "places" in d else []
    marks = [(label(d["water_term"]), TEAL)] if "water_term" in d else []
    marks.extend((p, BLUE if paper else PLUM) for p in places)
    bottom = 277 + 24*(len(rows)-1)
    c = Canvas(d, 174 if paper else bottom+2, width=468, heading=False)
    c.group("task")
    c.text(5, 13, "Query" if paper else "Retrieval example", 18, bold=True)
    source = "Synthetic example" if d["demo"] else d.get("case_reference", d["context"])
    c.text(463, 13, source, 16 if paper else 14, GREY, "end", width=297 if paper else 248)
    _marked(c, 40, d["task"], marks, 18)
    if paper:
        c.group("query-branches")
        c.path("M9 55V126Q9 132 15 132H21M9 74H21", LINE, 1.8)
        c.dot(9, 74, 2.7, BLUE)
    else:
        c.line(5, 58, 463, 58, LINE, 1)
        c.line(5, 116, 463, 116, LINE, 1)
    first = _passage(c, 74, passages[0], places, answer, paper)
    second = _passage(c, 132, passages[1], places, answer, paper)
    need(first != second, "Use two distinct method IDs")
    if paper:
        return c

    c.group("metric")
    c.line(5, 177, 463, 177, INK, 1.6)
    c.text(5, 195, f"{method} retrieval accuracy", 18, bold=True, width=245)
    c.text(463, 217, "Answer in the top k passages", 14, GREY, "end")
    c.group("rates")
    c.text(5, 217, rates["label"], 14, GREY, width=245)
    c.text(463, 195, rates["scope"], 14, GREY, "end", width=198)
    c.group("accuracy-scale")
    x0, span = 75, 369
    for pct in (0, 25, 50, 75, 100):
        x = x0 + span*pct/100
        c.text(x, 239, f"{pct}%", 14, GREY, "middle")
        c.line(x, 251, x, 257 if pct else bottom, GREY, 1)
    for j, (k, rate) in enumerate(rows):
        y = 267 + 24*j
        c.group(f"top-{k}")
        c.text(64, y, f"Top {k}", 15, INK, "end", width=62)
        width = round(span*rate/100, 6)
        c.rect(x0, y-7, span, 14, "none")
        if rate:
            c.rect(x0, y-7, width, 14, TEAL)
        inside = rate > 85
        c.text(x0+width+(-7 if inside else 7), y, f"{rate}%", 15, WHITE if inside else TEAL,
               "end" if inside else "start", True, width=62)
        if not inside:
            c.g[-1].attrib.update({"paint-order": "stroke", "stroke": WHITE, "stroke-width": "3"})
    return c
