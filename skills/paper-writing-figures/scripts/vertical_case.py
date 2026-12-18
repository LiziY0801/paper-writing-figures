"""Single-column evidence, comparison and outcome. Two SVG units per point."""
if __package__:
    from .svg_core import Canvas, WHITE, element, label, need, strings
else:
    from svg_core import Canvas, WHITE, element, label, need, strings

INK, GREY, RULE = "#171F2A", "#404D5D", "#748298"
PINE, MINT, PLUM, ROSE = "#005F56", "#E0F4ED", "#83375C", "#F9E9F1"
SERIF = "Times New Roman, Times, serif"
MONO = "Consolas, Liberation Mono, monospace"


def icons(c):
    """Two small paths identify the speaker and the source of evidence."""
    def shape(d, color):
        element(c.g, "path", d=d, fill=color, stroke=INK, stroke_width=1.45,
                stroke_linecap="round", stroke_linejoin="round")

    c.group("requester")
    c.g.set("transform", "translate(441 25)")
    shape("M-20 20 Q-20 12 -5 8 L-4 3 H4 L6 8 Q20 12 20 20 Z", "#B8D6EE")
    shape("M-4 1 V7 Q0 14 4 7 V1 Z", "#F8CE9F")
    shape("M-9 0 C-19 -8 -11 -22 -6 -19 C0 -28 17 -17 12 -4 L9 1 Z", "#88583E")
    shape("M-10 -9 Q-5 -10 -4 -16 Q-1 -11 10 -9 C11 9 -11 9 -10 -9 Z", "#F8CE9F")
    for x in (-4, 4):
        c.dot(x, -6, 1.35, INK)
    c.path("M-2.5 -1 Q0 2 2.5 -1", INK, 1.2)

    c.group("reader")
    c.g.set("transform", "translate(28 99)")
    c.line(3, -16, 3, -26, INK)
    c.dot(3, -27, 2.45, "#D59171", INK)
    c.rect(-20, -8, 40, 11, "#B8D6EE", INK, 3)
    c.rect(-16, -18, 32, 29, "#E7F2FA", INK, 8)
    c.rect(-12, -13, 24, 16, "#344456", INK, 5)
    for x in (-5, 5):
        c.rect(x-1.7, -8, 3.4, 5.5, "#A3F0DB", r=1.6)
    shape("M-16 19 V1 L0 10 L16 1 V19 L0 28 Z", WHITE)
    shape("M0 13 L-18 4 V21 L0 30 L18 21 V4 Z", "#EDB754")
    c.line(0, 13, 0, 29, INK)
    c.line(3, 14, 3, 27, INK, 1.1)
    c.line(-14, 10, -6, 14, INK, 1.15)
    c.line(-14, 14, -6, 18, INK, 1.15)


def coverage_rows(info):
    """Cumulative coverage of a fixed subset, never a sum across cutoffs."""
    total, n = info["population"], info["subset"]
    need(type(total) is int and type(n) is int and 0 < n <= total,
         "Use integer counts with 0 < subset <= population")
    rows = info["top_k"]
    need(isinstance(rows, list) and 2 <= len(rows) <= 5, "Supply 2 to 5 top-k counts")
    last_k, last_count = 0, 0
    for row in rows:
        need(isinstance(row, list) and len(row) == 2, "Each top_k row needs [k, count]")
        k, count = row
        need(type(k) is int and type(count) is int and last_k < k and last_count <= count <= n,
             "Require increasing positive integer k and nondecreasing integer counts in [0, subset]")
        last_k, last_count = k, count
    return rows


def rate_rows(info):
    """Keep reported percentages separate from exact counts."""
    rows = info["top_k"]
    need(isinstance(rows, list) and 2 <= len(rows) <= 5, "Supply 2 to 5 top-k rates")
    last_k, last_rate = 0, 0
    for row in rows:
        need(isinstance(row, list) and len(row) == 2, "Each rate needs [k, percent]")
        k, rate = row
        need(type(k) is int and k > last_k and type(rate) in (int, float)
             and last_rate <= rate <= 100,
             "Require increasing positive integer k and nondecreasing percentages in [0, 100]")
        last_k, last_rate = k, rate
    return rows


def roles(d, key, n):
    colors = {"neutral": (GREY, "#EEF4FA"), "positive": (PINE, MINT), "negative": (PLUM, ROSE)}
    values = strings(d.get(key, ["neutral"]*n), n)
    need(all(v in colors for v in values), "Choose neutral, positive or negative for each role")
    return [colors[v] for v in values]


def case(d):
    labels = strings(d["captions"], 3)
    letters = d.get("letters", True)
    need(type(letters) is bool, "letters must be true or false")
    evidence = d["excerpts"]
    need(isinstance(evidence, list) and 2 <= len(evidence) <= 4, "Use 2 to 4 evidence excerpts")
    choices = d["choices"]
    need(isinstance(choices, list) and len(choices) == 2, "Give two choices")
    need(isinstance(d["steps"], list) and 1 <= len(d["steps"]) <= 4, "Use 1 to 4 steps")
    steps = strings(d["steps"], len(d["steps"]))
    step_colors = roles(d, "step_roles", len(steps))
    choice_colors = roles(d, "choice_roles", len(choices))
    evidence_colors = roles(d, "evidence_roles", len(evidence))
    endings = [key for key in ("rates", "coverage", "trace") if key in d]
    need(len(endings) == 1, "Supply exactly one of rates, coverage or trace")
    info = d[endings[0]]
    chart = "trace" not in d
    rates = "rates" in d
    if chart:
        rows = rate_rows(info) if rates else coverage_rows(info)
    else:
        rows = info["events"]
        need(isinstance(rows, list) and 2 <= len(rows) <= 5, "Give 2 to 5 ordered trace events")
    y = 83 + 25*len(evidence)
    foot = y + 232
    bottom = foot + 36 + (23 if chart else 27)*len(rows)
    c = Canvas(d, bottom+20, width=468, heading=False)

    def caption(i, pos):
        pre = f"({'abc'[i]}) " if letters else ""
        c.text(234, pos, pre+labels[i], 18.5, INK, "middle", width=456, font=SERIF)

    need(type(d.get("icons", True)) is bool, "icons must be true or false")
    if d.get("icons", True):
        icons(c)
    left = 55 if d.get("icons", True) else 5
    c.group("task")
    short = len(label(d["task_label"])) == 1
    x = 5 if short or left == 5 else 18
    w = (411 if left == 55 else 463) - x
    split = 31 if short else 70
    c.rect(x, 7, w, 35, WHITE, RULE, 6)
    c.text(x+9, 24, d["task_label"], 15, GREY, bold=True, width=split-15)
    c.line(x+split, 14, x+split, 35, RULE, 1.1)
    c.note(x+split+10, 24, d["task"], 15.5, INK, bold=True, width=w-split-19)
    c.group("evidence")
    c.text(left, 58, d["evidence_label"], 14.5, INK, bold=True, width=269-left)
    source = "Synthetic example" if d["demo"] else d["context"]
    c.text(459, 58, source, 14, GREY, "end", width=182)
    c.rect(left, 71, 461-left, 25*len(evidence)+12, WHITE, RULE, 4)
    for i, line in enumerate(evidence):
        key, snippet = strings(line, 2)
        cy = 90+i*25
        fg, bg = evidence_colors[i]
        c.rect(left+9, cy-10, 137, 20, bg, r=1)
        c.text(left+15, cy, key, 14, fg, bold=True, width=125)
        c.text(left+156, cy, snippet, 14.4, INK, width=299-left)
    for i, item in enumerate(choices):
        title, answer = strings(item, 2)
        x = 251 if i else 5
        fg, bg = choice_colors[i]
        c.group("choice-"+str(i+1))
        c.rect(x, y+13, 212, 51, bg, fg, 6)
        c.text(x+106, y+27, title, 14.5, fg, "middle", True, width=199)
        c.text(x+106, y+49, answer, 16, fg, "middle", True, width=197, font=MONO)
    c.group("comparison")
    # Side-by-side observations do not imply execution of both branches.
    c.text(234, y+39, "vs", 14, GREY, "middle")
    caption(0, y+86)
    c.group("mechanism")
    c.text(5, y+116, d["mechanism_label"], 15, INK, bold=True, width=457)
    stride = 486 / len(steps)
    for i, step in enumerate(steps):
        x, w = 5+stride*i, stride-28
        fg, bg = step_colors[i]
        accent = fg != GREY
        c.rect(x, y+134, w, 35, bg if accent else WHITE, fg if accent else RULE, 4)
        c.text(x+w/2, y+151, step, 15, fg if accent else INK,
               "middle", accent, width=w-11)
        if i+1 < len(steps):
            c.arrow(x+w+5, y+151, x+w+23)
    c.note(234, y+187, d["feedback"], 14.5, GREY, "middle", width=456)
    caption(1, y+210)
    if chart:
        c.group("rates" if rates else "coverage")
        n = 100 if rates else info["subset"]
        name = info["label"] if rates else info["subset_label"]
        c.text(5, foot+7, name, 14.5, INK, bold=True, width=248)
        den = info["scope"] if rates else f"{n:,} of {info['population']:,} {label(info['unit'])}"
        c.text(462, foot+7, den, 14, GREY, "end", width=196)
        for i, (k, count) in enumerate(rows):
            cy = foot+34+i*23
            c.group(f"top-{k}")
            c.text(57, cy, f"Top {k}", 14, INK, "end", width=56)
            c.rect(68, cy-6.5, 294, 13, WHITE, RULE, 1)
            if count:
                c.rect(68, cy-6.5, round(294*count/n, 6), 13,
                       "#7DBFAF", PINE, 1)
            value = f"{count}%" if rates else f"{count:,} / {n:,}"
            c.text(462, cy, value, 14.5, GREY, "end", width=92)
    else:
        c.group("events")
        c.text(5, foot+7, info["label"], 14.5, INK, bold=True, width=456)
        c.line(15, foot+35, 15, foot+35+(len(rows)-1)*27, RULE, 1.35)
        event_colors = roles(d, "event_roles", len(rows))
        for i, row in enumerate(rows):
            name, observed = strings(row, 2)
            cy = foot+35+i*27
            color, _ = event_colors[i]
            c.group(f"event-{i+1}")
            c.dot(15, cy, 4.7, WHITE if color == GREY else color, color)
            c.text(34, cy, name, 14, color, bold=True, width=111)
            c.text(152, cy, observed, 14.5, INK, width=309)
    c.group("outcome-caption")
    caption(2, bottom)
    return c
