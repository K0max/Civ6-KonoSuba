import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from konosuba.render import render
from konosuba.validate import validate


class TargetTest(unittest.TestCase):
    def test_load_screen(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            render(src, include_media=False)
            info = ET.parse(src / "konosuba.modinfo")
            props = info.find("./FrontEndActions/ReplaceUIScript/Properties")
            self.assertEqual(props.findtext("LuaContext"), "LoadScreen")
            lua = validate(src)
            lua.execute("""
                function include(name) assert(name=="LoadScreen") end
                function GetLeaderUniqueTraits() return {},{"cat"},{{Type="DISTRICT_AXIS_CHURCH"}} end
                function GetCivilizationUniqueTraits()
                  return {},{{Type="UNIT_AXEL_THIEF"},{Type="UNIT_AXEL_THIEF_RANGER"},{Type="UNIT_CRIMSON_MAGE_I"},{Type="UNIT_CRIMSON_MAGE_II"},{Type="UNIT_CRIMSON_MAGE"}},{{Type="DISTRICT_ADVENTURERS_GUILD"},{Type="DISTRICT_AXEL_TAVERN"}}
                end
            """)
            lua.execute((src / props.findtext("LuaReplace")).read_text("utf8"))
            lua.execute("""
                local _,u,b=GetLeaderUniqueTraits()
                local _,cu,cb=GetCivilizationUniqueTraits("CIVILIZATION_AXEL")
                assert(u[1]=="cat" and cu[1].Type=="UNIT_AXEL_THIEF" and cu[2].Type=="UNIT_CRIMSON_MAGE_I" and #cu==5)
                assert(cu[3].Description=="LOC_KS_LOADING_DISTRICT_AXIS_CHURCH")
                assert(cu[4].Description=="LOC_KS_LOADING_DISTRICT_ADVENTURERS_GUILD")
                assert(cu[5].Description=="LOC_KS_LOADING_DISTRICT_AXEL_TAVERN")
                assert(#b==0 and #cb==0)
                _,u,b=GetLeaderUniqueTraits()
                _,cu,cb=GetCivilizationUniqueTraits("CIVILIZATION_CHINA")
                assert(#u==1 and #b==1 and #cu==2 and #cb==2 and not cb[1].Description)
            """)

    def test_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            render(src, include_media=False)
            lua = validate(src)
            for file in (
                Path(__file__).with_name("test_target.lua"),
                src / "KS_Rules.lua",
                src / "KS_Explosion.lua",
                src / "KS_Target.lua",
            ):
                lua.execute(file.read_text("utf-8-sig"))
            from konosuba.spell_art import add_spell

            context = ET.Element("Context")
            add_spell(src, context)
            for control in context.iter():
                if control.get("ID"):
                    lua.globals().addSprite(control.get("ID"))
            lua.globals().testTarget()

    def test_district_art(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            render(src, include_media=False)
            info = ET.parse(src / "konosuba.modinfo")
            dep = ET.parse(src / info.findtext("./InGameActions/UpdateArt/File"))
            self.assertEqual(dep.find("./ID/id").get("text"), info.getroot().get("id"))
            name = dep.find("./ArtDefDependencies/Element/ArtDefPath").get("text")
            art = ET.parse(src / "ArtDefs" / name)
            for unique, base in (
                ("ADVENTURERS_GUILD", "ENCAMPMENT"),
                ("AXEL_TAVERN", "ENTERTAINMENT_COMPLEX"),
                ("AXIS_CHURCH", "HOLY_SITE"),
            ):
                node = art.find(
                    f"./m_RootCollections/Element/Element/m_Name[@text='DISTRICT_{unique}']/.."
                )
                self.assertEqual(node.find(".//m_ElementName").get("text"), "DISTRICT_" + base)
                self.assertEqual(
                    len(node.findall(".//m_ArtDefPath[@text='StrategicView.artdef']")), 3
                )
