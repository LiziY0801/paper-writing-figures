"""Shared semantic colors. Artwork, such as the boat scene, keeps its own colors."""
if __package__:
    from . import svg_core as core
else:
    import svg_core as core

# Ink, secondary text, reference, highlighted result, contrast case, negative feature.
THEMES = {
    "pine":    ("#192934", "#465A69", "#426888", "#00685F", "#8C365C", "#9D5033"),
    "navy":    ("#172837", "#465665", "#30587C", "#A14C1B", "#664475", "#9D5033"),
    "plum":    ("#272233", "#574F61", "#5E5582", "#006859", "#923E65", "#994465"),
    "violet":  ("#222639", "#4C566C", "#3B617D", "#65529D", "#00685B", "#A4512C"),
    "graphite":("#1C252C", "#444E55", "#4A555D", "#1F5D80", "#36383D", "#785642"),
}
ROLES = ("ink", "grey", "blue", "focus", "contrast", "negative")


def palette(name):
    core.need(isinstance(name, str) and name in THEMES,
              "Unknown palette. Choose " + ", ".join(THEMES))
    return dict(zip(ROLES, THEMES[name]))


def apply_palette(root, name):
    p = palette(name)
    base = {
        "ink":   (core.INK, "#171F2A", "#26272B", "#18232C", "#192934", "#1C2730"),
        "grey":  (core.GREY, "#404D5D", "#525259", "#465563", "#465A69", "#415569"),
        "blue":  (core.BLUE, "#426888", "#436785"),
        "focus": (core.TEAL, "#005F56", "#006258", "#00655D", "#006761", "#00685F"),
        "contrast": ("#8C365C", "#83375C", "#784061", "#873E68", "#853A59"),
        "negative": (core.RUST,),
    }
    lookup = {old: p[k] for k, shades in base.items() for old in shades}
    for key, level, shades in [
        ("focus", .11, [core.GREEN, "#E0F4ED", "#E1F2ED", "#E7F2EF", "#DFEFEA"]),
        ("focus", .32, ["#B7D6CE", "#A3D5CA", "#8BBFB4"]),
        ("blue", .13, [core.PALE, "#E6EFF5", "#E4EDF4", "#E4EDF2"]),
        ("blue", .46, [core.LINE, "#AFC1CB", "#9FADB9", "#ACBEC9", "#B9C9D1"]),
        ("contrast", .10, ["#F8E9EF", "#F9E9F1", "#F5EAF1"]),
        ("negative", .11, [core.WARM]),
    ]:
        lookup.update({v: str(core.blend(p[key], level)) for v in shades})

    def resolve(value):
        if isinstance(value, core._Ramp):
            return str(core.blend(resolve(value.endpoint), value.factor))
        if isinstance(value, core._OnColor):
            bg = resolve(value.background)
            if core.contrast(p["ink"], bg) >= 4.5:
                return p["ink"]
            return str(core.on_color(bg))
        return lookup.get(value.upper(), value)

    for node in root.iter():
        for key in ("fill", "stroke"):
            if key in node.attrib:
                node.set(key, resolve(node.get(key)))
    root.set("data-palette", name)
