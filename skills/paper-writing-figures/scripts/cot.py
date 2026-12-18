"""Two worked examples of PaLM arithmetic, drawn from Wei et al. (2022)."""
if __package__:
    from .svg_core import (Canvas, element, need, strings, INK, GREY, LINE, FOG, TEAL,
                           BLUE, PALE, GREEN, RUST, WHITE)
else:
    from svg_core import (Canvas, element, need, strings, INK, GREY, LINE, FOG, TEAL,
                          BLUE, PALE, GREEN, RUST, WHITE)

PLUM = "#8C365C"


def amounts(d, keys):
    values = [d[k] for k in keys.split()]
    need(all(type(v) is int and 0 < v < 1000 for v in values), "Use positive integers below 1000")
    return values


def _wire_solutions(d, feet, piece, parts):
    """Separate display order from model identity and derive answers from the stated arithmetic."""
    models = strings(d["models"], 2)
    reviewed = d.get("reviewed_model")
    operations = d.get("wire_operations")
    need(len(set(models)) == 2 and reviewed in models,
         "Name two distinct models and identify the reviewed_model")
    need(isinstance(operations, dict) and set(operations) == set(models),
         "wire_operations must give an evidenced operation for each named model")
    other = next(m for m in models if m != reviewed)
    options = {
        "multiply_mixed": ("Mixes units", f"{feet} × {piece}", feet * piece),
        "convert_divide": ("Converts, then divides", f"({feet} × 12) ÷ {piece}", parts),
    }
    need(all(isinstance(op, str) and op in options for op in operations.values()),
         "Wire operations must be multiply_mixed or convert_divide")
    rows = {model: options[operations[model]] for model in models}
    need(rows[reviewed][2] != parts, "The example must be an error for the reviewed model")
    hit = rows[other][2] == parts
    need(d["cases"] > 0 if hit else d["cases"] < d["subset"],
         "The illustrated outcome is absent from the reported subset")
    return reviewed, other, rows


def _wire_subset(c, n, sub, missed, count, reviewed, other, paper):
    # A single bracket marks the subgroup. The paper reports counts, not item IDs.
    c.group("reviewed-errors")
    c.text(6, 14, f"{n} reviewed {reviewed} error{'s' if n != 1 else ''}", 18, bold=True, width=321)
    rest = n - sub - missed
    width, left = 322, 6
    segments = [(sub, "semantic", BLUE, 105),
                (missed, "missing step" if paper or missed >= 100 else "missing a step", LINE, 112),
                (rest, "other", PALE, 46)]
    # Label directly when the spans fit. Fall back to an ordered legend otherwise.
    direct = paper and all(width*size/n >= reserve for size, _, _, reserve in segments)
    begin = left
    for j, (size, name, col, reserve) in enumerate(segments):
        span = width*size/n
        if size:
            c.rect(round(begin, 3), 53, round(span, 3), 19, col)
        title = name if paper and j else f"{size} {name}"
        if direct:
            c.text(round(begin+span/2, 3), 39, title, 16, BLUE if j == 0 else GREY,
                   "middle", j == 0)
        else:
            x = (6, 109, 250)[j]
            c.rect(x, 34, 9, 11, col)
            c.text(x+13, 39, title, 15, BLUE if j == 0 else GREY,
                   bold=j == 0, width=(87, 125, 66)[j])
        begin += span

    c.group("population")
    right = round(left + width*sub/n, 3)
    mid = round((left + right)/2, 3)
    c.path(f"M{left} 77v6H{right}v-6M{mid} 83v13", BLUE, 1.6)
    element(c.g, "title").text = "Grouped outcomes on the semantic subset"
    c.text(left, 109, other, 16, INK, bold=True, width=110)
    focus = f"on these {sub} questions" if sub != 1 else "on this question"
    c.text(122, 109, focus, 16, GREY, width=203)
    # Keep sparse outcomes together rather than implying a continuous score axis.
    pitch = min(width/sub, 24)
    origin = left + (width - sub*pitch)/2
    for i in range(sub):
        x = round(origin + (i+.5)*pitch, 3)
        c.dot(x, 143, 6.1, TEAL if i < count else WHITE, TEAL if i < count else LINE)
    boundary = round(origin + count*pitch, 3)
    if count:
        c.line(origin, 160, boundary-2, 160, TEAL, 1.8)
    if count < sub:
        c.line(boundary+2, 160, origin+sub*pitch, 160, LINE)
    c.group("outcomes")
    for x, total, name, hit in [(13, count, "correct", True), (155, sub - count, "still incorrect", False)]:
        c.dot(x, 184, 5, TEAL if hit else WHITE, TEAL if hit else LINE)
        c.text(x + 13, 184, f"{total} {name}", 16, TEAL if hit else GREY, bold=hit)
    c.line(346, 5, 346, 201, LINE, 1.2)


def wire(d):
    n, sub, feet, piece = amounts(d, "population subset feet piece_inches")
    count, missed = d["cases"], d.get("missedStep")
    need(type(count) is int and 0 <= count <= sub <= n and sub <= 20,
         "Require 0 <= cases <= subset <= population and at most 20 dots")
    need(type(missed) is int and 0 <= missed <= n - sub,
         "Give missedStep, the non-overlapping count of one-step omissions")
    inches = feet * 12
    parts, remainder = divmod(inches, piece)
    need(not remainder and 2 <= parts <= 12 and feet <= 8, "Use 2–12 whole pieces and up to 8 feet")
    reviewed, other, rows = _wire_solutions(d, feet, piece, parts)
    paper = d.get("view", "paper") == "paper"
    c = Canvas(d, 207, heading=False)
    _wire_subset(c, n, sub, missed, count, reviewed, other, paper)
    c.group("wire-ruler")
    length = f"{feet} feet" if feet != 1 else "1 foot"
    title = f"How many {piece}-inch pieces can you cut from {length} of wire?"
    c.text(365, 14, title, 18, bold=True, width=450 if d["demo"] else 597)
    if d["demo"]:
        c.text(966, 14, "Synthetic example", 15, GREY, "end")
    start, span = 375, 573
    c.line(start, 55, start + span, 55, BLUE, 1.6)
    for i in range(feet + 1):
        x = round(start + span * i / feet, 3)
        c.line(x, 50, x, 61, BLUE, 1.8)
        c.text(x, 39, f"{i} ft", 16, BLUE, "middle", True)
    for i in range(parts):
        x = round(start + span * i / parts, 3)
        c.rect(x + 1.5, 65, round(span / parts - 3, 3), 15,
               TEAL if i == 0 else LINE, r=3)
    c.rect(start, 84, span, 18, FOG)
    for i in range(inches + 1):
        x = round(start + span * i / inches, 3)
        major = i % piece == 0
        c.line(x, 84, x, 102 if major else 96 if i % 3 == 0 else 91, GREY if major else LINE,
               1.7 if major else 1.1)
        if major and (not paper or i in (0, piece, inches)):
            c.text(x, 116, f"{i} in", 16, TEAL if i == piece else GREY, "middle", i == piece)

    c.group("wire-comparison")
    c.line(365, 131, 965, 131, LINE, 1.1)
    for i, (model, (note, expression, answer)) in enumerate(rows.items()):
        y = 153 + 34 * i
        correct = answer == parts
        color = TEAL if correct else RUST
        c.text(369, y, model, 16, bold=True, width=111)
        c.note(487, y, note, 16, GREY, width=184)
        if correct:
            c.rect(674, y - 14, 287, 28, GREEN, r=2)
        c.text(741, y, expression, 17, INK, "middle", width=122)
        c.text(803, y, "=", 17, INK, "middle")
        c.text(824, y, f"{answer} piece{'s' if answer != 1 else ''}", 17, color, bold=True, width=100)
        if correct:
            c.path(f"M 925 {y} l 5 5 10 -12", color, 3)
        else:
            c.path(f"M 927 {y-6} l 11 11 m 0 -11 l -11 11", color, 3)
    return c


def bill(d):
    """Show two reconstructed totals, keyed by the model that produced each answer."""
    base, rate, delivery, tip = amounts(d, "groceries service_pct delivery tip")
    models = strings(d["models"], 2)
    outcomes = d.get("tip_included")
    need(len(set(models)) == 2 and isinstance(outcomes, dict) and set(outcomes) == set(models)
         and all(type(v) is bool for v in outcomes.values()),
         "Supply two distinct models and one verified tip_included boolean per model ID")
    fee, remainder = divmod(base * rate, 100)
    subtotal = base + fee + delivery
    need(not remainder and subtotal + tip <= 999 and tip < 100,
         "Use whole dollar charges with a tip below $100 and a total below $1000")
    paper = d.get("view", "paper") == "paper"
    c = Canvas(d, 184 if paper else 292, width=468, heading=False)
    c.group("receipt")
    c.text(5, 13, "Grocery order", 18, bold=True)
    c.text(463, 13, "Synthetic example" if d["demo"] else "Reconstructed totals", 16, GREY, "end")
    c.text(5, 40, f"How much did the order cost with a ${tip} tip?", 18,
           font="Georgia, Times New Roman, serif")
    c.line(5, 58, 463, 58, LINE, 1)
    if paper:
        c.rect(5, 83, 90, 68, FOG)
        element(c.g, "path", d="M5 151" + "l5 4l5 -4"*9 + "Z", fill=FOG)
        c.line(5, 83, 95, 83, BLUE, 1.8)
        c.note(50, 103, "Subtotal", 16, GREY, "middle")
        c.text(50, 129, f"${subtotal}", 21, INK, "middle", True)
        c.line(95, 118, 115, 118, BLUE, 1.7)
        c.dot(115, 118, 3.2, BLUE)
        for j, model in enumerate(models):
            c.group(f"calculation-{j+1}")
            y = 91 + j*60
            included = outcomes[model]
            col = TEAL if included else RUST
            element(c.g, "title").text = f"{model} · " + ("tip included" if included else "tip omitted")
            c.text(135, y-16, model, 16, INK, bold=True, width=117)
            c.path(f"M115 118V{y+(6 if j == 0 else -6)}Q115 {y} 121 {y}H257", BLUE, 1.7)
            if included:
                c.rect(257, y-14, 83, 28, GREEN, r=3)
                c.text(298, y, f"+ ${tip} tip", 17, col, "middle", True)
            else:
                c.line(257, y, 340, y, RUST, 1.8, True)
            c.arrow(340, y, 378, BLUE)
            c.text(409, y, f"${subtotal+tip if included else subtotal}", 21, col, "middle", True)
            c.path(f"M444 {y}l5 5 10 -12" if included else f"M446 {y-5}l10 10m0 -10l-10 10", col, 2.5)
        return c
    c.text(6, 74, "Receipt", 16, BLUE, bold=True)
    c.rect(5, 88, 209, 161, FOG)
    element(c.g, "path", d="M5 249" + "l5.5 5l5.5 -5"*19 + "Z", fill=FOG)
    c.line(5, 88, 214, 88, BLUE, 2)
    rows = [("Groceries", base), (f"Service fee ({rate}%)", fee), ("Delivery", delivery),
            ("Driver tip", tip)]
    for j, (item, amount) in enumerate(rows):
        y = 111 + j*39
        if j == 3:
            c.group("tip")
            c.rect(5, 209, 209, 36, GREEN)
        elif j:
            c.line(13, y-19, 206, y-19, LINE, 1, True)
        color = TEAL if j == 3 else INK
        c.note(13, y, item, 16, color, bold=j == 3, width=139)
        c.text(204, y, f"${amount}", 17, color, "end", True)

    def down(x, lo, hi, col):
        c.line(x, lo, x, hi-5, col, 1.5)
        element(c.g, "path", d=f"M{x} {hi}l-3.6 -5.5h7.2Z", fill=col)

    c.group("totals")
    c.line(345, 67, 345, 247, LINE, 1)
    c.text(6, 277, "Order total", 17, bold=True)
    for j, model in enumerate(models):
        c.group(f"calculation-{j+1}")
        included = outcomes[model]
        col = TEAL if included else PLUM
        x = 283 + 123*j
        total = subtotal+tip if included else subtotal
        c.text(x, 74, model, 16, INK, "middle", True, width=111)
        for i, value in enumerate((base, base+fee, subtotal)):
            y = 111+i*39
            c.text(x, y, f"${value}", 17, INK, "middle")
            down(x, y+10, y+(19 if i == 2 else 26), col if i == 2 else BLUE)
        c.rect(x-52, 210, 104, 35, GREEN if included else "#F8E9EF", r=1)
        if included:
            c.text(x, 228, f"+ ${tip}", 18, col, "middle", True)
        else:
            c.line(x-35, 222, x+35, 222, col, 1.75, True)
            c.note(x, 234, "Tip omitted", 14, col, "middle", True)
        down(x, 246, 262, col)
        c.text(x-9, 277, f"${total}", 21, col, "middle", True)
        mark_x = x + (29 if total >= 100 else 24)
        mark = f"M{mark_x-6} 276l4 4 8 -10" if included else f"M{mark_x-5} 271l10 10m0 -10l-10 10"
        c.path(mark, col, 2.7)
        element(c.g, "title").text = f"{model} · " + ("correct" if included else "incorrect")
    return c
