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
from stories import course_code, investigate_groups, plans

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
            all_notes.extend(line for line in note_lines if not re.fullmatch(r"\[.*\]", line)
                             and not line.startswith("[Source for "))
            if title == "Combine computing and media":
                opening = slide.find("p:cSld/p:spTree", ns)
                assert {"Computing", "Media"} <= set(opening.xpath("p:sp//a:t/text()", namespaces=ns))
                bars = opening.xpath("p:sp[p:spPr/a:xfrm/a:ext[@cx='38100' and @cy='571500']]"
                                     "/p:spPr/a:solidFill/a:srgbClr/@val", namespaces=ns)
                assert bars == ["969098", "94557A", "345D7C", "345D7C"]  # PPD, media, computing, computing
            if title == "Investigate the Zeeland question":
                original = dict(storyboard)["investigate"]
                assert note_lines == [original[0], "[Click] " + " ".join(original[1:4]),
                                      *("[Click] " + line for line in original[4:])]
                assert "psychology" not in " ".join(texts).casefold()
                frames = slide.findall("p:cSld/p:spTree/p:grpSp", ns)
                assert len(frames) == 7
                positions = [set(), set()]
                expected_bars = [[] for _ in frames]
                for row, reveal, label, color, codes in investigate_groups():
                    frame = frames[reveal-1]
                    label_shape = frame.xpath("p:sp[p:txBody/a:p/a:r/a:t=$label]", namespaces=ns, label=label)
                    assert len(label_shape) == 1
                    positions[row].add(label_shape[0].find("p:spPr/a:xfrm/a:off", ns).get("y"))
                    expected_bars[reveal-1].extend([color[1:].upper()] * len(codes))
                for frame, expected in zip(frames, expected_bars, strict=True):
                    bars = frame.xpath("p:sp[p:spPr/a:xfrm/a:ext[@cx='66675' and @cy='571500']]"
                                       "/p:spPr/a:solidFill/a:srgbClr/@val", namespaces=ns)
                    assert sorted(bars) == sorted(expected)
                assert all(len(set(expected_bars[index])) == 2 for index in (4, 5))
                assert len(positions[0]) == len(positions[1]) == 1 and positions[0] != positions[1]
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
        expected = " ".join(line for _, scene in storyboard for line in scene)
        a, b = normalized(spoken), normalized(expected)
        if a != b:
            from difflib import SequenceMatcher
            changes = [(op, a[i:j], b[k:l]) for op,i,j,k,l in SequenceMatcher(None,a,b).get_opcodes() if op != "equal"]
            raise AssertionError(changes)
    print(f"Verified {count} slides, {animated} animated slides, speaker notes, two Investigate legend rows and both QR links.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
