"""Optional integration checks against local SQLite snapshots."""

import itertools
import os
import re
import sqlite3
import xml.etree.ElementTree as ET
from pathlib import Path

from .content import moments, scripts
from .local import GAME, data_path


def database(name):
    path = data_path() / "Cache" / f"Debug{name}.sqlite"
    mem = sqlite3.connect(":memory:")
    source = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    source.backup(mem)
    source.close()
    # Firaxis 注册的 SQLite 扩展在 Python 中不可用。为新类型分配临时的唯一编号。
    ids = itertools.count(1 << 40)
    mem.create_function("Make_Hash", 1, lambda _, ids=ids: next(ids))
    return mem


def load_moments(db, xp):
    """Supplement a base-game validation snapshot from Gathering Storm."""
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='MomentIllustrations'").fetchone():
        return
    schema = (xp / "Expansion2_Schema.sql").read_text(encoding="utf-8-sig")
    tables = ("MomentDataTypes", "MomentIllustrationTypes", "MomentIllustrations")
    for table in tables:
        db.execute(re.search(rf'CREATE TABLE "{table}"[^;]+;', schema).group())
    for expansion in ("Expansion1", "Expansion2"):
        root = ET.parse(xp / f"{expansion}_Moments.xml")
        for table in tables:
            for row in root.findall(f".//{table}/Row"):
                if (
                    table == "MomentIllustrations"
                    and row.get("GameDataType") not in moments.fallbacks.values()
                ):
                    continue
                db.execute(
                    f"INSERT OR IGNORE INTO {table} ({','.join(row.attrib)}) VALUES ({','.join('?' * len(row.attrib))})",
                    tuple(row.attrib.values()),
                )


def load_recon(db, xp):
    """Fill gaps in the base-game validation snapshot from installed expansion data."""
    for expansion, unit in (("Expansion1", "UNIT_SPEC_OPS"), ("Expansion2", "UNIT_SKIRMISHER")):
        if db.execute("SELECT 1 FROM Units WHERE UnitType=?", (unit,)).fetchone():
            continue
        data = ET.parse(xp / (expansion + "_Units.xml")).find(f".//Units/Row[@UnitType='{unit}']")
        db.execute("INSERT OR IGNORE INTO Types (Type,Kind) VALUES (?,'KIND_UNIT')", (unit,))
        db.execute(
            f"INSERT INTO Units ({','.join(data.attrib)}) VALUES ({','.join('?' * len(data.attrib))})",
            [0 if value == "false" else value for value in data.attrib.values()],
        )
    if not db.execute(
        "SELECT 1 FROM Modifiers WHERE ModifierId='SPEC_OPS_PARADROP_ABILITY'"
    ).fetchone():
        data = ET.parse(xp / "Expansion1_UnitAbilities.xml")
        for table in ("Modifiers", "ModifierArguments"):
            node = data.find(f".//{table}/Row[ModifierId='SPEC_OPS_PARADROP_ABILITY']")
            db.execute(
                f"INSERT INTO {table} ({','.join(child.tag for child in node)}) VALUES ({','.join('?' * len(node))})",
                [1 if child.text == "true" else child.text for child in node],
            )


def check_thieves(db):
    rows = db.execute("""
        SELECT r.ReplacesUnitType,u.PrereqTech,u.MandatoryObsoleteTech,u.Combat,u.RangedCombat,u.Range
        FROM Units u JOIN UnitReplaces r ON r.CivUniqueUnitType=u.UnitType
        JOIN Units original ON original.UnitType=r.ReplacesUnitType
        JOIN UnitAiInfos ai ON ai.UnitType=u.UnitType AND ai.AiType='UNITTYPE_RANGED'
        JOIN TypeTags t ON t.Type=u.UnitType AND t.Tag='CLASS_KS_THIEF'
        LEFT JOIN UnitUpgrades g ON g.Unit=u.UnitType
        WHERE g.Unit IS NULL AND u.PromotionClass='PROMOTION_CLASS_AXEL_THIEF'
        AND u.BaseMoves=5 AND u.BaseSightRange=3 AND u.CanTrain=1
        AND u.Cost=original.Cost AND u.Maintenance=original.Maintenance
        AND u.TraitType='TRAIT_KS_UNIT_AXEL_THIEF' ORDER BY u.Combat
    """).fetchall()
    if rows != [
        ("UNIT_SCOUT", None, "TECH_MACHINERY", 14, 20, 1),
        ("UNIT_SKIRMISHER", "TECH_MACHINERY", "TECH_RIFLING", 20, 30, 1),
        ("UNIT_RANGER", "TECH_RIFLING", "TECH_PLASTICS", 45, 60, 1),
        ("UNIT_SPEC_OPS", "TECH_PLASTICS", None, 60, 65, 2),
    ]:
        raise ValueError(f"Unexpected Thief replacements: {rows}")
    effects = dict(
        db.execute("""
        SELECT a.UnitAbilityType, CAST(v.Value AS INTEGER) FROM UnitAbilities a
        JOIN UnitAbilityModifiers USING(UnitAbilityType) JOIN ModifierArguments v USING(ModifierId)
        JOIN TypeTags t ON t.Type=a.UnitAbilityType AND t.Tag='CLASS_KS_THIEF'
        WHERE a.Inactive=1 AND v.Name IN ('Amount','CanDrop')
    """)
    )
    expected = {"RANGE": 1, "PARADROP": 1}
    for prev, cur in itertools.pairwise(rows):
        key = cur[0].removeprefix("UNIT_")
        expected[key] = cur[3] - prev[3]
        expected[key + "_ATTACK"] = cur[4] - prev[4]
        expected[key + "_REMAINDER"] = expected[key + "_ATTACK"] - expected[key]
    if any(effects.get("ABILITY_KS_THIEF_" + k) != v for k, v in expected.items()):
        raise ValueError(f"Unexpected Thief abilities: {effects}")
    print("Thief recruitment, growth and paradrop OK")


def check_chomusuke(db):
    """Check permanent stats against the game's own modifier definitions."""
    base = db.execute(
        "SELECT Combat, BaseMoves FROM Units WHERE UnitType='UNIT_CHOMUSUKE'"
    ).fetchone()
    if base != (20, 4):
        raise ValueError(f"Unexpected Chomusuke starting stats: {base}")

    def effects(effect):
        return sorted(
            db.execute(
                """
            SELECT a.UnitAbilityType, CAST(v.Value AS INTEGER)
            FROM UnitAbilities a
            JOIN TypeTags t ON t.Type=a.UnitAbilityType
            JOIN TypeTags u ON u.Tag=t.Tag AND u.Type='UNIT_CHOMUSUKE'
            JOIN UnitAbilityModifiers USING(UnitAbilityType)
            JOIN Modifiers USING(ModifierId)
            JOIN DynamicModifiers USING(ModifierType)
            JOIN ModifierArguments v USING(ModifierId)
            WHERE a.Inactive=1 AND v.Name='Amount'
            AND CollectionType='COLLECTION_OWNER' AND EffectType=?
            AND a.UnitAbilityType GLOB 'ABILITY_KS_CHOMUSUKE*'
        """,
                (effect,),
            )
        )

    melee = effects("EFFECT_ADJUST_UNIT_COMBAT_STRENGTH")
    expected_melee = {
        **{f"ABILITY_KS_CHOMUSUKE_STR_{1 << i}": 1 << i for i in range(31)},
        "ABILITY_KS_CHOMUSUKE2": 15,
        "ABILITY_KS_CHOMUSUKE3": 20,
        "ABILITY_KS_CHOMUSUKE4": 25,
    }
    if melee != sorted(expected_melee.items()):
        raise ValueError(f"Unexpected Chomusuke base strength effects: {melee}")
    movement = effects("EFFECT_ADJUST_UNIT_MOVEMENT")
    expected_movement = {
        **{f"ABILITY_KS_CHOMUSUKE_HUNT_{n}": n for n in (1, 2, 4, 8)},
        "ABILITY_KS_CHOMUSUKE2": 1,
        "ABILITY_KS_CHOMUSUKE3": 1,
    }
    if movement != sorted(expected_movement.items()):
        raise ValueError(f"Unexpected Chomusuke movement effects: {movement}")
    print("Chomusuke base strength and movement effects OK")


def check_governors(db, src):
    from .content.builder import base

    expected = {"WIZ": 6, "VANIR": 6, "IRIS": 6, "YUNYUN": 6, "CHRIS": 6, "LUNA": 6}
    for key, size in expected.items():
        governor = "GOVERNOR_" + key
        row = db.execute(
            """SELECT PortraitImage,PortraitImageSelected FROM Governors
            WHERE GovernorType=? AND TraitType=? AND TransitionStrength=125""",
            (governor, base),
        ).fetchone()
        if row is None:
            raise ValueError(f"Governor assignment: {governor}")
        if src and (src / "Textures").exists():
            from .art import verify_dds

            for filename, side in zip(row, (208, 340), strict=True):
                verify_dds(src / "Textures/Governors" / filename, (side, side))
        nodes = dict(
            db.execute(
                """SELECT GovernorPromotion,BaseAbility FROM GovernorPromotionSets
            JOIN GovernorPromotions ON GovernorPromotion=GovernorPromotionType WHERE GovernorType=?""",
                (governor,),
            )
        )
        reachable = {n for n, root in nodes.items() if root}
        if len(nodes) != size or reachable != {governor + "_0"}:
            raise ValueError(f"Invalid promotion root: {governor}")
        for i in range(1, size):
            node = f"{governor}_{i}"
            parents = {
                p
                for (p,) in db.execute(
                    "SELECT PrereqGovernorPromotion FROM GovernorPromotionPrereqs WHERE GovernorPromotionType=?",
                    (node,),
                )
            }
            if node not in nodes or not parents or not parents <= reachable:
                raise ValueError(f"Unreachable promotion: {node}")
            reachable.add(node)
    # Native foreign pressure also reaches city-states. Iris uses a filtered city effect.
    pressure = db.execute("""
        SELECT GovernorPromotionType FROM GovernorPromotionModifiers
        JOIN Modifiers USING(ModifierId)
        WHERE ModifierId LIKE 'KS_GOVERNOR_%' AND ModifierType LIKE '%IDENTITY_PRESSURE'
    """).fetchall()
    penalty = db.execute("""
        SELECT CAST(Value AS INTEGER) FROM BuildingModifiers
        JOIN Modifiers USING(ModifierId) JOIN ModifierArguments USING(ModifierId)
        WHERE BuildingType='BUILDING_KS_IRIS_PRESSURE'
          AND ModifierType='MODIFIER_SINGLE_CITY_ADJUST_IDENTITY_PER_TURN'
          AND Name='Amount'
    """).fetchall()
    if pressure or penalty != [(-2,)]:
        raise ValueError(f"Unexpected governor loyalty effects: {pressure}, {penalty}")
    markers = dict(
        db.execute("""SELECT GovernorPromotionType,Value FROM GovernorPromotionModifiers
        JOIN Modifiers USING(ModifierId) JOIN ModifierArguments USING(ModifierId)
        WHERE ModifierType='MODIFIER_SINGLE_CITY_ADJUST_PROPERTY' AND Name='Key' AND Value LIKE 'KS_GOVERNOR_%'""")
    )
    if markers != {
        "GOVERNOR_" + k: "KS_GOVERNOR_" + k
        for k in (
            "WIZ_0",
            "WIZ_3",
            "WIZ_4",
            "WIZ_5",
            "VANIR_0",
            "VANIR_3",
            "VANIR_4",
            "VANIR_5",
            "IRIS_2",
            "IRIS_5",
            "YUNYUN_1",
            "YUNYUN_3",
            "YUNYUN_4",
            "YUNYUN_5",
            "CHRIS_2",
            "CHRIS_3",
            "CHRIS_4",
            "LUNA_0",
            "LUNA_1",
            "LUNA_2",
            "LUNA_3",
            "LUNA_4",
            "LUNA_5",
        )
    }:
        raise ValueError(f"Governor property mismatch: {markers}")


def check(src=None):
    game = Path(
        os.environ.get(
            "CIV6_GAME",
            Path(os.environ.get("ProgramFiles(x86)", ".")) / "Steam/steamapps/common" / GAME,
        )
    )
    if src is not None:
        assets = game / "Base/Assets"
        if assets.is_dir():
            # Civilization VI can resolve XML by basename even when the log prints our full path.
            names = {
                p.name.casefold() for p in src.iterdir() if p.suffix in {".xml", ".sql", ".lua"}
            }
            collisions = [p for p in assets.rglob("*") if p.name.casefold() in names]
            if collisions:
                raise ValueError(f"Base game resource collision: {collisions}")
            palette = ET.parse(assets / "UI/Colors/PlayerStandardColors.xml")
            available = {x.text for x in palette.iter("Type")}
            rows = ET.parse(src / "KS_Colors.xml").findall("./PlayerColors/Row")
            for row in rows:
                for attr in ("PrimaryColor", "SecondaryColor"):
                    if row.get(attr) not in available:
                        raise ValueError(f"Missing game color: {row.get(attr)}")
            print("Game resource names and palette OK")
    xp = game / "DLC/Expansion2/Data"
    cache_dir = Path(".cache/konosuba").resolve()
    cache_dir.mkdir(parents=True, exist_ok=True)
    for name in ("Configuration", "Gameplay"):
        db = database(name)
        # Reuse the last clean validation data if the active game already contains our rows.
        cache = cache_dir / ("baseline-" + name + ".sqlite")
        sql = (
            "select 1 from "
            + ("Players" if name == "Configuration" else "Civilizations")
            + " where CivilizationType='CIVILIZATION_AXEL'"
        )
        if db.execute(sql).fetchone():
            if not cache.exists():
                raise RuntimeError("Need a clean game cache with KonoSuba disabled")
            db.close()
            db = sqlite3.connect(":memory:")
            with sqlite3.connect(cache.as_uri() + "?mode=ro", uri=True) as backup:
                backup.backup(db)
            import itertools

            ids = itertools.count(1 << 40)
            db.create_function("Make_Hash", 1, lambda _, ids=ids: next(ids))
        elif not cache.exists():
            with sqlite3.connect(cache) as backup:
                db.backup(backup)
        if (
            name == "Gameplay"
            and not db.execute("select 1 from sqlite_master where name='Governors'").fetchone()
        ):
            schema = (xp / "Expansion2_Schema.sql").read_text(encoding="utf-8-sig")
            for statement in re.findall(
                r'CREATE TABLE "(?:Governor|Resource_Consumption")[^;]+;', schema
            ):
                db.execute(statement)
            for kind in ["KIND_GOVERNOR", "KIND_GOVERNOR_PROMOTION"]:
                db.execute("insert or ignore into Kinds (Kind) values (?)", (kind,))
            for part in ("Expansion1", "Expansion2"):
                for r in ET.parse(xp / (part + "_Modifiers.xml")).findall(".//Types/Row"):
                    if r.get("Type") and r.get("Kind") == "KIND_MODIFIER":
                        db.execute(
                            "insert or ignore into Types (Type,Kind) values (?,'KIND_MODIFIER')",
                            (r.get("Type"),),
                        )
                for effect in ET.parse(xp / (part + "_Modifiers.xml")).iter("EffectType"):
                    db.execute(
                        "insert or ignore into Types (Type,Kind) values (?,'KIND_EFFECT')",
                        (effect.text,),
                    )
            for g in ET.parse(xp / "Expansion1_Governors.xml").findall(".//Governors/Row"):
                db.execute(
                    "insert or ignore into Types (Type,Kind) values (?,?)",
                    (g.get("GovernorType"), "KIND_GOVERNOR"),
                )
                db.execute(
                    f"insert into Governors ({','.join(g.attrib)}) values ({','.join('?' * len(g.attrib))})",
                    [{"true": 1, "false": 0}.get(v, v) for v in g.attrib.values()],
                )
        if name == "Gameplay" and src is not None:
            load_moments(db, xp)
            load_recon(db, xp)
        before = set(db.execute("pragma foreign_key_check"))
        if src is None:
            for part, lines in scripts.items():
                if (part == "Config") == (name == "Configuration"):
                    for statement in lines:
                        db.execute(statement)
        else:
            phase = "FrontEnd" if name == "Configuration" else "InGame"
            manifest = ET.parse(src / "konosuba.modinfo")
            for file in manifest.findall(f"./{phase}Actions/UpdateDatabase/File"):
                db.executescript((src / file.text).read_text("utf8"))
            if name == "Configuration":
                portraits = dict(
                    db.execute(
                        "SELECT LeaderType,Portrait FROM Players WHERE CivilizationType='CIVILIZATION_AXEL'"
                    )
                )
            else:
                mana = db.execute("""
                    SELECT ResourceClassType, Frequency, SeaFrequency, Accumulate, StockpileCap
                    FROM Resources JOIN Resource_Consumption USING(ResourceType)
                    WHERE ResourceType='RESOURCE_KS_MANA'
                """).fetchone()
                if mana != ("RESOURCECLASS_STRATEGIC", 0, 0, 1, 1):
                    raise ValueError(f"Unexpected mana resource settings: {mana}")
                check_chomusuke(db)
                defense = dict(
                    db.execute("""SELECT DistrictType, printf('%d/%d/%d', HitPoints, ZOC, CityStrengthModifier)
                        FROM Districts WHERE DistrictType IN ('DISTRICT_ADVENTURERS_GUILD','DISTRICT_ENCAMPMENT')""")
                )
                if len(defense) != 2 or len(set(defense.values())) != 1:
                    raise ValueError(f"Guild and Encampment defense differ: {defense}")
                mages = db.execute("""
                    SELECT u.UnitType, r.ReplacesUnitType, u.PrereqTech, u.MandatoryObsoleteTech, u.Combat, u.RangedCombat
                    FROM Units u JOIN UnitReplaces r ON r.CivUniqueUnitType=u.UnitType
                    JOIN TypeTags t ON t.Type=u.UnitType AND t.Tag='CLASS_KS_CRIMSON_MAGE'
                    LEFT JOIN UnitUpgrades g ON g.Unit=u.UnitType
                    WHERE g.Unit IS NULL AND u.CanEarnExperience=0 AND u.PromotionClass='PROMOTION_CLASS_RANGED' AND u.BaseMoves=3 AND u.Range=3
                    AND u.BaseSightRange=3 AND u.CanTrain=1 AND u.StrategicResource IS NULL
                    AND u.TraitType='TRAIT_KS_UNIT_CRIMSON_MAGE' ORDER BY u.Combat
                """).fetchall()
                if mages != [
                    (
                        "UNIT_CRIMSON_MAGE_I",
                        "UNIT_CROSSBOWMAN",
                        "TECH_MACHINERY",
                        "TECH_BALLISTICS",
                        25,
                        46,
                    ),
                    (
                        "UNIT_CRIMSON_MAGE_II",
                        "UNIT_FIELD_CANNON",
                        "TECH_BALLISTICS",
                        "TECH_ADVANCED_BALLISTICS",
                        45,
                        66,
                    ),
                    (
                        "UNIT_CRIMSON_MAGE",
                        "UNIT_MACHINE_GUN",
                        "TECH_ADVANCED_BALLISTICS",
                        None,
                        65,
                        91,
                    ),
                ]:
                    raise ValueError(f"Unexpected Crimson Mage tiers: {mages}")
                check_thieves(db)
                missing = db.execute("""
                    SELECT CivilizationType FROM Civilizations
                    WHERE StartingCivilizationLevelType='CIVILIZATION_LEVEL_FULL_CIV'
                    EXCEPT SELECT CivilizationType FROM CivilizationTraits
                    JOIN Units USING(TraitType) WHERE UnitType='UNIT_CRIMSON_MAGE'
                """).fetchall()
                effects = db.execute("""
                    SELECT DISTINCT m.ModifierId FROM TraitModifiers t JOIN Units u USING(TraitType)
                    JOIN Modifiers m USING(ModifierId) WHERE u.UnitType='UNIT_CRIMSON_MAGE'
                """).fetchall()
                if missing or len(effects) != 3:
                    raise ValueError(f"Crimson Mage access: missing={missing}, effects={effects}")
                cecily = db.execute("""
                    SELECT GreatPersonClassType, UnitType, AvailableInTimeline, GenerateDuplicateIndividuals, PseudoYieldType
                    FROM GreatPersonIndividuals JOIN GreatPersonClasses USING(GreatPersonClassType)
                    WHERE GreatPersonIndividualType='GREAT_PERSON_INDIVIDUAL_CECILY'
                """).fetchone()
                if cecily != (
                    "GREAT_PERSON_CLASS_KS_CECILY",
                    "UNIT_GREAT_PROPHET",
                    0,
                    0,
                    "PSEUDOYIELD_GPP_PROPHET",
                ):
                    raise ValueError(f"Unexpected Cecily recruitment settings: {cecily}")
                excluded = db.execute("""
                    SELECT GreatPersonClassType FROM ExcludedGreatPersonClasses
                    JOIN LeaderTraits USING(TraitType) WHERE LeaderType='LEADER_AQUA'
                """).fetchall()
                if excluded != [("GREAT_PERSON_CLASS_PROPHET",)]:
                    raise ValueError(f"Unexpected Aqua exclusions: {excluded}")
                print("Crimson Mage access and Cecily recruitment OK")
                loading = dict(
                    db.execute("""SELECT cl.LeaderType, li.ForegroundImage FROM CivilizationLeaders cl
                JOIN Leaders l USING(LeaderType) JOIN LoadingInfo li USING(LeaderType)
                JOIN Civilizations c USING(CivilizationType)
                JOIN CityNames cn ON cn.CivilizationType=c.CivilizationType AND cn.CityName=cl.CapitalName
                WHERE c.CivilizationType='CIVILIZATION_AXEL' AND c.StartingCivilizationLevelType='CIVILIZATION_LEVEL_FULL_CIV'
                AND li.LeaderText='LOC_LOADING_INFO_'||cl.LeaderType""")
                )
                scenes = {
                    row[0]
                    for row in db.execute(
                        "SELECT Type FROM DiplomacyInfo WHERE BackgroundImage IS NOT NULL AND Type IN (SELECT LeaderType FROM CivilizationLeaders WHERE CivilizationType='CIVILIZATION_AXEL')"
                    )
                }
                if scenes != loading.keys():
                    raise ValueError(f"Missing diplomacy scene: {loading.keys() - scenes}")
                if len(loading) != 4 or loading.keys() != portraits.keys():
                    raise ValueError(f"Capital or leader screen mismatch: {loading} vs {portraits}")
                if (src / "Textures").exists():
                    for image in [*loading.values(), *portraits.values()]:
                        if not image or not (src / "Textures/Leaders" / image).is_file():
                            raise ValueError(f"Missing leader portrait: {image}")
                abilities = db.execute("""SELECT TraitType FROM Traits
                    WHERE InternalOnly=0 AND Name IS NOT NULL AND Description IS NOT NULL
                    AND (TraitType IN (SELECT TraitType FROM LeaderTraits WHERE LeaderType IN
                    (SELECT LeaderType FROM CivilizationLeaders WHERE CivilizationType='CIVILIZATION_AXEL'))
                    OR TraitType IN (SELECT TraitType FROM CivilizationTraits WHERE CivilizationType='CIVILIZATION_AXEL'))
                    EXCEPT SELECT TraitType FROM Units
                    EXCEPT SELECT TraitType FROM Buildings
                    EXCEPT SELECT TraitType FROM Districts
                    EXCEPT SELECT TraitType FROM Improvements""").fetchall()
                from .content.builder import base, traits

                if {a for (a,) in abilities} != {base, *traits}:
                    raise ValueError(f"Hidden loading screen abilities: {abilities}")
                print("Leader screens, traits and capital names OK", list(loading))
        errors = set(db.execute("pragma foreign_key_check")) - before
        for table, num, parent, k in sorted(errors)[:10]:
            print(
                table, parent, db.execute(f"select * from {table} where rowid=?", (num,)).fetchone()
            )
        if errors:
            raise ValueError(f"{len(errors)} new foreign key errors")
        custom_governors = src is None or (src / "KS_Governors.sql").exists()
        expected = (
            {"Players": 4, "PlayerItems": 8}
            if name == "Configuration"
            else {
                "CivilizationLeaders": 4,
                "Governors": 6 if custom_governors else 0,
                "GovernorPromotions": 36 if custom_governors else 0,
                "Projects": 6,
                "KS_Relics": 6,
            }
        )
        for table, count in expected.items():
            condition = {
                "Governors": "GovernorType IN ('GOVERNOR_WIZ','GOVERNOR_VANIR','GOVERNOR_IRIS','GOVERNOR_YUNYUN','GOVERNOR_CHRIS','GOVERNOR_LUNA')",
                "GovernorPromotions": "GovernorPromotionType IN (SELECT GovernorPromotion FROM GovernorPromotionSets JOIN Governors USING(GovernorType) WHERE TraitType='TRAIT_CIVILIZATION_WONDERFUL_WORLD')",
                "Projects": "ProjectType in (select Value from ModifierArguments where ModifierId like 'KS_%' and Name='ProjectType')",
                "KS_Relics": "1",
            }.get(table, "CivilizationType='CIVILIZATION_AXEL'")
            actual = db.execute(f"select count(*) from {table} where {condition}").fetchone()[0]
            if actual != count:
                raise ValueError(f"{table}: expected {count}, got {actual}")
        if name == "Gameplay" and src is not None:
            targets = moments.objects(custom_governors)
            for key in targets:
                texture = db.execute(
                    "SELECT Texture FROM MomentIllustrations WHERE MomentIllustrationType=? "
                    "AND MomentDataType=? AND GameDataType=?",
                    (*moments.illustration(key), key),
                ).fetchone()
                if not texture or not texture[0]:
                    raise ValueError(f"Missing historic moment illustration: {key}")
            print("Historic moment illustrations OK", len(targets))
        if name == "Gameplay" and custom_governors:
            check_governors(db, src)
        print(name, "OK", expected)
        db.close()
