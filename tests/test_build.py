import sqlite3
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from konosuba.cli import archive
from konosuba.local import deploy
from konosuba.render import render
from konosuba.validate import simulate, validate


class BuildTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.src = self.root / "stage"
        self.src.mkdir()
        self.files = render(self.src)

    def test_diplomacy(self):
        lua = validate(self.src)
        script = Path(__file__).parents[1] / "src/konosuba/ui/KS_Diplomacy.lua"
        if "Axel_Icons.xml" in self.files:
            self.assertIn("KS_Diplomacy.lua", self.files)
            self.assertIn("KS_Diplomacy.xml", self.files)
            script = self.src / script.name
        lua.execute(Path(__file__).with_name("test_diplomacy.lua").read_text("utf8"))
        lua.execute(script.read_text("utf8"))
        lua.globals().testScenes()

    def test_gameplay(self):
        simulate(self.src, Path(__file__).with_name("test_konosuba.lua"))

    def test_cecily_class(self):
        # Reproduce the game's nullable column without needing an installed game in CI.
        sql = (self.src / "KS_Leaders.sql").read_text("utf8")
        start = sql.index("INSERT INTO GreatPersonClasses")
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE GreatPersonClasses (
                GreatPersonClassType TEXT PRIMARY KEY, Name TEXT, UnitType TEXT,
                DistrictType TEXT, MaxPlayerInstances INTEGER, PseudoYieldType TEXT,
                IconString TEXT, ActionIcon TEXT, AvailableInTimeline INTEGER DEFAULT 1
            );
            INSERT INTO GreatPersonClasses VALUES (
                'GREAT_PERSON_CLASS_PROPHET','Prophet','UNIT_GREAT_PROPHET',
                'DISTRICT_HOLY_SITE',1,'PSEUDOYIELD_GPP_PROPHET','icon','found',1
            );
        """)
        db.execute(sql[start : sql.index(";", start)])
        self.assertEqual(
            db.execute("""SELECT PseudoYieldType, AvailableInTimeline FROM GreatPersonClasses
                WHERE GreatPersonClassType='GREAT_PERSON_CLASS_KS_CECILY'""").fetchone(),
            ("PSEUDOYIELD_GPP_PROPHET", 0),
        )

        self.assertIn("ExcludedGreatPersonClasses", sql)
        import xml.etree.ElementTree as ET

        for file in ("KS_Icons.xml", "Axel_Icons.xml"):
            if file not in self.files:
                continue
            icons = ET.parse(self.src / file)
            for name, source, index in (("AXIS", "BUDDHISM", "1"), ("ERIS", "CATHOLICISM", "2")):
                rows = icons.findall(f".//Row[@Name='ICON_RELIGION_{name}_CHURCH']")
                if file == "Axel_Icons.xml":
                    self.assertEqual([r.get("Atlas") for r in rows], ["ICON_ATLAS_AXEL"])
                    self.assertIsNotNone(icons.find(".//Row[@Name='ICON_KS_CECILY_PORTRAIT']"))
                    self.assertTrue(
                        {"95", "100", "270"}
                        <= {r.get("IconSize") for r in icons.findall("./IconTextureAtlases/Row")}
                    )
                    continue
                self.assertEqual(
                    {(r.get("Atlas"), r.get("Index")) for r in rows},
                    {("ICON_ATLAS_RELIGIONS", index), ("ICON_ATLAS_RELIGIONS_" + source, "0")},
                )

    def test_moment_illustrations(self):
        sql = (self.src / "KS_Moments.sql").read_text("utf8")
        governors = (self.src / "KS_Governors.sql").read_text("utf8")
        self.assertEqual(sql.count("INSERT INTO MomentIllustrations"), 15)
        self.assertEqual(governors.count("INSERT INTO MomentIllustrations"), 6)
        from konosuba.content import texts

        for code in ("IRIS", "WIZ", "VANIR", "YUNYUN", "CHRIS", "LUNA"):
            name = f"LOC_GOVERNOR_{code}"
            title = name + "_SHORT_TITLE"
            self.assertIn(f"'{name}_0_NAME','{title}'", governors)
            for short, full in zip(texts[title], texts[name], strict=True):
                self.assertNotIn(full, short)
        self.assertEqual(
            texts["LOC_GOVERNOR_IRIS_SHORT_TITLE"][0] + texts["LOC_GOVERNOR_IRIS"][0], "王女爱丽丝"
        )
        for unit in ("UNIT_CRIMSON_MAGE_I", "UNIT_CRIMSON_MAGE_II", "UNIT_CRIMSON_MAGE"):
            self.assertIn(f"'{unit}'", sql)
        self.assertIn("DISTRICT_ADVENTURERS_GUILD", sql)
        self.assertIn("DISTRICT_AXEL_TAVERN", sql)
        self.assertIn("DISTRICT_AXIS_CHURCH", sql)
        if "Axel_Icons.xml" in self.files:
            for key in ("UNIT_CHOMUSUKE", "GOVERNOR_IRIS", "BUILDING_EXPLOSION_CIRCLE"):
                filename = f"KS_Moment_{key}.dds"
                self.assertIn(filename, sql + governors)
                self.assertIn("Textures/Moments/" + filename, self.files)

    def test_without_local_media(self):
        clean = self.root / "clean"
        clean.mkdir()
        files = render(clean, include_media=False)
        validate(clean)
        self.assertIn("KS_Icons.xml", files)
        self.assertEqual(
            (clean / "KS_Moments.sql").read_text("utf8").count("FROM MomentIllustrations"), 15
        )
        self.assertEqual(
            (clean / "KS_Governors.sql").read_text("utf8").count("FROM MomentIllustrations"), 6
        )
        self.assertIn("ArtDefs/Districts.artdef", files)
        self.assertFalse(any(n.endswith((".dds", ".xlp", ".mp3", ".wav")) for n in files))

    def test_design_references(self):
        import re

        sql = (self.src / "KS_Relics.sql").read_text("utf8")
        lua = (self.src / "KS_Core.lua").read_text("utf8")
        design = (Path(__file__).parents[1] / "docs/03_RELICS_AND_IMPLEMENTATION.md").read_text(
            "utf8"
        )
        keys = set(re.findall(r"`(RELIC_[A-Z_]+)`", design))
        self.assertEqual(len(keys), 6)
        for key in keys:
            self.assertIn("BUILDING_KS_" + key, sql)
            self.assertIn("'" + key + "'", lua)
        text = (self.src / "KS_Text.xml").read_text("utf8")
        self.assertNotIn("GOLDefense", text)
        for name in (
            "惠惠",
            "阿库娅",
            "达克尼斯",
            "佐藤和真",
            "豆之助",
            "爱丽丝",
            "芸芸",
            "巴尼尔",
            "克里斯",
            "维兹",
            "露娜",
            "赛西莉",
        ):
            self.assertIn(name, text)

    def test_circle_alignment(self):
        from xml.etree import ElementTree as ET

        from PIL import Image

        if "Axel_Icons.xml" not in self.files:
            self.skipTest("No custom artwork")
        icons = ET.parse(self.src / "Axel_Icons.xml")
        row = icons.find("./IconDefinitions/Row[@Name='ICON_BUILDING_EXPLOSION_CIRCLE']")
        index = int(row.get("Index"))
        for size in (32, 38):
            x, y = index % 4 * size, index // 4 * size
            with Image.open(self.src / f"Textures/Icons/Axel_Icons_{size}.dds") as atlas:
                alpha = atlas.crop((x, y, x + size, y + size)).getchannel("A")
                left, top, right, bottom = alpha.point(lambda a: 255 if a >= 128 else 0).getbbox()
                self.assertEqual((left + right, top + bottom), (size, size))
                self.assertEqual((right - left, bottom - top), (30, 30))

    def test_mip_chain(self):
        from PIL import Image

        from konosuba.art import save_dds, verify_dds

        npot = self.root / "tiny_npot.dds"
        im = Image.new("RGBA", (12, 20))
        im.paste((255, 0, 0, 255), (0, 0, 8, 8))
        save_dds(im, npot)
        # NPOT uses uncompressed RGBA32 single mip for DX12 safety.
        self.assertEqual(npot.stat().st_size, 128 + 12 * 20 * 4)
        npot.write_bytes(npot.read_bytes()[:-16])
        with self.assertRaises(ValueError):
            verify_dds(npot, (12, 20))

        pot = self.root / "tiny_pot.dds"
        im2 = Image.new("RGBA", (16, 32))
        im2.paste((255, 0, 0, 255), (0, 0, 8, 8))
        save_dds(im2, pot)
        # POT uses single-mip DXT5 (16 bytes per 4x4 block).
        self.assertEqual(pot.stat().st_size, 128 + 16 * 4 * 8)
        pot.write_bytes(pot.read_bytes()[:-16])
        with self.assertRaises(ValueError):
            verify_dds(pot, (16, 32))

    def test_archive(self):
        validate(self.src)
        (self.src / "private.sqlite").write_bytes(b"unlisted")
        for name in ["a", "b"]:
            archive(self.src, self.files, self.root / name)
        self.assertEqual((self.root / "a").read_bytes(), (self.root / "b").read_bytes())
        with ZipFile(self.root / "a") as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()), {"konosuba/" + f for f in self.files})

    def test_deploy(self):
        mods = self.root / "Mods"
        deploy(self.src, self.files, mods)
        deploy(self.src, self.files, mods)
        self.assertFalse(list(self.root.glob("konosuba-backup-*")))
        info = mods / "konosuba/konosuba.modinfo"
        info.write_text('<Mod id="unrelated"/>', encoding="utf8")
        with self.assertRaises(ValueError):
            deploy(self.src, self.files, mods)
        self.assertIn("unrelated", info.read_text(encoding="utf8"))

    def test_running_game_preserves_files(self):
        from unittest.mock import patch

        mods = self.root / "Mods"
        deploy(self.src, self.files, mods)
        old = mods / "konosuba/KS_Civ.sql"
        old.write_bytes(b"old")
        with (
            patch("konosuba.local.game_running", return_value=True),
            self.assertRaises(RuntimeError),
        ):
            deploy(self.src, self.files, mods)
        self.assertEqual(old.read_bytes(), b"old")

    def test_stock_governors(self):
        target = self.root / "stock"
        target.mkdir()
        files = render(target, custom_governors=False)
        validate(target)
        self.assertNotIn("KS_Governors.sql", files)
        self.assertIn("MODIFIER_KS_WONDERS", (target / "KS_Civ.sql").read_text("utf8"))
        for f in files:
            if f != "konosuba.modinfo":
                self.assertEqual((self.src / f).read_bytes(), (target / f).read_bytes(), f)

    def test_leader_screens(self):
        config = (self.src / "KS_Config.sql").read_text("utf8")
        leaders = (self.src / "KS_Leaders.sql").read_text("utf8")
        text = (self.src / "KS_Text.xml").read_text("utf8")
        for code in ("AQUA", "MEGUMIN", "KAZUMA", "DARKNESS"):
            tag = "LOC_LOADING_INFO_LEADER_" + code
            self.assertIn(tag, leaders)
            self.assertEqual(text.count('Tag="' + tag + '"'), 2)
            if "Axel_Icons.xml" in self.files:
                image = f"FALLBACK_NEUTRAL_{code}.dds"
                self.assertIn("Textures/Leaders/" + image, self.files)
                self.assertIn(f"Portrait='KS_Setup_{code}.dds'", config)
                self.assertIn("ForegroundImage='" + image + "'", leaders)

        if "Axel_Icons.xml" in self.files:
            lua = validate(self.src)
            lua.execute("""
                width,height=1280,800
                UIManager={GetScreenSizeVal=function() return width,height end}
                local p={}
                Controls={PlayerPortrait=p}
                function p:SetTexture(t) self.texture=t end
                function p:SetOffsetVal(x,y) self.x,self.y=x,y end
                function p:ReprocessAnchoring() end
                function Resize() p:SetOffsetVal(-420,math.min(0,height-1024)) end
                function View(data) p:SetTexture(data.PlayerPortrait);Resize() end
            """)
            lua.execute((self.src / "EndGameMenu_KonoSuba.lua").read_text("utf8"))
            lua.execute("""
                local p=Controls.PlayerPortrait
                View({PlayerPortrait='FALLBACK_NEUTRAL_AQUA.dds'})
                assert(p.texture=='KS_Result_AQUA.dds' and p.y==40)
                assert(width/2+512+p.x+512<=width)
                width,height=1920,1080
                Resize()
                assert(p.texture=='KS_Setup_AQUA.dds' and p.y==28)
                width,height=1280,720
                Resize()
                assert(p.texture=='KS_Result_AQUA.dds' and p.y==0)
                View({PlayerPortrait='OTHER_LEADER_NEUTRAL'})
                assert(p.texture=='OTHER_LEADER_NEUTRAL' and p.y==-304)
            """)

    def test_backup(self):
        mods = self.root / "Mods"
        deploy(self.src, self.files, mods)
        (mods / "konosuba/local.txt").write_bytes(b"local")
        deploy(self.src, self.files, mods)
        self.assertEqual(
            next(self.root.glob("konosuba-backup-*/konosuba/local.txt")).read_bytes(), b"local"
        )

    def test_rename_by_uuid(self):
        mods = self.root / "Mods"
        old = mods / "legacy"
        old.mkdir(parents=True)
        (old / "legacy.modinfo").write_bytes((self.src / "konosuba.modinfo").read_bytes())
        deploy(self.src, self.files, mods)
        self.assertFalse(old.exists())
        self.assertTrue((mods / "konosuba/konosuba.modinfo").exists())
        self.assertTrue(list(self.root.glob("konosuba-backup-*/legacy/legacy.modinfo")))
