"""Single-column interval and count plots, with editable Matplotlib SVG text."""
import io
import math
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

if __package__:
    from .svg_core import need, label
    from .themes import palette
else:
    from svg_core import need, label
    from themes import palette


def number(value):
    need(type(value) in (int, float) and math.isfinite(value), "Use finite numeric observations")
    return value


def fmt(x, signed=False):
    try:
        value = Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    except InvalidOperation as exc:
        raise ValueError("Rescale the numeric unit so labels fit") from exc
    if not value:
        return "0.00"
    return (("+" if signed and value > 0 else "") + str(value)).replace("-", "−")


def _percent(num, den, *, compact=False):
    """Round the count ratio exactly. Reserve endpoint labels for genuine endpoints."""
    if not den:
        return "N/A"
    if num == den:
        return "100%"
    if 0 < num * 10000 < den:
        return "<0.01%"
    if (den - num) * 10000 < den:
        return ">99.99%"
    rounded = (20000*num + den) // (2*den)
    value = f"{rounded // 100}.{rounded % 100:02d}"
    return (value.rstrip("0").rstrip(".") if compact else value) + "%"


def _endpoint(row, length):
    """Directly label a missing, zero or visually unresolved bar without inflating it."""
    num, den = row["count"], row["n"]
    if not num or length < 1 or (num < den and min(den-num, num)*10000 < den):
        return _percent(num, den, compact=True)
    return ""


def _tail(row):
    """Extra space past the maximum when a near-full bar needs a label."""
    n, k = row["n"], row["count"]
    return _measure(_percent(k, n), 7.2)+5 if k < n and (n-k)*10000 < n else 0


def _rows(items):
    need(isinstance(items, list) and 1 <= len(items) <= 16 and
         all(isinstance(r, dict) for r in items), "Supply 1 to 16 labelled rows")
    labels = [label(r["label"]) for r in items]
    need(len(labels) == len(set(labels)), "Duplicate row labels")
    return items


def intervals(spec):
    rows = _rows(spec["rows"])
    for r in rows:
        n = r["n"]
        need(type(n) is int and n > 0, "Each row needs a positive sample size n")
        x, lo, hi = [number(r[k]) for k in ("estimate", "low", "high")]
        need(lo <= hi, "Interval endpoints out of order")
        need(type(r.get("subgroup", False)) is bool, "subgroup must be boolean")
        # Percentile intervals can exclude the point estimator.
    return rows


def rate_rows(spec):
    rows = _rows(spec["rows"])
    for r in rows:
        num, den = r["count"], r["n"]
        need(type(den) is int and type(num) is int and 0 <= num <= den,
             "Use integer counts with 0 <= count <= n")
        if "percent" in r:
            pct = number(r["percent"])
            need(den and 0 <= pct <= 100 and abs(pct - 100*num/den) <= .00500001,
                 "Reported percentage contradicts count/n")
    if spec.get("partition", False):
        need(spec["partition"] is True and len({r["n"] for r in rows}) == 1 and
             sum(r["count"] for r in rows) == rows[0]["n"],
             "A partition needs one shared denominator and exhaustive, disjoint counts")
    need(type(spec.get("partition", False)) is bool, "partition must be boolean")
    return rows


def pair_rows(spec):
    """Left rows partition trials. Right rows partition the events counted on the left."""
    left = rate_rows({"rows": spec["rows"]})
    right = rate_rows({"rows": spec["breakdown"], "partition": True})
    trials, events = sum(r["n"] for r in left), sum(r["count"] for r in left)
    need(trials > 0 and events > 0 and events == right[0]["n"],
         "Event counts must match the shared denominator on the right")
    names = spec["subtotal"]["members"]
    ids = [label(r["label"]) for r in right]
    need(isinstance(names, list) and 0 < len(names) < len(ids) and
         all(isinstance(name, str) and name in ids for name in names) and
         len(set(names)) == len(names), "Choose a nonempty proper subset of distinct event labels")
    label(spec["subtotal"]["label"])
    if "boundary_before" in spec:
        need(label(spec["boundary_before"]) in [label(r["label"]) for r in left[1:]],
             "boundary_before must identify a trial group after the first")
    return left, right


def _measure(s, size=7, bold=False):
    """Budget in points using the same font configuration as the SVG."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextToPath
    prop = FontProperties(size=size, weight="bold" if bold else "normal")
    width = TextToPath().get_text_width_height_descent(s, prop, False)[0]
    return math.ceil(width) + 1


def _percent_space(rows, size=7.15):
    widths = [_measure(_percent(r["count"], r["n"]), size, True) for r in rows]
    return max(33, max(widths)+4)


@dataclass
class _Panel:
    x: float
    y: float
    width: float
    height: float


def _arrange(width, needs, heights):
    """Keep two panels alongside each other if both fit, otherwise stack at full width."""
    a, b = needs
    need(max(a, b) <= width, "Labels exceed the plotting area. Shorten them or increase width_pt.")
    if a + b + 10 > width:
        return (_Panel(0, 0, width, heights[0]),
                _Panel(0, heights[0]+6, width, heights[1]))
    w = min(max((width-10)/2, a), width-10-b)
    h = max(heights)
    return _Panel(0, 0, w, h), _Panel(w+10, 0, width-10-w, h)


def _pair_layout(spec, rows, width):
    """Preflight the two audit columns independently, including their actual counts."""
    left, right = rows
    subtotal = spec["subtotal"]
    keys = set(subtotal["members"])
    total = sum(r["count"] for r in right if label(r["label"]) in keys)
    needs, columns = [], []
    for j, data in enumerate(rows):
        names = [label(r["label"]) for r in data]
        counts = [f'{r["count"]:,}' if j else f'{r["count"]:,} / {r["n"]:,}' for r in data]
        name_width = max(29, max(_measure(s, 7.4, j and s in keys) for s in names)+4)
        num_width = max(27, max(_measure(s) for s in counts)+4)
        pct_width = _percent_space(data)
        if j:
            pct_width = max(pct_width, _measure(_percent(total, right[0]["n"]), 7.15, True)+4)
        needed = name_width + num_width + pct_width
        if j:
            needed = max(needed, _measure(label(subtotal["label"]), 7.3, True)
                         + _measure(f"{total:,}", 7.3, True) + pct_width + 6)
        needs.append(max(needed, _measure(label(spec["headings"][j]), 8.4, True)+20,
                         _measure(f'{sum(r["n"] for r in left) if not j else right[0]["n"]:,} '
                                  + label(spec["units"][j]))+4))
        columns.append((name_width, pct_width))
    panels = _arrange(width, needs, [27+len(left)*16, 27+(len(right)+1)*16])
    return panels, (columns, total)


def _pair(spec, p, rows, ax, layout, text, rule):
    left, right = rows
    panels, (columns, total) = layout
    trials, events = sum(r["n"] for r in left), right[0]["n"]
    keys = set(spec["subtotal"]["members"])
    gray, ink, accent = p["grey"], p["ink"], p["focus"]
    if panels[1].y == 0:
        divider = panels[1].x - 5
        ax.plot([divider]*2, [2, panels[0].height-1], color="#BDCBD3", lw=.55)
    limits = []

    def entry(x1, x2, y, name, size, color, anchor="left", bold=False):
        start = {"left": x1, "right": x2, "center": (x1+x2)/2}[anchor]
        t = text(start, y, name, size, color, anchor, bold)
        limits.append((t, x1, x2))

    for j, (data, n) in enumerate(((left, trials), (right, events))):
        panel = panels[j]
        x, top, end = panel.x, panel.y, panel.x + panel.width
        entry(x+1, end-1, top+6, "ab"[j]+"   "+label(spec["headings"][j]), 8.4, ink, bold=True)
        entry(x+1, end-1, top+17, f"{n:,} "+label(spec["units"][j]), 7, gray)
        rule(x+1, end-1, top+24, gray, .7)
        name_width, pct_width = columns[j]
        start, stop = x+name_width, end-pct_width
        for index, r in enumerate(data):
            y = top+33+16*index
            name = r["label"].strip()
            hit = j == 0 or name in keys
            num, den = r["count"], r["n"]
            if j == 0 and spec.get("boundary_before", "").strip() == name:
                ax.plot([x+1, end-1], [y-8, y-8], ls=(0, (2, 1.7)), lw=.85, color=gray)
            col = accent if hit else gray
            entry(x+1, start-2, y, name, 7.4, ink, bold=bool(j and hit))
            if den:
                rule(start, stop, y+5, "#E7EDF1", 2.3)
                if num:
                    rule(start, start+(stop-start)*(num/den), y+5, col, 2.3)
            label_count = f"{num:,}" if j else f"{num:,} / {den:,}"
            entry(start+1, stop-1, y-1.6, label_count, 7, ink, "center")
            entry(stop+1, end-1, y, _percent(num, den), 7.15, col, "right", hit)
    panel = panels[1]
    x, end = panel.x, panel.x+panel.width
    y = panel.y + 33 + len(right)*16
    rule(x+1, end-1, y-8, gray, .7)
    subtotal = label(spec["subtotal"]["label"])
    start = x + _measure(subtotal, 7.3, True) + 3
    entry(x+1, start-1, y, subtotal, 7.3, accent, bold=True)
    stop = end-columns[1][1]
    entry(start, stop, y, f"{total:,}", 7.3, accent, "center", True)
    entry(stop+1, end-1, y, _percent(total, events), 7.15, accent, "right", True)
    return limits


def _interval_ticks(rows):
    from matplotlib.ticker import MaxNLocator
    extent = max(abs(r[k]) for r in rows for k in ("low", "high", "estimate")) or 1
    scale = MaxNLocator(nbins=4, symmetric=True, steps=[1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10])
    ticks = list(scale.tick_values(-extent, extent))
    return ticks if len(ticks) <= 5 else [ticks[0], 0, ticks[-1]]


def _paper_single(spec, p, rows, ax, width, text, rule):
    """Put the quantity on one axis. Detailed row arithmetic belongs in the audit view."""
    from matplotlib.colors import to_rgb
    ci = spec["operator"] == "interval"
    ink, gray, accent, base = (p[k] for k in ("ink", "grey", "focus", "blue"))
    x0 = 57
    x1 = width-12 if ci else width-max(12, max(map(_tail, rows)))
    top, end = 14, 14+16*len(rows)
    if ci:
        unit = label(spec["unit"])
        text(1, 6, label(spec["title"])+" "+unit.removeprefix("Δ "), 8, bold=True)
        text(width-1, 6, label(spec["interval_label"]), 7.5, gray, "right")
    else:
        text(1, 6, label(spec.get("row_label", "Group")), 8, bold=True)
        text(x0, 6, label(spec.get("unit", "Share (%)")), 8, bold=True)
    ticks = _interval_ticks(rows) if ci else [0, 25, 50, 75, 100]

    def pos(v):
        return x0+(x1-x0)*(v-ticks[0])/(ticks[-1]-ticks[0])

    for t in ticks:
        x = pos(t)
        text(x, end+8, f"{t:g}".replace("-", "−"), 7.3, gray, "center")
        ax.vlines(x, end, end+2, color=gray, lw=.6)
        if ci and t == 0:
            ax.vlines(x, top, end, color=gray, lw=.7, ls=(0,(2.5,2)))
        if not ci and t:
            ax.vlines(x, top, end, color="#DDE4EA", lw=.5, zorder=1)
    rule(x0, x1, end, gray, .65)
    if not ci:
        ax.vlines(x0, top, end, color=gray, lw=.65)
    left_labels = []
    bar = [1-(1-c)*.8 for c in to_rgb(accent)]
    for j, row in enumerate(rows):
        y = top + 8 + 16*j
        sub = ci and row.get("subgroup", False)
        left_labels.append(text(1+(7 if sub else 0), y, label(row["label"]), 8,
                                ink, bold=ci and not sub))
        if ci:
            mid = row["estimate"]
            color = accent if mid > 0 else base
            lo, hi = pos(row["low"]), pos(row["high"])
            rule(lo, hi, y, color, 1.3)
            ax.vlines([lo, hi], y-2.4, y+2.4, color=color, lw=.85)
            ax.plot(pos(mid), y, "o", ms=5.4, mec=color if sub else "white",
                    mfc="white" if sub else color, mew=1, zorder=4)
        else:
            num, den = row["count"], row["n"]
            extent = pos(100*num/den)-x0 if den else 0
            if num:
                rule(x0, x0+extent, y, bar, 9)
            note = _endpoint(row, extent)
            if note:
                text(x0+extent+4, y, note, 7.2, gray)
    return left_labels


def _pct(row):
    return 100*row["count"]/row["n"] if row["n"] else 0


def _tick_range(data):
    peak = max(map(_pct, data))
    return next(t for t in (1, 2, 5, 10, 20, 30, 40, 50, 60, 80, 100) if t >= peak)


def _paper_layout(spec, rows, width):
    """Allow for the full label extents and enough room for three ticks per axis."""
    left, right = rows
    axis_names = spec.get("axis_labels")
    if axis_names is not None:
        need(isinstance(axis_names, list) and len(axis_names) == 2, "Supply left and right axis labels")
    group = [i for i, r in enumerate(right) if label(r["label"]) in spec["subtotal"]["members"]]
    brace = len(group) > 1 and group[-1]-group[0]+1 == len(group)
    total = sum(right[i]["count"] for i in group)
    share = _percent(total, right[0]["n"], compact=True) if brace else ""
    left_max, right_max = _tick_range(left), _tick_range(right)
    left_height, right_height = 58, max(58, 16*len(right))
    left_margin = max(23, _measure(f"{left_max}%")+5)
    right_margin = max(_measure(label(r["label"]), 7.2) for r in right)+5
    gap = 0
    lift = 0
    for r in left:
        h = left_height*_pct(r)/left_max
        note = _endpoint(r, h)
        if note and h > left_height - 11:
            lift = 10
        gap = max(gap, _measure(label(r["label"])), _measure(note, 7.1) if note else 0)
    need_left = left_margin + max(48, (gap+1.5)*len(left))
    # If a subtotal bracket reaches the maximum, leave space beyond the longest bar.
    tail = max(12, max(map(_tail, right)))
    if share:
        fraction = max(_pct(right[i]) for i in group) / right_max
        brace_tail = max(_tail(right[i]) for i in group)
        tail = max(tail, brace_tail+_measure(share, 7.3, True)+9-(1-fraction)*50)
    needs = [need_left, right_margin+50+tail]
    for j in range(2):
        needs[j] = max(needs[j], _measure("ab"[j]+"   "+label(spec["headings"][j]), 8.5, True)+3)
        if axis_names:
            needs[j] = max(needs[j], _measure(label(axis_names[j]), 7.5)+3)
    padding = 17+lift+(27 if axis_names else 15)
    panels = _arrange(width, needs, (left_height+padding, right_height+padding))
    return panels, (left_margin, right_margin, lift, group, share)


def _paper_pair(spec, p, rows, ax, layout, text, rule):
    """Two zero-based charts with separate populations, a boundary and one optional bracket."""
    from matplotlib.colors import to_rgb
    left, right = rows
    panels, (left_margin, right_margin, lift, group, share) = layout
    a, b = panels
    ink, gray, accent = (p[k] for k in ("ink", "grey", "focus"))
    bar = [1-(1-c)*.8 for c in to_rgb(accent)]
    faint = [1-(1-c)*.34 for c in to_rgb(gray)]
    axis_names = spec.get("axis_labels")
    pad = 27 if axis_names else 15
    limits = []

    def within(panel, artist):
        limits.append((artist, panel.x, panel.x+panel.width))

    for j, panel in enumerate(panels):
        heading = "ab"[j]+"   "+label(spec["headings"][j])
        within(panel, text(panel.x+1, panel.y+6, heading, 8.5, ink, "left", True))

    top, end = a.y+17+lift, a.y+a.height-pad
    left0, left1 = a.x+left_margin, a.x+a.width
    gap, cap = (left1-left0)/len(left), _tick_range(left)
    labels = [label(r["label"]) for r in left]
    if "boundary_before" in spec:
        bx = left0+gap*labels.index(label(spec["boundary_before"]))
        ax.fill_between([bx, left1], top, end, color="#F0F3F5", lw=0, zorder=0)
        ax.vlines(bx, top, end, color=gray, ls=(0,(2.4,2)), lw=.9)
    for q in (0, .5, 1):
        y = end-q*(end-top)
        within(a, text(left0-4, y, f"{q*cap:g}%", 7, gray, "right"))
        rule(left0-2, left0, y, gray, .6)
    for i, row in enumerate(left):
        x = left0 + (i+.5)*gap
        within(a, text(x, end+8, labels[i], 7, gray, "center"))
        extent = (end-top)*_pct(row)/cap
        if row["count"]:
            ax.vlines(x, end, end-extent, color=bar, lw=min(gap*.62, 30))
        note = _endpoint(row, extent)
        if note:
            within(a, text(x, end-extent-6, note, 7.1, gray, "center"))
    rule(left0, left1, end, gray, .7)
    ax.vlines(left0, top, end, color=gray, lw=.7)

    top, end = b.y+17+lift, b.y+b.height-pad
    step, cap = (end-top)/len(right), _tick_range(right)
    right0, right1 = b.x+right_margin, b.x+b.width-max(12, max(map(_tail, right)))
    span = right1-right0
    if share:
        far = max(_pct(right[i]) for i in group)/cap
        if far:
            brace_tail = max(_tail(right[i]) for i in group)
            span = min(span, (b.width-right_margin-brace_tail-9-_measure(share, 7.3, True))/far)
    rule(right0, right0+span, end, gray, .7)
    ax.vlines(right0, top, end, color=gray, lw=.7)
    for q in (0, .5, 1):
        x = right0+q*span
        ax.vlines(x, end, end+2, color=gray, lw=.6)
        within(b, text(x, end+8, f"{q*cap:g}%", 7, gray, "center"))
    bracket = right0
    for i, row in enumerate(right):
        y = top+(i+.5)*step
        limits.append((text(right0-3, y, label(row["label"]), 7.2, gray, "right"), b.x, right0-2))
        extent = span*_pct(row)/cap
        note = _endpoint(row, extent)
        if row["count"]:
            rule(right0, right0+extent, y, bar if i in group else faint, step*.53)
        edge = right0+extent
        if note:
            within(b, text(edge+3, y, note, 7, gray))
            edge += _measure(note)+3
        if i in group:
            bracket = max(bracket, edge)
    if share:
        x = bracket+5
        ya, yb = top+(group[0]+.2)*step, top+(group[-1]+.8)*step
        ax.plot([x-2.5, x, x, x-2.5], [ya, ya, yb, yb], color=accent, lw=.8)
        within(b, text(x+2, (ya+yb)/2, share, 7.3, accent, "left", True))
    if axis_names:
        for panel, title, centre in zip(panels, axis_names, [(left0+left1)/2, right0+span/2]):
            title = label(title)
            w = _measure(title, 7.5)/2+1
            x = max(panel.x+w, min(centre, panel.x+panel.width-w))
            within(panel, text(x, panel.y+panel.height-pad+20, title, 7.5, ink, "center"))
    return limits


def _render(spec, p, rows, mode):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    view = spec.get("view", "paper")
    need(view in ("paper", "audit"), "Choose paper or audit for view")
    width = number(spec.get("width_pt", 234))
    need(218 <= width <= 540, "Choose 218 to 540 pt or change the composition")
    demo = spec["demo"]
    need(type(demo) is bool, "demo must be boolean")
    if not demo:
        label(spec["source"])
    pair = mode == "rate-pair"
    if pair:
        need(all(isinstance(spec[key], list) and len(spec[key]) == 2 for key in ("headings", "units")),
             "Use two headings and two unit labels")
        layout = (_paper_layout if view == "paper" else _pair_layout)(spec, rows, width)
        panels, _ = layout
        height = panels[1].y+panels[1].height+(12 if demo else 0)
    elif view == "paper":
        height = 29+16*len(rows)+(12 if demo else 0)
    else:
        height = 55 + len(rows)*16
    fig = Figure(figsize=(width/72, height/72), dpi=144)
    canvas = FigureCanvasAgg(fig)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, width), ylim=(height, 0))
    ax.set_axis_off()
    ink, gray, accent, base = (p[k] for k in ("ink", "grey", "focus", "blue"))
    line = "#BDCBD3"

    def text(x, y, val, size=7.6, col=ink, align="left", bold=False):
        return ax.text(x, y, str(val), fontsize=size, fontweight="bold" if bold else "normal",
                       color=col, ha=align, va="center", parse_math=False, clip_on=False)
    def rule(x1, x2, y, color=line, weight=.55):
        ax.plot([x1, x2], [y, y], color=color, lw=weight, solid_capstyle="butt")

    if pair:
        label(spec["title"])
        limits = (_paper_pair if view == "paper" else _pair)(spec,p,rows,ax,layout,text,rule)
        if demo:
            text(1,height-6, "Synthetic example",7,gray)
        return _save(fig, canvas, ax, spec, width, height, [], [], limits=limits)
    if view == "paper":
        label(spec["title"])
        left_labels = _paper_single(spec,p,rows,ax,width,text,rule)
        if demo:
            text(1, height-5.8, "Synthetic example", 7, gray)
        return _save(fig, canvas, ax, spec, width, height, left_labels, [], 57)

    text(2, 6.8, label(spec["title"]), 8.8, bold=True)
    text(width-2, 6.8, "Synthetic example" if demo else label(spec["context"]), 7, gray, "right")
    rule(2, width-2, 15, gray, .75)
    is_ci = mode == "interval"
    col = label(spec.get("row_label", "Group"))
    text(2, 23, col, 7.2, gray, bold=True)
    x0 = max(82, width*.33) if is_ci else max(59, width*.235)
    trailing = 36
    if not is_ci:
        counts = max(_measure(f'{row["count"]:,} / {row["n"]:,}') for row in rows)
        count_column = _percent_space(rows, 7.4)+1
        trailing = max(83, counts+count_column+5)
    x1 = width - trailing
    need(x1-x0 >= 48, "Counts leave no room for the plotting area. Increase width_pt.")
    end_y = 30 + len(rows)*16
    text(width-2, 23, label(spec["unit"]) if is_ci else "Rate", 7.2, gray, "right", True)
    if is_ci:
        text(x0-8, 23, "n", 7.2, gray, "right", True)
        text((x0+x1)/2, 23, label(spec["interval_label"]), 7.2, gray, "center", True)
        ticks = _interval_ticks(rows)
    else:
        text(width-count_column, 23, "Count / n", 7.2, gray, "right", True)
        text((x0+x1)/2, 23, label(spec.get("unit", "Share (%)")), 7.2, gray, "center", True)
        ticks = [0, 50, 100]
    def xpos(v):
        return x0 + (x1-x0)*(v-ticks[0])/(ticks[-1]-ticks[0])
    rule(2, width-2, 30)
    for value in ticks:
        x = xpos(value)
        text(x, end_y+7.3, f"{value:g}".replace("-", "−") + ("" if is_ci else "%"), 7, gray, "center")
        if value == 0 or not is_ci:
            ax.plot([x, x], [30, end_y], ls=(0, (2, 2)), lw=.65, color=gray if value == 0 else line)
    left_labels, right_labels = [], []
    for j, row in enumerate(rows):
        y = 38+16*j
        sub = is_ci and row.get("subgroup", False)
        left_labels.append(text(2+(7 if sub else 0), y, label(row["label"]), 7.6, ink, bold=not sub))
        if is_ci:
            x, lo, hi = (row[k] for k in ("estimate", "low", "high"))
            left_labels.append(text(x0-8, y, row["n"], 7.1, gray, "right"))
            color = accent if x > 0 else base
            left, right = xpos(lo), xpos(hi)
            rule(left, right, y, color, 1.35)
            ax.vlines([left, right], y-2.4, y+2.4, color=color, lw=.85)
            ax.plot(xpos(x), y, "o", ms=4.8, mec=color if sub else "white",
                    mfc="white" if sub else color, mew=.95, zorder=4)
            right_labels.append(text(width-2, y, fmt(x, True), 7.7, color, "right", True))
        else:
            count, n = row["count"], row["n"]
            right_labels.append(text(width-count_column, y, f"{count:,} / {n:,}", 7, gray, "right"))
            if n:
                v = 100 * count / n
                rule(x0, x1, y, "#E6EEF2", 7)
                if count:
                    rule(x0, xpos(v), y, accent, 7)
            text(width-2, y, _percent(count, n), 7.4, accent if n else gray, "right", True)
        if j < len(rows)-1 and not rows[j+1].get("subgroup"):
            rule(2, width-2, y+8, "#D8E1E6", .5)
    rule(x0, x1, end_y, gray)
    text(2, end_y+18.5, label(spec["axis_note"]), 7.1, gray)
    return _save(fig, canvas, ax, spec, width, height, left_labels, right_labels, x0, x1)


def _save(fig, canvas, ax, spec, width, height, left_labels, right_labels, x0=0, x1=0, limits=()):
    demo = spec["demo"]
    canvas.draw()
    for artist, start, stop in limits:
        b = artist.get_window_extent(canvas.get_renderer())
        need(b.x0 >= start*2-.5 and b.x1 <= stop*2+.5,
             f"Label {artist.get_text()!r} exceeds its panel. Shorten it or increase width_pt.")
    boxes = []
    for artist in ax.texts:
        b = artist.get_window_extent(canvas.get_renderer())
        name = artist.get_text()
        if artist in left_labels:
            need(b.x1 <= (x0-3)*2, f"Label reaches the plotting area: {name}. Shorten it or increase width_pt.")
        if artist in right_labels:
            need(b.x0 >= (x1+3)*2, f"Number reaches the plotting area: {name}. Rescale or split the plot.")
        need(b.x0 >= -.5 and b.y0 >= -.5 and b.x1 <= width*2+.5 and b.y1 <= height*2+.5,
             f"Out of bounds: {name}. Shorten the label or increase width_pt.")
        for name2, b2 in boxes:
            need(min(b.x1,b2.x1)-max(b.x0,b2.x0) < .5 or min(b.y1,b2.y1)-max(b.y0,b2.y0) < 2,
                 f"Overlapping labels {name!r} and {name2!r}. Shorten labels or increase width_pt.")
        boxes.append((name, b))
    out = io.BytesIO()
    provenance = ("Synthetic example. " if demo else "") + label(spec["context"])
    if "source" in spec:
        provenance += ". " + label(spec["source"])
    fig.savefig(out, format="svg", dpi=144, facecolor="white",
                metadata={"Date":None, "Title":spec["title"], "Description":provenance})
    raw = out.getvalue()
    # Matplotlib emits title and description in metadata. Supply an accessible root as well.
    from xml.sax.saxutils import escape
    start = raw.index(b">", raw.index(b"<svg ")) + 1
    alt = f"<title>{escape(spec['title'])}</title><desc>{escape(provenance)}</desc>"
    return raw[:start] + alt.encode("utf8") + raw[start:]


def plot(spec, theme="pine"):
    mode = label(spec["operator"])
    options = {"interval": intervals, "rate": rate_rows, "rate-pair": pair_rows}
    need(mode in options, "Choose interval, rate or rate-pair for style plot")
    p = palette(theme)
    rows = options[mode](spec)
    try:
        import matplotlib as mpl
    except ImportError as exc:
        raise ImportError("Only style plot needs Matplotlib. Install matplotlib>=3.6.") from exc
    # Keep rendering offline and isolate project-wide rcParams.
    with mpl.rc_context({"svg.fonttype":"none", "svg.hashsalt":"paper-figures",
                         "font.family":"sans-serif","font.sans-serif":["Arial","DejaVu Sans"],
                         "text.usetex": False, "savefig.bbox":None, "axes.unicode_minus":True}):
        return _render(spec,p,rows,mode)
