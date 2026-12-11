"""Preserve notes and automatic advances in a Manim Slides PowerPoint export."""

import argparse
import json
from copy import copy
from pathlib import Path
from posixpath import normpath
from shutil import copyfile, copyfileobj
from zipfile import ZipFile

from lxml import etree


PRESENTATION = "ppt/presentation.xml"
RELATIONSHIPS = "ppt/_rels/presentation.xml.rels"
OFFICE_RELATIONSHIPS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
SLIDE_NS = "{http://schemas.openxmlformats.org/presentationml/2006/main}"


def advance_after_playback(slide):
    transition = slide.find(f"{SLIDE_NS}transition")
    if transition is None:
        transition = etree.Element(f"{SLIDE_NS}transition")
        for index, element in enumerate(slide):
            if element.tag in (f"{SLIDE_NS}timing", f"{SLIDE_NS}extLst"):
                slide.insert(index, transition)
                break
        else:
            slide.append(transition)
    # PowerPoint starts this timer after the slide's animations finish.
    transition.set("advTm", "0")


def make_keynote_compatible(source: Path, destination: Path, configs=()) -> None:
    with ZipFile(source) as deck:
        presentation = etree.fromstring(deck.read(PRESENTATION))
        relationships = etree.fromstring(deck.read(RELATIONSHIPS))
        updated = {}
        notes_master = relationships.find(f'./*[@Type="{OFFICE_RELATIONSHIPS}/notesMaster"]')
        if notes_master is not None and presentation.find(f"{SLIDE_NS}notesMasterIdLst") is None:
            # The exporter creates the relationship, but Keynote also looks for this list.
            master_list = etree.Element(f"{SLIDE_NS}notesMasterIdLst")
            etree.SubElement(master_list, f"{SLIDE_NS}notesMasterId").set(
                f"{{{OFFICE_RELATIONSHIPS}}}id", notes_master.attrib["Id"]
            )
            slide_masters = presentation.find(f"{SLIDE_NS}sldMasterIdLst")
            presentation.insert(0 if slide_masters is None else 1, master_list)
            updated[PRESENTATION] = presentation

        if configs:
            slides = presentation.findall(f"{SLIDE_NS}sldIdLst/{SLIDE_NS}sldId")
            targets = {rel.attrib["Id"]: rel.attrib["Target"] for rel in relationships}
            settings = (slide for path in configs for slide in json.loads(path.read_text())["slides"])
            for slide_id, config in zip(slides, settings, strict=True):
                if config.get("auto_next"):
                    target = targets[slide_id.attrib[f"{{{OFFICE_RELATIONSHIPS}}}id"]]
                    filename = target.lstrip("/") if target.startswith("/") else normpath(f"ppt/{target}")
                    slide = etree.fromstring(deck.read(filename))
                    advance_after_playback(slide)
                    updated[filename] = slide

        if not updated:
            copyfile(source, destination)
            return

        with ZipFile(destination, "w") as compatible:
            for entry in deck.infolist():
                if entry.filename in updated:
                    compatible.writestr(
                        copy(entry),
                        etree.tostring(updated[entry.filename], encoding="UTF-8",
                                       xml_declaration=True, standalone=True),
                    )
                else:
                    with deck.open(entry) as original, compatible.open(copy(entry), "w") as output:
                        copyfileobj(original, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--slide-configs", type=Path, nargs="+", default=())
    args = parser.parse_args()
    make_keynote_compatible(args.source, args.destination, args.slide_configs)
