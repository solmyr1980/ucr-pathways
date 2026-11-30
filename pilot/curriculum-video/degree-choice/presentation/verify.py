"""Verify PowerPoint notes, animation targets, and the closing order."""
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from lxml import etree as E

from animate import ns

DIRECTORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIRECTORY))
from stories import INVESTIGATE_ROWS, course_code, plans

parse = E.fromstring


def normalized(text):
    return re.findall(r"[\w]+(?:'[\w]+)?", text.casefold().replace("’", "'"))


def main(path):
    storyboard = json.loads((DIRECTORY / "script.json").read_text())
    with ZipFile(path) as deck:
        assert deck.testzip() is None
        presentation = parse(deck.read("ppt/presentation.xml"))
        count = len(presentation.findall("p:sldIdLst/p:sldId", ns))
        assert count == 24
        all_notes = []
        titles = []
        animated = 0
        for index in range(1, count+1):
            slide = parse(deck.read(f"ppt/slides/slide{index}.xml"))
            title = slide.find("p:cSld", ns).get("name")
            titles.append(title)
            notes = parse(deck.read(f"ppt/notesSlides/notesSlide{index}.xml"))
            note_lines = notes.xpath("//a:t/text()", namespaces=ns)
            texts = slide.xpath("//a:t/text()", namespaces=ns)
            if title == "Investigate the Zeeland question":
                original = dict(storyboard)["investigate"]
                assert note_lines[0] == original[0] and note_lines[-1] == original[-1]
                label_rows = []
                for row in INVESTIGATE_ROWS:
                    row_positions = set()
                    for label, *_ in row:
                        assert label in texts and label in " ".join(note_lines)
                        shapes = slide.xpath("//p:sp[p:txBody/a:p/a:r/a:t=$label]", namespaces=ns, label=label)
                        row_positions.update(shape.find("p:spPr/a:xfrm/a:off", ns).get("y")
                                             for shape in shapes)
                    assert len(row_positions) == 1
                    label_rows.extend(row_positions)
                assert len(set(label_rows)) == 2
            else:
                all_notes.extend(line for line in note_lines if not re.fullmatch(r"\[.*\]", line)
                                 and not line.startswith("[Source for "))
            if title == "Room to change focus":
                vacancies = sum(len(set(map(course_code, old)) - set(map(course_code, new)))
                                for old, new in zip(plans()["before"], plans()["after"], strict=True))
                assert f"{vacancies} open slots" in texts and "Completed" in texts
            if title == "Explore and find a focus":
                assert {"Try three subjects","Discover a focus in psychology","Build around psychology"} <= set(texts)
                assert not slide.xpath("//p:cTn[@presetClass='exit']", namespaces=ns)
            if title == "How UCR organises its curriculum":
                assert "Gateway-dependent courses" in texts
                assert not slide.xpath("//p:cTn[@presetClass='exit']", namespaces=ns)
            targets = slide.xpath("//p:spTgt/@spid", namespaces=ns)
            shape_ids = slide.xpath("//p:cNvPr/@id", namespaces=ns)
            assert len(shape_ids) == len(set(shape_ids)) and set(targets) <= set(shape_ids)
            clicks = slide.xpath("//p:cTn[@nodeType='clickEffect']", namespaces=ns)
            assert len(clicks) == sum(line.startswith("[Click") for line in note_lines)
            animated += bool(clicks)
            if index == count-1:
                assert "35%" in slide.xpath("//a:t/text()", namespaces=ns)
            if index == count:
                rels = parse(deck.read(f"ppt/slides/_rels/slide{index}.xml.rels"))
                urls = {e.get("Target") for e in rels if e.get("TargetMode") == "External"}
                assert urls == {"https://program.ucr.nl/", "https://ucr.nl/tell-us-about-your-interests/"}
        assert animated == 21
        empty = titles.index("Room to change focus")
        assert titles[empty-1:empty+2] == ["Focus","Room to change focus","Change focus"]
        spoken = " ".join(re.sub(r"^\[Click[^\]]*\]\s*", "", line) for line in all_notes)
        expected = " ".join(line for key, scene in storyboard if key != "investigate" for line in scene)
        a, b = normalized(spoken), normalized(expected)
        if a != b:
            from difflib import SequenceMatcher
            changes = [(op, a[i:j], b[k:l]) for op,i,j,k,l in SequenceMatcher(None,a,b).get_opcodes() if op != "equal"]
            raise AssertionError(changes)
    print(f"Verified {count} slides, {animated} animated slides, speaker notes, two Investigate legend rows and both QR links.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
