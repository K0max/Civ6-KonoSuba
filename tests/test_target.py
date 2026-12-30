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
            loader = "TechAndCivicUnlockables_KonoSuba.lua"
            for phase in ("FrontEndActions", "InGameActions"):
                self.assertIn(loader, [e.text for e in info.findall(f"./{phase}/ImportFiles/File")])
            lua = validate(src)
            # The wildcard include runs before Civ6Common defines either trait getter.
            lua.execute("""
                Controls={}
                LuaEvents={Lower_State_Transition={Add=function(fn) transition=fn end}}
                Events={LoadScreenContentReady={Add=function(fn) ready=fn end}}
            """)
            script = (src / loader).read_text("utf8")
            lua.execute(script)
            lua.execute("assert(not ready and not transition); Controls.FeaturesStack={}")
            lua.execute(script)
            lua.execute("""
                function GetLeaderUniqueTraits()
                  return {},{},{{Type="DISTRICT_AXIS_CHURCH"}}
                end
                function GetCivilizationUniqueTraits(civ)
                  local units={}
                  local function add(t) units[#units+1]={Type=t} end
                  if civ=="CIVILIZATION_AXEL" then
                    for _,suffix in ipairs({"","_SKIRMISHER","_RANGER","_SPEC_OPS"}) do
                      add("UNIT_AXEL_THIEF"..suffix)
                    end
                  else
                    add("UNIT_OTHER")
                  end
                  for _,suffix in ipairs({"_I","_II",""}) do add("UNIT_CRIMSON_MAGE"..suffix) end
                  return {},units,{{Type="DISTRICT_ADVENTURERS_GUILD"},{Type="DISTRICT_AXEL_TAVERN"}}
                end
                transition("LoadScreen")
                local installed=GetCivilizationUniqueTraits
                ready()
                assert(installed==GetCivilizationUniqueTraits)
                local _,u,b=GetLeaderUniqueTraits()
                local _,cu,cb=GetCivilizationUniqueTraits("CIVILIZATION_AXEL")
                assert(#u==0 and cu[1].Type=="UNIT_AXEL_THIEF" and cu[2].Type=="UNIT_CRIMSON_MAGE_I" and #cu==5)
                assert(cu[3].Description=="LOC_KS_LOADING_DISTRICT_AXIS_CHURCH")
                assert(cu[4].Description=="LOC_KS_LOADING_DISTRICT_ADVENTURERS_GUILD")
                assert(cu[5].Description=="LOC_KS_LOADING_DISTRICT_AXEL_TAVERN")
                assert(#b==0 and #cb==0)
                _,u,b=GetLeaderUniqueTraits()
                _,cu,cb=GetCivilizationUniqueTraits("CIVILIZATION_CHINA")
                assert(#b==1 and #cu==2 and cu[1].Type=="UNIT_OTHER" and #cb==2 and not cb[1].Description)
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
