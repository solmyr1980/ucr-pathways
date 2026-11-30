"""Verify PowerPoint notes, animation targets, and the closing order."""
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from lxml import etree as E

from animate import ns

DIRECTORY = Path(__file__).resolve().parents[1]
parse = E.fromstring


def normalized(text):
    return re.findall(r"[\w]+(?:'[\w]+)?", text.casefold().replace("’", "'"))


def main(path):
    storyboard = json.loads((DIRECTORY / "script.json").read_text())
    with ZipFile(path) as deck:
        assert deck.testzip() is None
        presentation = parse(deck.read("ppt/presentation.xml"))
        count = len(presentation.findall("p:sldIdLst/p:sldId", ns))
        assert count == 23
        all_notes = []
        animated = 0
        for index in range(1, count+1):
            slide = parse(deck.read(f"ppt/slides/slide{index}.xml"))
            notes = parse(deck.read(f"ppt/notesSlides/notesSlide{index}.xml"))
            note_lines = notes.xpath("//a:t/text()", namespaces=ns)
            all_notes.extend(line for line in note_lines if not re.fullmatch(r"\[.*\]", line)
                             and not line.startswith("[Source for "))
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
        spoken = " ".join(re.sub(r"^\[Click[^\]]*\]\s*", "", line) for line in all_notes)
        expected = " ".join(line for _, scene in storyboard for line in scene)
        a, b = normalized(spoken), normalized(expected)
        if a != b:
            from difflib import SequenceMatcher
            changes = [(op, a[i:j], b[k:l]) for op,i,j,k,l in SequenceMatcher(None,a,b).get_opcodes() if op != "equal"]
            raise AssertionError(changes)
    print(f"Verified {count} slides, {animated} animated slides, all narration and both QR links.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
