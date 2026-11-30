"""Build editable PowerPoint slides and presenter-controlled animation from the film."""
import argparse
from itertools import count, groupby
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree as E

import additive as scenes
from animate import A, P, R, PACKAGE_REL, el, group_shapes, ns, timing, xml

DIRECTORY = Path(__file__).resolve().parent
T = "http://schemas.openxmlformats.org/package/2006/content-types"
SLIDE_TYPE = "application/vnd.openxmlformats-officedocument.presentationml."
LINKS = {"builder.png": "https://program.ucr.nl/",
         "interests.png": "https://ucr.nl/tell-us-about-your-interests/"}
ASSETS = ("logo.png", *LINKS)
SCALE = 9525


def child(parent, namespace, tag, **attributes):
    return E.SubElement(parent, f"{{{namespace}}}{tag}",
                        {key: str(value) for key, value in attributes.items()})


def emu(value):
    return round(value * SCALE)


def transform(properties, x, y, width, height):
    position = child(properties, A, "xfrm")
    child(position, A, "off", x=emu(x), y=emu(y))
    child(position, A, "ext", cx=max(1, emu(width)), cy=max(1, emu(height)))


def color(parent, rgb, alpha=1):
    rgb_node = child(child(parent, A, "solidFill"), A, "srgbClr", val=rgb[1:].upper())
    if alpha < .999:
        child(rgb_node, A, "alpha", val=max(0, round(alpha * 100000)))


def preset(properties, name):
    child(child(properties, A, "prstGeom", prst=name), A, "avLst")


def custom_path(properties, points, filled):
    pairs = [point[1:] for point in points]
    xs = [v for pair in pairs for v in pair[::2]]
    ys = [v for pair in pairs for v in pair[1::2]]
    x, y = min(xs), min(ys)
    w, h = max(.1, max(xs) - x), max(.1, max(ys) - y)
    transform(properties, x, y, w, h)
    geometry = child(properties, A, "custGeom")
    for name in ("avLst", "gdLst", "ahLst", "cxnLst"):
        child(geometry, A, name)
    child(geometry, A, "rect", l="l", t="t", r="r", b="b")
    path = child(child(geometry, A, "pathLst"), A, "path",
                 w=emu(w), h=emu(h), fill="norm" if filled else "none")
    for kind, *coords in points:
        node = child(path, A, ("moveTo", "lnTo", "cubicBezTo", "close")[kind])
        for a, b in zip(coords[::2], coords[1::2], strict=True):
            child(node, A, "pt", x=emu(a-x), y=emu(b-y))


def text_style(parent, value, typeface, size, bold, rgb, opacity):
    paragraph = child(parent, A, "p")
    run = child(paragraph, A, "r")
    style = child(run, A, "rPr", sz=round(size * 75), b=int(bold), lang="en-GB")
    color(style, rgb, opacity)
    child(style, A, "latin", typeface=typeface)
    child(run, A, "t").text = value


def relation(root, key, kind, target, external=False):
    attrs = {"Id": key, "Type": f"{R}/{kind}", "Target": target}
    if external:
        attrs["TargetMode"] = "External"
    child(root, PACKAGE_REL, "Relationship", **attrs)


def shape(tree, rels, item, shape_id):
    kind, *values = item["op"]
    if kind == "image":
        file, x, y, width, height = values
        pic = el(tree, "pic")
        nv = el(pic, "nvPicPr")
        props = el(nv, "cNvPr", id=shape_id, name=file)
        el(nv, "cNvPicPr")
        el(nv, "nvPr")
        rel_id = f"Image{shape_id}"
        relation(rels, rel_id, "image", f"../media/{file}")
        if file in LINKS:
            key = f"Link{shape_id}"
            relation(rels, key, "hyperlink", LINKS[file], external=True)
            child(props, A, "hlinkClick", **{f"{{{R}}}id": key})
        fill = el(pic, "blipFill")
        child(fill, A, "blip", **{f"{{{R}}}embed": rel_id})
        child(child(fill, A, "stretch"), A, "fillRect")
        geometry = el(pic, "spPr")
        transform(geometry, x, y, width, height)
        preset(geometry, "rect")
        return pic

    node = el(tree, "sp")
    nv = el(node, "nvSpPr")
    props = el(nv, "cNvPr", id=shape_id, name=values[0] if kind == "text" else "Diagram element")
    el(nv, "cNvSpPr", **({"txBox": 1} if kind == "text" else {}))
    el(nv, "nvPr")
    geometry = el(node, "spPr")
    if kind == "text":
        value, x, baseline, size, width, rgb, font, bold, alpha = values
        transform(geometry, x, baseline-size*1.02, min(1280-x, width+size*.22+7), size*1.39)
        preset(geometry, "rect")
        child(geometry, A, "noFill")
        if value in ("program.ucr.nl", "ucr.nl/tell-us-about-your-interests/"):
            key = f"Link{shape_id}"
            relation(rels, key, "hyperlink", f"https://{value.rstrip('/')}/", external=True)
            child(props, A, "hlinkClick", **{f"{{{R}}}id": key})
        text = el(node, "txBody")
        child(text, A, "bodyPr", lIns=0, tIns=0, rIns=0, bIns=0, wrap="none")
        child(text, A, "lstStyle")
        text_style(text, value, "Noto Serif Display" if font else "Arial", size, bold, rgb, alpha)
        return node

    if kind == "path":
        points, rgb, alpha, filled, weight = values
        custom_path(geometry, points, filled)
    else:
        x, y, width, height, rgb, alpha, stroke, weight = values
        filled = not stroke
        transform(geometry, x, y, width, height)
        preset(geometry, kind)
    if filled:
        color(geometry, rgb, alpha)
        child(child(geometry, A, "ln"), A, "noFill")
    else:
        child(geometry, A, "noFill")
        color(child(geometry, A, "ln", w=emu(weight), cap="rnd"), rgb, alpha)
    return node


def shape_tree(common):
    tree = el(common, "spTree")
    nv = el(tree, "nvGrpSpPr")
    el(nv, "cNvPr", id=1, name="")
    el(nv, "cNvGrpSpPr")
    el(nv, "nvPr")
    el(tree, "grpSpPr")
    return tree


def make_slide(scene, index):
    root = E.Element(f"{{{P}}}sld", nsmap=ns | {"r": R})
    common = el(root, "cSld", name=scene["title"])
    color(el(el(common, "bg"), "bgPr"), scene["background"])
    tree = shape_tree(common)
    rels = E.Element(f"{{{PACKAGE_REL}}}Relationships", nsmap={None: PACKAGE_REL})
    relation(rels, "Layout", "slideLayout", "../slideLayouts/slideLayout6.xml")
    relation(rels, "Notes", "notesSlide", f"../notesSlides/notesSlide{index}.xml")
    ids = count(2)
    stage_count = len(scene["stages"])
    unchanged = (1 << stage_count) - 1
    masks = {}
    for states, items in groupby(scene["objects"], key=lambda item: item["states"]):
        mask = sum(1 << s for s in states)
        pairs = [(next(ids), item) for item in items]
        objects = [shape(tree, rels, item, number) for number, item in pairs]
        if mask != unchanged:
            number = pairs[0][0]
            if len(objects) > 1:
                number = next(ids)
                group_shapes(tree, objects, mask, number, scene["stages"])
            masks[number] = mask
    child(el(root, "clrMapOvr"), A, "masterClrMapping")
    if masks:
        timing(root, masks, stage_count, scene.get("additive", False))
    return root, rels


def make_notes(notes, index):
    root = E.Element(f"{{{P}}}notes", nsmap=ns)
    tree = shape_tree(el(root, "cSld"))
    for idx, kind in enumerate(("sldImg", "body"), 2):
        node = el(tree, "sp")
        nv = el(node, "nvSpPr")
        el(nv, "cNvPr", id=idx, name="Speaker notes" if kind == "body" else "Slide image")
        el(nv, "cNvSpPr")
        el(el(nv, "nvPr"), "ph", type=kind, idx=idx-2)
        el(node, "spPr")
        if kind == "body":
            text = el(node, "txBody")
            child(text, A, "bodyPr")
            child(text, A, "lstStyle")
            for paragraph in notes.splitlines():
                p = child(text, A, "p")
                if paragraph:
                    child(child(p, A, "r"), A, "t").text = paragraph
    child(el(root, "clrMapOvr"), A, "masterClrMapping")
    rels = E.Element(f"{{{PACKAGE_REL}}}Relationships", nsmap={None: PACKAGE_REL})
    relation(rels, "Slide", "slide", f"../slides/slide{index}.xml")
    relation(rels, "Master", "notesMaster", "../notesMasters/notesMaster1.xml")
    return root, rels


def make_deck(output):
    with ZipFile(DIRECTORY / "template.pptx") as template,          ZipFile(output, "w", ZIP_DEFLATED) as target:
        presentation = E.fromstring(template.read("ppt/presentation.xml"))
        presentation_rels = E.fromstring(template.read("ppt/_rels/presentation.xml.rels"))
        types = E.fromstring(template.read("[Content_Types].xml"))
        slide_list = presentation.find("p:sldIdLst", ns)
        replacements = {"ppt/presentation.xml": presentation,
                        "ppt/_rels/presentation.xml.rels": presentation_rels,
                        "[Content_Types].xml": types}
        for index, scene in enumerate(scenes.slides, 1):
            slide, rels = make_slide(scene, index)
            notes, notes_rels = make_notes(scene["notes"], index)
            key = f"Slide{index}"
            path = f"ppt/slides/slide{index}.xml"
            notes_path = f"ppt/notesSlides/notesSlide{index}.xml"
            el(slide_list, "sldId", id=255+index, **{f"{{{R}}}id": key})
            relation(presentation_rels, key, "slide", f"slides/slide{index}.xml")
            child(types, T, "Override", PartName=f"/{path}", ContentType=SLIDE_TYPE+"slide+xml")
            child(types, T, "Override", PartName=f"/{notes_path}", ContentType=SLIDE_TYPE+"notesSlide+xml")
            target.writestr(path, xml(slide))
            target.writestr(notes_path, xml(notes))
            target.writestr(f"ppt/slides/_rels/slide{index}.xml.rels", xml(rels))
            target.writestr(f"ppt/notesSlides/_rels/notesSlide{index}.xml.rels", xml(notes_rels))
        for file in ASSETS:
            target.write(DIRECTORY.parent / file, f"ppt/media/{file}")
        for file in template.namelist():
            target.writestr(file, xml(replacements[file]) if file in replacements else template.read(file))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    make_deck(args.output)
