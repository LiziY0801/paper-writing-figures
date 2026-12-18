"""A concrete zero-shot CLIP example with synthetic projected vectors."""
import math

if __package__:
    from .svg_core import (Canvas, element, need, strings, blend, on_color,
                           INK, GREY, BLUE, TEAL, PALE, GREEN, RUST, WHITE, LINE)
else:
    from svg_core import (Canvas, element, need, strings, blend, on_color,
                          INK, GREY, BLUE, TEAL, PALE, GREEN, RUST, WHITE, LINE)


def scene(c):
    """Draw the illustrative input as native editable paths, without an external image."""
    c.group("sailboat")

    def fill(path, color):
        element(c.g, "path", d=path, fill=color)

    c.rect(6, 29, 170, 86, "#E3EFF4")
    c.dot(142, 47, 12, "#EEC284")
    fill("M6 78L6 56L27 63L50 54L83 70L117 59L144 68L176 54V85H6Z", "#BECECF")
    fill("M6 60L53 72L83 71L134 71L176 64V88H6Z", "#849FA0")
    fill("M6 66L59 78L115 77L176 71V87H6Z", "#486C74")
    c.rect(6, 81, 170, 34, "#77A1B3")
    fill("M6 88Q36 84 78 90T176 86V115H6Z", "#54869F")
    fill("M6 104Q45 97 88 103T176 98V115H6Z", "#37657D")
    for x, y, end in ((9, 86, 27), (28, 92, 39), (16, 103, 33), (48, 106, 91),
                      (118, 107, 135), (146, 111, 166), (124, 90, 155), (159, 84, 173),
                      (140, 95, 166), (56, 111, 74), (13, 112, 27)):
        c.line(x, y, end, y, "#BFDEE6", 1.15)
    for x, y in ((21, 47), (40, 41), (50, 52)):
        c.path(f"M{x} {y}q3 -2 6 1q2 -3 6 -2", BLUE, 1.45)
    c.line(92, 33, 92, 94, INK, 1.85)
    fill("M93 33H110L93 40Z", "#C86741")
    fill("M89 39Q77 65 47 85H89Z", WHITE)
    fill("M96 42Q117 60 133 84H96Z", "#FFF4DB")
    fill("M96 44L108 77H128L133 84H96Z", "#CF7F49")
    fill("M38 90H139L125 98Q87 102 58 98Z", "#163C51")
    c.path("M38 90H139M66 89L72 85H105L110 89M45 100Q68 102 93 100T134 100", WHITE, 1.6)


def _normalize(v):
    need(isinstance(v, list) and len(v) == 8 and
         all(type(t) in (int, float) and math.isfinite(t) for t in v),
         "Use eight finite components per embedding")
    # Scale first so very small and very large components give the same cosine.
    scale = max(map(abs, v))
    need(scale > 0, "Expected a nonzero embedding of finite length")
    scaled = [x / scale for x in v]
    norm = math.hypot(*scaled)
    return [x / norm for x in scaled]


def _component(v):
    # Only print components that fit at 7 pt without rounding. Preserve exact inputs
    # in the SVG metadata even if the entire grid switches to sign-and-shade mode.
    return str(int(v) if v == int(v) else v).replace("-", "−")


def _features(c, vector, y, scale, exact, active=False):
    for i, v in enumerate(vector):
        x = 328 + 34*i
        fill = blend(RUST if v < 0 else BLUE, .08 + .77*(abs(v)/scale))
        c.rect(x, y-14, 32, 28, fill)
        value = _component(v) if exact else ("+" if v > 0 else "−" if v < 0 else "0")
        c.text(x+16, y, value, 14 if len(value) > 2 else 16, on_color(fill), "middle")
        c.g[-1].set("data-component", repr(v))
    if active:
        element(c.g, "rect", x=325.5, y=y-16.5, width=275, height=33, fill="none",
                stroke=TEAL, stroke_width=2)


def _join(c, signed):
    """The image reaches one row-wise cosine operator, shared by all prompts."""
    c.group("comparison")
    c.path("M603 73H648V119", BLUE, 2)
    element(c.g, "polygon", points="648,127 643.5,118 652.5,118", fill=BLUE)
    c.rect(625, 129, 46, 100, PALE, BLUE, 3)
    for y in (162.5, 195.5):
        c.line(625, y, 671, y, LINE, 1)
    # Both factors are shown at the point where the shared image and rows meet.
    c.text(688, 65, "cos(x, t)", 20, INK, font="Georgia, serif")
    c.text(789, 65, "=", 19, GREY, "middle")
    c.text(875, 44, "x · t", 20, INK, "middle", font="Georgia, serif")
    c.line(812, 60, 938, 60, GREY, 1.4)
    c.text(875, 74, "‖x‖ × ‖t‖", 18, INK, "middle")
    base, span = (792, 93) if signed else (699, 186)
    for v in ((-1, 0, 1) if signed else (0, .5, 1)):
        x = base + span*v
        c.text(x, 112, f"{v:g}".replace("-", "−"), 14, GREY, "middle")
        c.line(x, 126, x, 228, LINE if v else GREY, 1.1, bool(v))
    return base, span


def _projection(c, vec, y, scale):
    """Zero is the baseline. Direction encodes sign even in monochrome."""
    c.line(340, y, 562, y, LINE, 1.2)
    for i, value in enumerate(vec):
        x = 345 + 27*i
        h = 15.5*(abs(value)/scale)
        if value == 0:
            c.dot(x+8.5, y, 2, WHITE, GREY)
        else:
            c.rect(x, y-h if value > 0 else y, 17, h,
                   blend(BLUE, .85) if value > 0 else blend(RUST, .72))
        c.g[-1].set("data-component", repr(value))


def _prompts(d, labels):
    need(not any(v.lower().startswith("a photo of ") for v in labels),
         "Use class names in classes. Put full prompt strings in prompts.")
    if "prompts" in d:
        texts = strings(d["prompts"], 3)
        need(len(set(texts)) == 3, "Provide a distinct prompt for each class")
        return texts
    return ["A photo of a " + name + "." for name in labels]


def _paper(d, labels, prompts, scores, winner, scale):
    """Compare the same image against the three texts. Prediction is not correctness."""
    c = Canvas(d, 224, heading=False)
    c.group("labels")
    c.text(6, 13, "Image", 17, bold=True)
    c.text(6, 110, "Class prompts", 16, bold=True)
    c.text(340, 13, "Projected features", 17, bold=True)
    c.text(573, 48, "+", 16, BLUE, "middle")
    c.text(573, 74, "−", 16, RUST, "middle")
    c.text(966, 13, "Synthetic example", 15.5, GREY, "end")
    scene(c)
    c.g.set("transform", "translate(0 -2) scale(1 .845)")
    # Compensate only the sun for the shorter paper crop.
    c.g.find("circle").set("transform", "translate(0 -8.62) scale(1 1.1834)")
    for key, mid, half in (("image", 61, 36), ("text", 170, 52)):
        c.group(key + "-encoder")
        element(c.g, "polygon",
                points=f"207,{mid-half} 306,{mid-half+11} 306,{mid+half-11} 207,{mid+half}",
                fill=PALE, stroke=BLUE, stroke_width=1.5, stroke_linejoin="round")
        c.text(255, mid-10, key.title(), 16, INK, "middle", True)
        c.text(255, mid+10, "encoder", 16, GREY, "middle")
    c.group("image-features")
    c.arrow(180,61,203)
    c.arrow(310,61,334)
    _projection(c, d["image"],61,scale)
    c.group("comparison")
    c.path("M567 61H614V107",GREY,1.7)
    element(c.g,"polygon",points="610,105 618,105 614,113",fill=GREY)
    c.rect(590,116,48,106,PALE,BLUE,4)
    c.text(614,169,"cos",17,INK,"middle",True)
    # Keep the predicted class separate from the chart axis. No correctness mark.
    c.group("prediction")
    c.note(682, 54, "Top match", 16, GREY)
    c.note(783, 54, labels[winner], 20, TEAL, bold=True, width=178)
    c.group("scale")
    c.text(682, 13, "Cosine similarity", 17, bold=True)
    signed = min(scores) < 0
    base, span = (789, 107) if signed else (682, 214)
    for z in ((-1,0,1) if signed else (0,.5,1)):
        x = base + span*z
        c.text(x, 99, f"{z:g}".replace("-","−"), 15.5,GREY,"middle")
        c.line(x,114,x,220,LINE if z else GREY,1.15,bool(z))
    for j, (prompt, vec, score) in enumerate(zip(prompts, d["texts"], scores)):
        y = 131 + 39*j
        c.group(f"prompt-{j+1}")
        c.note(6,y,prompt,16,INK,width=179)
        c.arrow(180,y,203)
        c.arrow(310,y,334)
        _projection(c,vec,y,scale)
        c.arrow(566,y,586)
        c.arrow(642,y,670)
        c.group(f"similarity-{j+1}")
        c.rect(min(base,base+span*score),y-9,abs(span*score),18,
               TEAL if j==winner else blend(BLUE,.43))
        c.g[-1].set("data-cosine",repr(score))
        if j == winner:
            c.text(966,y,_score(score),16,TEAL,"end",True)
    return c


def _score(score):
    if 0 < abs(score) < .0005:
        return f"{score:.1e}".replace("-", "−")
    return f"{score:.3f}".replace("-","−") if score else "0.000"


def clip(d):
    need(d["demo"] is True, "This diagram uses an illustrative image and projections")
    labels = strings(d["classes"], 3)
    need(len(set(labels)) == 3, "Provide three distinct class names")
    prompts = _prompts(d, labels)
    image = _normalize(d["image"])
    need(isinstance(d["texts"], list) and len(d["texts"]) == 3, "One vector per prompt")
    texts = [_normalize(v) for v in d["texts"]]
    scores = [math.fsum(u*v for u, v in zip(t, image)) for t in texts]
    winner = scores.index(max(scores))
    need(sum(round(s, 3) == round(max(scores), 3) for s in scores) == 1,
         "Make the winning similarity unambiguous at three decimals")
    components = [v for vec in (d["image"], *d["texts"]) for v in vec]
    scale = max(map(abs, components))
    if d.get("view") == "focus":
        if __package__:
            from .focus import clip_rows
        else:
            from focus import clip_rows
        return clip_rows(d, labels, prompts, scores, winner, scale, _score)
    exact = all(len(_component(v)) <= 3 for v in components)
    if d.get("view", "paper") == "paper":
        return _paper(d, labels, prompts, scores, winner, scale)
    c = Canvas(d, 236, heading=False)
    c.group("labels")
    for x, s in ((6, "Input image"), (180, "CLIP encoders"), (328, "Projected features"),
                 (675, "Cosine similarity")):
        c.text(x, 13, s, 18, INK, bold=True)
    c.text(599, 13, "8 dimensions" if exact else "Signs only", 14, GREY, "end")
    c.text(966, 13, "Synthetic example", 14, GREY, "end")
    c.text(6, 128, "Class prompts", 16, INK, bold=True)
    c.text(328, 41, "Image vector  x", 15, BLUE, bold=True)
    c.text(328, 113, "Text vectors  t", 15, TEAL, bold=True)
    scene(c)
    for key, y, h, color, fill in (("image", 73, 36, BLUE, PALE),
                                   ("text", 179, 51, TEAL, GREEN)):
        c.group(key+"-encoder")
        element(c.g, "polygon", points=f"199,{y-h} 302,{y-h+12} 302,{y+h-12} 199,{y+h}",
                fill=fill, stroke=color, stroke_width=1.5, stroke_linejoin="round")
        c.text(250, y-10, key.title(), 17, color, "middle", True)
        c.text(250, y+10, "encoder", 16, color, "middle")
    c.group("image-features")
    c.arrow(179, 73, 196, BLUE)
    c.arrow(305, 73, 324, BLUE)
    _features(c, d["image"], 73, scale, exact)
    base, span = _join(c, min(scores) < 0)
    for j, (prompt, vec, score) in enumerate(zip(prompts, d["texts"], scores)):
        y, active = 146 + 33*j, j == winner
        link = TEAL if active else GREY
        c.group(f"prompt-{j+1}")
        c.note(6, y, prompt, 16, TEAL if active else INK,
               bold=active, width=169)
        c.arrow(178, y, 196, link)
        c.arrow(305, y, 324, link)
        _features(c, vec, y, scale, exact, active)
        c.arrow(604, y, 622, link)
        c.text(648, y, "cos", 16, link, "middle", active)
        c.arrow(674, y, 694, link)
        c.group(f"similarity-{j+1}")
        c.rect(min(base, base+span*score), y-9, abs(span*score), 18,
               TEAL if active else blend(BLUE, .55))
        c.text(961,y,_score(score),16,link,"end",active)
    c.group("prediction")
    c.note(688, 90, "Top match", 14, GREY)
    c.note(766, 90, labels[winner], 15, TEAL, bold=True, width=84)
    return c
