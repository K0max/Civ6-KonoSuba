"""Portable manifest, translation and Lua checks."""

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from . import content as f


def validate(src):
    info = ET.parse(src / "konosuba.modinfo")
    files = [r.text for r in info.findall("./Files/File")]
    # These two stock wildcard includes require specific basenames.
    extensions = {"TechAndCivicUnlockables_KonoSuba.lua", "EndGameMenu_KonoSuba.lua"}
    for name in files:
        if (
            name.endswith((".xml", ".lua", ".sql"))
            and name not in extensions
            and not name.startswith(("KS_", "Axel_"))
        ):
            raise ValueError(f"Unprefixed gameplay resource risks a game file collision: {name}")
    actions = {
        r.text
        for section in ("FrontEndActions", "InGameActions")
        for r in info.findall(f"./{section}/*/File")
    }
    if len(files) != len(set(files)) or set(files) != actions | {"LICENSE.txt"} | {
        n for n in files if n.endswith((".xlp", ".artdef"))
    }:
        raise ValueError("Manifest actions do not match the file list")
    rows = ET.parse(src / "KS_Text.xml").findall("./LocalizedText/Row")
    expected = {(tag, lang) for tag in f.texts for lang in ("en_US", "zh_Hans_CN")}
    found = {(r.get("Tag"), r.get("Language")) for r in rows if r.findtext("Text")}
    if expected != found or len(rows) != len(found):
        raise ValueError("Incomplete or duplicate translations")
    for n in files:
        if Path(n).is_absolute() or ".." in Path(n).parts or "\\" in n or not (src / n).is_file():
            raise ValueError(f"Invalid manifest file: {n}")
        if n.endswith((".xml", ".xlp", ".artdef")):
            ET.parse(src / n)
    for entries in f.scripts.values():
        for key in re.findall(r"'(LOC_[A-Z0-9_]+)'", " ".join(entries)):
            if key not in f.texts:
                raise ValueError(f"Missing translation: {key}")

    if "Axel_Icons.xml" in files:
        from PIL import Image

        from .art import ATLAS, SIZES, verify_dds

        for code in ("AQUA", "DARKNESS", "MEGUMIN", "KAZUMA"):
            panel = src / f"Textures/Leaders/KS_Setup_{code}.dds"
            verify_dds(panel, (512, 1024))
            with Image.open(panel) as img:
                left, top, right, bottom = img.getbbox()
                if left < 24 or right > 488 or top < 64 or bottom > 992:
                    raise ValueError(f"Clipped leader artwork: {panel}")
            result = src / f"Textures/Leaders/KS_Result_{code}.dds"
            verify_dds(result, (512, 720))
            with Image.open(result) as img:
                left, top, right, bottom = img.getbbox()
                if left < 44 or top < 20 or right > 468 or bottom > 700:
                    raise ValueError(f"Clipped results artwork: {result}")
        icons = ET.parse(src / "Axel_Icons.xml")
        atlas = icons.findall("./IconTextureAtlases/Row")
        if {int(a.get("IconSize")) for a in atlas} != set(SIZES):
            raise ValueError("Missing icon sizes")
        definitions = {
            r.get("Name"): r.get("Index")
            for r in icons.findall("./IconDefinitions/Row")
            if r.get("Atlas") == ATLAS
        }
        for key in ("IRIS", "WIZ", "VANIR", "YUNYUN", "CHRIS", "LUNA"):
            name = "ICON_GOVERNOR_" + key
            if (
                definitions[name] != definitions[name + "_FILL"]
                or definitions[name] != definitions[name + "_PROMOTION"]
                or definitions[name] == definitions[name + "_SLOT"]
            ):
                raise ValueError(f"Invalid governor banner: {name}")
        for a in atlas:
            size = int(a.get("IconSize"))
            cols, rows = int(a.get("IconsPerRow")), int(a.get("IconsPerColumn"))
            verify_dds(src / "Textures/Icons" / a.get("Filename"), (cols * size, rows * size))
            for item in icons.findall("./IconDefinitions/Row"):
                if item.get("Atlas") == ATLAS and not 0 <= int(item.get("Index")) < cols * rows:
                    raise ValueError(item.attrib)
        for phase in ("FrontEndActions", "InGameActions"):
            imported = {e.text for e in info.findall(f"./{phase}/ImportFiles/File")}
            prefix = "KS_Setup_" if phase == "FrontEndActions" else "FALLBACK_NEUTRAL_"
            required = {
                n for n in files if n.endswith(".dds") and ("Textures/Icons/" in n or prefix in n)
            }
            if phase == "InGameActions":
                required.update(
                    n for n in files if n.startswith(("Textures/Governors/", "Textures/Leaders/"))
                )
                sql = (src / "KS_Moments.sql").read_text("utf8")
                if "KS_Governors.sql" in files:
                    sql += (src / "KS_Governors.sql").read_text("utf8")
                for name in re.findall(r"'(KS_Moment_[A-Z_]+\.dds)'", sql):
                    required.add("Textures/Moments/" + name)
                    verify_dds(src / "Textures/Moments" / name, (456, 332))
                anchor = ET.parse(src / "KS_Target.xml").find("./WorldAnchor[@ID='Explosion']")
                if anchor is None:
                    raise ValueError("Missing spell anchor")
                required.update("Textures/Spells/" + image.attrib["Texture"] for image in anchor)
            if not required <= imported or any(n.endswith((".xlp", ".artdef")) for n in imported):
                raise ValueError(phase)
        for xlp in (src / "XLPs").glob("*.xlp"):
            for entry in ET.parse(xlp).iter("m_ObjectName"):
                if not any(n.endswith("/" + entry.get("text") + ".dds") for n in files):
                    raise ValueError(entry.attrib)

    from lupa.lua53 import LuaRuntime

    lua = LuaRuntime()
    for file in src.glob("*.lua"):
        lua.compile(file.read_text(encoding="utf-8-sig"), name=file.name)
    return lua


def simulate(src, test):
    lua = validate(src)
    files = {p.name for p in src.iterdir()}

    def include(module):
        if module + ".lua" not in files:
            raise ValueError(module)
        lua.execute((src / (module + ".lua")).read_text(encoding="utf-8-sig"), name=module)

    lua.globals().include = include
    lua.execute(test.read_text(encoding="utf8"), name="test_konosuba")
