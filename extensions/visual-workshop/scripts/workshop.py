"""Visual Workshop. Build local review proofs from a compact, validated brief."""
import argparse
import base64
from binascii import crc32
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re
from string import Template
import unicodedata
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
FONTS = {"serif": "Georgia, 'Times New Roman', serif", "sans": "Arial, sans-serif"}
LIMITS = {"brand": 20, "audience": 100, "purpose": 200, "avoid": 200,
          "review": 180, "headline": 48, "edition": 34, "action": 32}
CHOICES = {"rights": ("fictional", "approved"), "type": tuple(FONTS),
           "motif": ("tide", "bloom", "ridge")}
COLORS = ("paper", "ink", "accent")
SVG = "http://www.w3.org/2000/svg"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def luminance(color):
    rgb = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb]
    return sum(a * b for a, b in zip(linear, (.2126, .7152, .0722)))


def contrast(a, b):
    lo, hi = sorted(map(luminance, (a, b)))
    return (hi + .05) / (lo + .05)


def read_object(path):
    require(path.is_file(), "expected a regular JSON file")
    with path.open("rb") as f:
        raw = f.read(16385)
    require(len(raw) <= 16384, "brief exceeds 16 KiB")
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(isinstance(data, dict), "expected a JSON object")
    return data


def brief(path):
    data = read_object(path)
    keys = set(LIMITS) | set(CHOICES) | set(COLORS)
    require(set(data) == keys, "check missing or unknown fields against templates")
    for key, value in data.items():
        require(isinstance(value, str) and value and value == " ".join(value.split())
                and value.isprintable(), f"{key} needs clean single-line text")
        if key in LIMITS:
            require(len(value) <= LIMITS[key], f"shorten {key} to {LIMITS[key]} characters")
        elif key in CHOICES:
            require(value in CHOICES[key], f"choose {key} from {CHOICES[key]}")
        else:
            require(re.fullmatch("#[0-9a-fA-F]{6}", value), f"{key} needs #RRGGBB")
    text_ratio = contrast(data["paper"], data["ink"])
    art_ratio = contrast(data["paper"], data["accent"])
    require(text_ratio >= 4.5, "ink on paper needs 4.5:1 for text")
    require(art_ratio >= 3, "accent on paper needs 3:1 for graphics")
    return data, {"text": round(text_ratio, 3), "graphic": round(art_ratio, 3)}


def em_width(s):
    # Conservative estimate for short Latin display lines. Inspect substituted fonts.
    def measure(c):
        if unicodedata.east_asian_width(c) in ("W", "F"):
            return 1.1
        if c in "WMwm@%&":
            return 1.05
        if c in " ilI.,':!/|":
            return .4
        if c.isascii():
            return .84 if c.isupper() else .66
        return 1.05
    return sum(map(measure, s))


def fit(value, width, maximum, minimum, rows=1):
    for size in range(maximum, minimum - 1, -1):
        lines = [""]
        for word in value.split():
            line = (lines[-1] + " " + word).strip()
            if em_width(line) * size <= width:
                lines[-1] = line
            else:
                lines.append(word)
        if len(lines) <= rows and all(0 < em_width(s) * size <= width for s in lines):
            return size, lines
    raise ValueError("copy cannot fit safely at minimum type size, shorten the longest line")


def text(value, x, y, size, fill, face="sans", weight=700, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-family="{FONTS[face]}" '
            f'font-weight="{weight}" text-anchor="{anchor}" fill="{fill}">'
            f'{escape(value)}</text>')


def stamp(motif, color, x, y, side):
    """Three silhouettes in a common 100-unit square."""
    if motif == "tide":
        art = '<path d="M15 43 A35 35 0 0 1 85 43Z"/>'
        art += "".join(
            f'<path d="M6 {h} Q28 {h-10} 50 {h} T94 {h} v9 Q72 {h+19} 50 {h+9} T6 {h+9}Z"/>'
            for h in (54, 69, 84))
    elif motif == "bloom":
        art = "".join(
            f'<path transform="rotate({a} 50 50)" d="M50 39 Q24 11 50 3 Q68 16 50 39Z"/>'
            for a in range(0, 360, 45))
        art += '<circle cx="50" cy="50" r="6"/>'
    else:
        art = '<circle cx="76" cy="20" r="11"/>'
        art += "".join(f'<path d="M4 {h+30} L39 {h} L59 {h+17} L79 {h+3} L96 {h+18} '
                       f'v12 L79 {h+15} L59 {h+29} L39 {h+12} L4 {h+42}Z"/>'
                       for h in (16, 35, 54))
    return f'<g transform="translate({x} {y}) scale({side/100:g})" fill="{color}">{art}</g>'


def svg(w, h, title, desc, paper, content):
    body = (f'<svg xmlns="{SVG}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="title desc">\n<title id="title">{escape(title)}</title>'
            f'\n<desc id="desc">{escape(desc)}</desc>\n'
            f'<rect width="{w}" height="{h}" fill="{paper}"/>\n{content}\n</svg>\n')
    # Only parse our own generated XML. Never load external SVGs.
    root = ET.fromstring(body)
    allowed = {"svg", "title", "desc", "rect", "g", "path", "circle", "text", "line"}
    attrs = {"viewBox", "width", "height", "role", "aria-labelledby", "id", "x", "y",
             "fill", "transform", "d", "cx", "cy", "r", "font-size", "font-family",
             "font-weight", "text-anchor", "x1", "x2", "y1", "y2", "stroke", "stroke-width"}
    for node in root.iter():
        require(node.tag in {f"{{{SVG}}}{t}" for t in allowed} and set(node.attrib) <= attrs,
                "unexpected SVG element or attribute")
        for k in ("fill", "stroke"):
            if k in node.attrib:
                require(re.fullmatch("#[0-9a-fA-F]{6}", node.attrib[k]), "unsafe paint")
    require(root[0].text == title and root[1].text == desc, "missing SVG description")
    return body


def rule(x1, x2, y, color):
    return f'<line x1="{x1}" x2="{x2}" y1="{y}" y2="{y}" stroke="{color}" stroke-width="2"/>'


def identity(b):
    brand, face, mark = b["brand"], b["type"], b["motif"]
    ink, paper, accent = b["ink"], b["paper"], b["accent"]
    size, _ = fit(brand, 885, 146, 48)
    label = f"{brand} / {mark} symbol"
    files = {}
    for name, bg, fg, shape in (("logo", paper, ink, accent), ("reverse", ink, paper, paper)):
        files[name] = svg(1200, 300, brand, label, bg, stamp(mark, shape, 35, 45, 210) +
                          text(brand, 275, 150 + size//3, size, fg, face))
    for name, color in (("mark", accent), ("mono", ink)):
        files[name] = svg(512, 512, brand, label, paper, stamp(mark, color, 26, 26, 460))
    return files


def proof(b):
    """A neutral typographic baseline, explicitly labelled on the board."""
    ink = "#303743"
    copy = ""
    for field, y, cap in (("brand", 135, 42), ("edition", 207, 26),
                          ("headline", 345, 64), ("action", 494, 32)):
        size, _ = fit(b[field], 1080, cap, 20)
        copy += text(b[field], 600, y, size, ink, anchor="middle", weight=400)
    return svg(1200, 630, b["headline"], b["brand"] + " / " + b["action"], "#F1F2F4", copy)


def poster(b, shape):
    wide = shape == "banner"
    w, h = {"banner": (1200, 630), "square": (1080, 1080), "portrait": (1080, 1350)}[shape]
    ink, paper, accent = b["ink"], b["paper"], b["accent"]
    face, brand, mark = b["type"], b["brand"], b["motif"]
    margin = 60
    head, lines = fit(b["headline"], 570 if wide else 960, 106 if wide else 122, 52, 3 if wide else 2)
    if wide and len(lines) == 3:
        head = min(head, 96)
    brand_size, _ = fit(brand, 430, 44, 25)
    meta_size, _ = fit(b["edition"], 438, 25, 18)
    action_size, _ = fit(b["action"], 545, 32, 21)
    artwork = stamp(mark, accent, 58, 48, 52)
    artwork += text(brand, 128, 89, brand_size, ink, face)
    artwork += text(b["edition"], w-margin, 85, meta_size, ink, weight=400, anchor="end")
    artwork += rule(margin, w-margin, 130, ink)
    if wide:
        x, y, side = 682, 148, 430
        center = 326
    else:
        side = h - 630
        x, y, center = (w-side)//2, 162, h-276
    artwork += stamp(mark, accent, x, y, side)
    line_step = round(head*1.18)
    top = center - (len(lines)-1)*line_step//2 + head//3
    for i, line in enumerate(lines):
        artwork += text(line, margin, top + i*line_step, head, ink, face)
    artwork += rule(margin, 610 if wide else w-margin, h-117, ink)
    artwork += text(b["action"], margin, h-61, action_size, ink)
    desc = f'{brand}. {b["edition"]}. {b["action"]}. {mark.title()} illustration.'
    return svg(w, h, b["headline"], desc, paper, artwork), {
        "width": w, "height": h, "headline_px": head, "lines": lines,
        "brand_px": brand_size, "edition_px": meta_size, "action_px": action_size}


def image_uri(mime, raw):
    return f"data:image/{mime};base64," + base64.b64encode(raw).decode("ascii")


def screenshot(path):
    require(path.is_file(), "expected a regular PNG file")
    with path.open("rb") as f:
        raw = f.read(5_242_881)
    require(len(raw) <= 5_242_880, "PNG exceeds 5 MiB")
    require(raw.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
            and raw.endswith(b"\x00\x00\x00\x00IEND\xaeB\x60\x82"), "expected a PNG signature and IEND trailer")
    width = int.from_bytes(raw[16:20], "big")
    height = int.from_bytes(raw[20:24], "big")
    require(0 < width <= 8192 and 0 < height <= 8192 and width*height <= 16_000_000,
            "PNG dimensions exceed limits")
    # Keep only pixel data and palette/transparency. Reject corrupt chunk
    # boundaries, checksums and animated images before embedding the file.
    clean = bytearray(raw[:8])
    offset = 8
    seen_data = False
    while offset < len(raw):
        size = int.from_bytes(raw[offset:offset+4], "big")
        end = offset + 12 + size
        kind = raw[offset+4:offset+8]
        require(end <= len(raw) and crc32(raw[offset+4:end-4]) ==
                int.from_bytes(raw[end-4:end], "big"), "invalid PNG chunk")
        require(kind != b"acTL" and (kind != b"IHDR" or offset == 8)
                and (kind != b"IEND" or end == len(raw)), "expected one static PNG")
        if kind in (b"IHDR", b"PLTE", b"IDAT", b"tRNS", b"IEND"):
            clean.extend(raw[offset:end])
        else:
            require(kind[:1].islower(), "unrecognized critical PNG chunk")
        seen_data |= kind == b"IDAT" and size > 0
        offset = end
    require(seen_data and kind == b"IEND", "incomplete PNG")
    return image_uri("png", clean)


def board(b, ratios, files, pair):
    template = Template((ROOT / "assets/board.html").read_text("utf-8"))
    fields = {k: escape(v) for k, v in b.items()}
    for name, body in files.items():
        fields[name + "_uri"] = image_uri("svg+xml", body.encode())
    fields["registry_review"] = ""
    if pair:
        fields["registry_review"] = (
            '<section><h2>Reusable interface check</h2>'
            '<p>Which defaults work across installations? Keep instance names, counts, order '
            'and capabilities in configuration. Test empty, one and many resources at phone '
            'and desktop widths. Add, remove and reorder duplicate or long names by stable ID. '
            'Check keyboard focus and visible, accessible reasons for unavailable controls. '
            'Record any behavior the screenshots cannot establish as unverified.</p></section>'
        )
        before, after, old, new = pair
        require(all(v.strip() and v.isprintable() and len(v) <= 240 for v in (old, new)),
                "describe each screenshot in 1 to 240 printable characters")
        fields.update(left=screenshot(Path(before)), right=screenshot(Path(after)),
                      old=escape(old), new=escape(new), source="Supplied PNG comparison",
                      left_label="Before", right_label="After")
    else:
        copy = " · ".join(fields[k] for k in ("brand", "edition", "headline", "action"))
        fields.update(left=fields["baseline_uri"], right=fields["banner_uri"],
                      old=copy, new=copy + " · " + fields["motif"] + " illustration",
                      source="Generated comparison · same copy in both layouts",
                      left_label="Before / plain type study", right_label="After / proposed banner")
    return template.substitute(fields, text_ratio=ratios["text"], art_ratio=ratios["graphic"])


def direction(b):
    # No free-form inputs or customer identifiers in the optional handoff.
    subject = {"tide": "a cut paper sun above long rolling bands of water",
               "ridge": "folded mountain paths below a small sun",
               "bloom": "radial petals made from folded paper"}[b["motif"]]
    return (f"Optional art direction for an original background study\n\n"
            f"Compose {subject} in {b['accent']} on {b['paper']}. "
            "Use tactile print grain and clear silhouettes. Landscape 1200 by 630. "
            "Keep the left 55 percent and top 22 percent clear for live type. "
            "For a portrait crop, center the artwork in the upper middle third. "
            "Omit lettering, signatures, logos, watermarks, people and identifiable products.\n\n"
            "Review the brief's exclusions locally. Obtain permission for the provider, "
            "data and cost before any submission. Only send permitted art direction. "
            "Inspect rights, crop and contrast before placing approved text separately.\n")


JOURNEY_CHECKS = {
    "Steps": "Count deliberate actions from entry through return. Meet each proposed budget without skipping confirmation.",
    "Context": "Keep selection, query, draft and return anchor across all transitions. Zero unintended resets.",
    "Identity": "Reorder two identically named rows. Zero actions on the wrong ID.",
    "Keyboard": "Complete and reverse the path with no pointer. No traps. Return focus to the source.",
    "Touch": "Complete without hover. Check all action targets at 44 × 44 CSS pixels or larger.",
    "Reflow": "Resize 320 → 768 → 1280 → 320 mid-task. No overflow, draft loss or repeated submission.",
    "Empty": "Offer at least one valid next step and a way back. No phantom selections.",
    "Error / retry": "Fail once, retry once. At most one committed change and one success announcement.",
    "Stale": "Change the source revision before confirmation. Zero silent overwrites.",
    "Resume": "Interrupt at the decision. Resume on the same ID after checking freshness.",
    "Cancel / undo": "Cancel commits zero changes. Undo restores the recorded prior state exactly once.",
}


MENU_CHECKS = {
    "Priority": "Rank by use. Put frequent safe actions first with concise verbs. No redundant or orphan separators.",
    "Scope": "Separate app and selection commands. Preserve the invoked ID through refresh or disable the action.",
    "Status": "Separate status from commands. Checks reflect confirmed toggles. Explain every disabled capability.",
    "Dismissal": "Escape and outside click only dismiss. Stop names the job. Exit names the app and effect on work.",
    "Settings": "Keep one settings entry. Three invocations focus the same window. No duplicate preference panels.",
    "Mouse / keyboard": "Compare right-click and keyboard invocation. Test arrows, Enter, Escape, accessible names and focus return.",
    "Scaling": "Check zoom, enlarged text, high contrast and screen edges at 100%, 150% and 200%. Zero clipped actions.",
    "Recovery": "Block repeats pending acknowledgement. Refresh unknown outcomes. Reopen three times after rejection with identical state.",
}


def journey(args):
    data = read_object(args.brief)
    surface = data.pop("surface", "general")
    require(surface in ("general", "windows-menu"), "unknown journey surface")
    menu = surface == "windows-menu"
    paths = ("mouse", "keyboard") if menu else ("desktop", "mobile")
    targets = JOURNEY_CHECKS.copy()
    if menu:
        for key in ("Touch", "Reflow", "Keyboard", "Identity"):
            del targets[key]
        targets.update(MENU_CHECKS)
    require(set(data) == {"goal", "baseline", "source", *paths, "frames", "exceptions", "impact"}
            and data["source"] in ("synthetic", "review"), "check journey fields or source")

    def clean(value):
        require(isinstance(value, str) and value.strip() and value.isprintable() and len(value) <= 320,
                "use 1 to 320 printable characters per journey label")
        return escape(value)

    frames = data["frames"]
    require(isinstance(frames, list) and 2 <= len(frames) <= 10, "provide 2 to 10 screens")
    captures = {}
    for number, path in args.capture:
        index = int(number)
        require(data["source"] == "review" and 1 <= index <= len(frames) and index not in captures,
                "use a unique one-based review frame for each capture")
        captures[index] = screenshot(Path(path))

    routes, panels, exceptions, checks = [], [], [], []
    counts = {}
    for device in paths:
        route = data[device]
        require(isinstance(route, dict) and set(route) == {"before", "after"}, "supply both paths")
        counts[device] = {}
        for phase, label in (("before", "Before"), ("after", "Conceptual after")):
            steps = route[phase]
            require(isinstance(steps, list) and 1 <= len(steps) <= 32, "provide 1 to 32 actions per path")
            counts[device][phase] = len(steps)
            path = " → ".join(map(clean, steps))
            routes.append(f'<div class="{phase}"><b>{device.title()} · {label} · {len(steps)} actions</b>'
                          f'<p>{path}</p></div>')

    for i, frame in enumerate(frames, 1):
        require(isinstance(frame, dict) and set(frame) == {"screen", "before", "after", "state", "action"},
                "each frame needs a screen, before, after, action and state")
        title, before, after, state = (clean(frame[k]) for k in ("screen", "before", "after", "state"))
        evidence = "Synthetic before" if data["source"] == "synthetic" else "Before · no capture"
        image = ""
        if i in captures:
            evidence = "Before · supplied capture"
            image = f'<img src="{captures[i]}" alt="{before}">'
        panels.append(f'<section><h3>{i:02} / {title}</h3><div class="pair">'
                      f'<div class="before"><b>{evidence}</b>{image}<p>{before}</p></div>'
                      f'<div class="after"><b>Conceptual after</b><p>{after}</p>'
                      f'<span class="action">{clean(frame["action"])}</span></div></div>'
                      f'<p class="state">Carry forward · {state}</p></section>')

    states = ("empty", "error", "stale", "resume", "cancel", "undo")
    require(isinstance(data["exceptions"], dict) and set(data["exceptions"]) == set(states),
            "cover empty, error, stale, resume, cancel and undo")
    for state in states:
        exceptions.append(f'<div><b>{state.title()}</b><p>{clean(data["exceptions"][state])}</p></div>')
    for name, threshold in targets.items():
        checks.append(f'<li><strong>{name}</strong><span>{threshold}</span><em>Unverified</em></li>')
    impact = data["impact"]
    choices = ("keep", "split", "add", "merge", "remove", "restructure")
    dimensions = ("User benefit", "Navigation and context", "State ownership", "Build and upkeep",
                  "Migration and rollback", "Accessibility", "Compatibility")
    narrative = ("users", "boundaries", "reason", "plan", "sequence", "rollback", "acceptance")
    require(isinstance(impact, dict) and set(impact) == set(narrative) | {"choice", "options"}
            and impact["choice"] in choices and isinstance(impact["options"], dict)
            and set(impact["options"]) == set(choices), "supply a complete impact analysis and decision")
    options = []
    for choice in choices:
        option = impact["options"][choice]
        require(isinstance(option, list) and len(option) == 2 and isinstance(option[0], list)
                and len(option[0]) == len(dimensions) and all(type(n) is int and 1 <= n <= 5
                for n in option[0]), "score each option on all seven dimensions from 1 to 5")
        ratings = "".join(f'<span>{d} <strong>{n}</strong></span>' for d, n in zip(dimensions, option[0]))
        options.append(f'<div><b>{choice.title()}</b><p>{clean(option[1])}</p>'
                       f'<div class="scores">{ratings}</div></div>')
    template = Template((ROOT / "assets/journey.html").read_text("utf-8"))
    board_html = template.substitute(goal=clean(data["goal"]), baseline=clean(data["baseline"]),
                                     source=data["source"].title() + (" Windows menu" if menu else ""),
                                     medium="input path" if menu else "device", routes="".join(routes),
                                     panels="".join(panels), exceptions="".join(exceptions),
                                     checks="".join(checks), options="".join(options),
                                     choice=impact["choice"].title(), **{k: clean(impact[k]) for k in narrative})
    return {"board.html": board_html}, {
        "format": 1, "baseline": data["baseline"], "source": data["source"],
        "goal": data["goal"], "supplied_before_frames": sorted(captures),
        "impact": impact, "score_order": dimensions, "declared_actions": counts, "after": "conceptual",
        "acceptance": {k: {"target": v, "result": "unverified"} for k, v in targets.items()},
        "sha256": {"board.html": sha256(board_html.encode()).hexdigest()}}


def campaign(args):
    data, ratios = brief(args.brief)
    art = identity(data)
    art["baseline"] = proof(data)
    sizes = {}
    for name in ("banner", "square", "portrait"):
        art[name], sizes[name] = poster(data, name)
    outputs = {name + ".svg": value for name, value in art.items()}
    outputs["board.html"] = board(data, ratios, art, args.compare)
    outputs["direction.txt"] = direction(data)
    report = {"format": 1, "status": "concept", "rights_declared": data["rights"],
              "comparison": "supplied PNGs" if args.compare else "generated baseline",
              "contrast_on_paper": ratios, "display_stack": FONTS[data["type"]],
              "layouts": sizes, "manual_checks": ["name and symbol clearance", "copy and claims",
              "glyphs and clipping at delivery size", "crop", "alt text", "privacy and metadata"],
              "sha256": {name: sha256(value.encode()).hexdigest() for name, value in outputs.items()}}
    return outputs, report


def build(args):
    require(not args.journey or not args.compare, "use --capture with --journey")
    require(not args.capture or args.journey, "captures require --journey")
    outputs, report = journey(args) if args.journey else campaign(args)
    outputs["report.json"] = json.dumps(report, indent=2, sort_keys=True) + "\n"
    require(not args.out.exists(), "choose a fresh output directory")
    args.out.mkdir(mode=0o700)
    for name, value in outputs.items():
        with (args.out / name).open("xb") as f:
            f.write(value.encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path, help="UTF-8 JSON brief")
    parser.add_argument("--out", type=Path, required=True, help="new folder under a trusted local parent")
    parser.add_argument("--compare", nargs=4, metavar=("BEFORE.png", "AFTER.png", "BEFORE_ALT", "AFTER_ALT"),
                        help="compare two approved local PNGs instead of the generated study")
    parser.add_argument("--journey", action="store_true", help="review a journey JSON instead of a campaign")
    parser.add_argument("--capture", action="append", nargs=2, default=[], metavar=("FRAME", "BEFORE.png"),
                        help="attach an approved local before PNG to a numbered journey frame")
    args = parser.parse_args()
    try:
        build(args)
    except (ValueError, OSError, RecursionError, ET.ParseError) as exc:
        parser.error(str(exc))
    print(args.out / "board.html")


if __name__ == "__main__":
    main()
