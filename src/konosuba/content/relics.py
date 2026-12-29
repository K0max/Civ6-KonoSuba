from . import builder as db
from .builder import base, bonus, cc, group, kind, loc, mod, req, row, scripts, sql, water


def register():
    db.section = "Relics"
    effects = {
        "DEBT": "A:-2",
        "BANQUET": "A:3",
        "EXHAUST": "PRODUCTION%:-35 SCIENCE%:-35 CULTURE%:-35 D:-6",
        "PURIFY": "GOLD%:-10",
        "CHARITY": "L:8",
        "RESOLVE": "",
        "COVERT": "",
        "CAP": "A:-1",
        "WAR": "A:-1",
        "HOME": "A:1 CULTURE:2",
        "FISH": "FOOD:1",
        "DEFEND": "PRODUCTION%:20",
        "YUNYUN_SOLO": "SCIENCE%:20",
        "ERIS_DEVOTION": "FAITH%:100",
        "VANIR_VIS": "",
        "IRIS_IDOL": "CULTURE%:5",
        "IRIS_PRESSURE": "L:-2",
        "CHRIS_SPY_CAP": "",
        "LUNA_GUILD": "GOLD:2 A:1",
        "LUNA_EMPIRE": "GOLD%:5 PRODUCTION%:5 CULTURE%:5",
        "LUNA_NO_WW": "PRODUCTION%:20 GOLD%:20",
        "MANSION_CAP": "",
        "AXIS_NUISANCE": "",
    }
    for i in range(1, 6):
        effects["FRIEND" + str(i)] = f"PRODUCTION%:{4 * i} SCIENCE%:{4 * i} CULTURE%:{4 * i}"
        effects["AXIS_HQ_" + str(i)] = ""
    for code, cn, en, vals, tour in [
        (
            "RELIC_AXIS_SOAP",
            "阿克西斯教的肥皂与入教书",
            "Axis Church Soap and Enrollment Form",
            "FAITH:6",
            4,
        ),
        ("RELIC_CHUNCHUNMARU", "圣剑「啾啾丸」", "Chunchunmaru", "CULTURE:3 FAITH:2 GOLD:2 A:1", 6),
        ("RELIC_MEGUMIN_EYEPATCH", "惠惠的眼罩", "Megumin's Eyepatch", "CULTURE:5", 10),
        ("RELIC_CHRIS_PANTIES", "克里斯的胖次", "Chris's Panties", "GOLD:4", 12),
        (
            "RELIC_WIZ_JUNK",
            "维兹魔道具店的神奇废品",
            "Wiz's Magical Junk",
            "SCIENCE:3 CULTURE:2",
            4,
        ),
        ("RELIC_VANIR_MASK", "巴尼尔的假面", "Vanir's Mask", "FAITH:3 GOLD:4", 8),
    ]:
        effects[code] = vals
        loc("KS_" + code, cn, en)
        row("KS_Relics", Code=code, Name="LOC_KS_" + code, Tourism=tour)
    scripts[db.section].insert(
        0,
        "CREATE TABLE KS_Relics (Code TEXT PRIMARY KEY, Name TEXT NOT NULL, Tourism INTEGER NOT NULL);",
    )
    is_cc = group("IS_CITY_CENTER", req("IS_CITY_CENTER", "DISTRICT_TYPE_MATCHES", DistrictType=cc))
    for key, vals in effects.items():
        b = "BUILDING_KS_" + key
        kind(b, "BUILDING")
        row(
            "Buildings",
            BuildingType=b,
            Name="LOC_KS_" + key
            if key
            in [
                "RELIC_AXIS_SOAP",
                "RELIC_CHUNCHUNMARU",
                "RELIC_MEGUMIN_EYEPATCH",
                "RELIC_CHRIS_PANTIES",
                "RELIC_WIZ_JUNK",
                "RELIC_VANIR_MASK",
            ]
            else "LOC_" + base + "_NAME",
            Cost=1,
            InternalOnly=1,
            PrereqDistrict=cc,
        )
        bonus(b, vals)
    for code, tour in [
        ("RELIC_AXIS_SOAP", 4),
        ("RELIC_CHUNCHUNMARU", 6),
        ("RELIC_MEGUMIN_EYEPATCH", 10),
        ("RELIC_CHRIS_PANTIES", 12),
        ("RELIC_WIZ_JUNK", 4),
        ("RELIC_VANIR_MASK", 8),
    ]:
        mod("BUILDING_KS_" + code, "CITY_DISTRICTS_ADJUST_TOURISM_CHANGE", tour, is_cc)
    mod("BUILDING_KS_RELIC_AXIS_SOAP", "SINGLE_CITY_RELIGION_PRESSURE", 15)
    mod(
        base,
        "PLAYER_ADD_DIPLO_VISIBILITY",
        1,
        group(
            "HAS_VANIR_MASK",
            req(
                "HAS_VANIR_MASK", "PLAYER_HAS_BUILDING", BuildingType="BUILDING_KS_RELIC_VANIR_MASK"
            ),
        ),
        Source="SOURCE_TRAIT",
        SourceType="DIPLO_SOURCE_ALL_NAMES",
    )
    mod(
        base,
        "PLAYER_ADJUST_EXTRA_FAVOR_PER_TURN",
        -1,
        group(
            "HAS_CHRIS_PANTIES",
            req(
                "HAS_CHRIS_PANTIES",
                "PLAYER_HAS_BUILDING",
                BuildingType="BUILDING_KS_RELIC_CHRIS_PANTIES",
            ),
        ),
    )
    mod(
        base,
        "PLAYER_ADJUST_WAR_WEARINESS",
        -50,
        group(
            "HAS_RESOLVE",
            req("HAS_RESOLVE", "PLAYER_HAS_BUILDING", BuildingType="BUILDING_KS_RESOLVE"),
        ),
        Overall=1,
    )
    mod(
        base,
        "PLAYER_ADJUST_WAR_WEARINESS",
        -100,
        group(
            "HAS_BANQUET",
            req("HAS_BANQUET", "PLAYER_HAS_BUILDING", BuildingType="BUILDING_KS_BANQUET"),
        ),
        Overall=1,
    )
    mod("BUILDING_KS_ERIS_DEVOTION", "SINGLE_CITY_RELIGION_PRESSURE", 100)
    mod(
        base,
        "PLAYER_ADD_DIPLO_VISIBILITY",
        1,
        group(
            "HAS_VANIR_VIS",
            req("HAS_VANIR_VIS", "PLAYER_HAS_BUILDING", BuildingType="BUILDING_KS_VANIR_VIS"),
        ),
        Source="SOURCE_TRAIT",
        SourceType="DIPLO_SOURCE_ALL_NAMES",
    )
    mod(
        base,
        "PLAYER_GRANT_SPY",
        1,
        group(
            "HAS_CHRIS_SPY_CAP",
            req(
                "HAS_CHRIS_SPY_CAP",
                "PLAYER_HAS_BUILDING",
                BuildingType="BUILDING_KS_CHRIS_SPY_CAP",
            ),
        ),
    )
    # Global AI diplomatic opinion reactions to Aqua's HQs, Forced Conversion, and Megumin's Daily Practice
    for i in range(1, 6):
        hq_set = group(
            f"DIPLO_AXIS_HQ_{i}",
            "REQUIRES_PLAYERS_HAVE_MET",
            "REQUIRES_MAJOR_CIV_OPPONENT",
            req(
                f"DIPLO_AXIS_HQ_{i}", "PLAYER_HAS_BUILDING", BuildingType=f"BUILDING_KS_AXIS_HQ_{i}"
            ),
        )
        mod(
            "TRAIT_LEADER_MAJOR_CIV",
            "PLAYER_DIPLOMACY_SIMPLE_MODIFIER",
            condition=hq_set,
            InitialValue=-3,
            MessageThrottle=20,
            SimpleModifierDescription=loc(
                f"DIPLO_MOD_AXIS_HQ_{i}",
                f"（阿克西斯教团总部令人头疼 #{i}）",
                f"(Annoyed by Axis Church Headquarters #{i})",
            ),
            StatementKey=loc(
                f"DIPLO_STMT_AXIS_HQ_{i}",
                "你们的阿克西斯教团总部越建越多，传教士每天都在我边境敲门，真是烦透了！",
                "Your Axis Church Headquarters keep multiplying and your zealots won't stop knocking on our borders!",
            ),
        )
    nuisance_set = group(
        "DIPLO_AXIS_NUISANCE",
        "REQUIRES_PLAYERS_HAVE_MET",
        "REQUIRES_MAJOR_CIV_OPPONENT",
        req("DIPLO_AXIS_NUISANCE", "PLAYER_HAS_BUILDING", BuildingType="BUILDING_KS_AXIS_NUISANCE"),
    )
    mod(
        "TRAIT_LEADER_MAJOR_CIV",
        "PLAYER_DIPLOMACY_SIMPLE_MODIFIER",
        condition=nuisance_set,
        InitialValue=-5,
        MessageThrottle=20,
        SimpleModifierDescription=loc(
            "DIPLO_MOD_AXIS_NUISANCE",
            "（反感你近期到处强行塞入教申请书）",
            "(Offended by your recent forced conversion campaign)",
        ),
        StatementKey=loc(
            "DIPLO_STMT_AXIS_NUISANCE",
            "管管你的信徒！别再强行往我们国民手里塞阿克西斯教入教申请书了！",
            "Control your followers! Stop shoving Axis Church enrollment forms into our citizens' hands!",
        ),
    )
    # Follow the operation list of the active ruleset, including expansion missions.
    sql("""INSERT INTO BuildingModifiers (BuildingType, ModifierId)
        SELECT 'BUILDING_KS_COVERT', ModifierId FROM PolicyModifiers
        JOIN Modifiers USING (ModifierId)
        WHERE PolicyType='POLICY_MACHIAVELLIANISM'
        AND ModifierType='MODIFIER_PLAYER_UNITS_ADJUST_SPY_OPERATION_TIME'""")
    def_only = group("DEF_ONLY", "KS_REQ_DEF")
    for ab, mid, mtype, cond, args in [
        (
            "ABILITY_KS_DEBT",
            "KS_DEBT_STRENGTH",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": -3},
        ),
        (
            "ABILITY_KS_FROST",
            "KS_FROST_MOVES",
            "MODIFIER_PLAYER_UNIT_ADJUST_MOVEMENT",
            None,
            {"Amount": -1},
        ),
        (
            "ABILITY_KS_WIZ_AURA",
            "KS_WIZ_AURA_DEF",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            def_only,
            {"Amount": 5},
        ),
        (
            "ABILITY_KS_EXCALIBUR",
            "KS_EXCALIBUR_STR",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": 5},
        ),
        (
            "ABILITY_KS_LIGHT_MAGIC",
            "KS_LIGHT_MAGIC_STR",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": 7},
        ),
        (
            "ABILITY_KS_THIEF_GUILD",
            "KS_THIEF_GUILD_SPY",
            "MODIFIER_PLAYER_UNIT_ADJUST_SPY_OPERATION_CHANCE",
            None,
            {"Amount": 2, "Offensive": 1},
        ),
        (
            "ABILITY_KS_VANIR_DEBUFF",
            "KS_VANIR_DEBUFF_STR",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": -3},
        ),
        (
            "ABILITY_KS_ERIS_SPEED",
            "KS_ERIS_SPEED_MOVES",
            "MODIFIER_PLAYER_UNIT_ADJUST_MOVEMENT",
            None,
            {"Amount": 1},
        ),
        (
            "ABILITY_KS_CHOMUSUKE4_DEBUFF",
            "KS_CHOMUSUKE4_STR",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": -5},
        ),
        (
            "ABILITY_KS_CHOMUSUKE_SLEEP",
            "KS_CHOMUSUKE_SLEEP_MOVES",
            "MODIFIER_PLAYER_UNIT_ADJUST_MOVEMENT",
            None,
            {"Amount": -10},
        ),
        (
            "ABILITY_KS_CHOMUSUKE_STR_1",
            "KS_CHOMUSUKE_STR_1",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": 1},
        ),
        (
            "ABILITY_KS_CHOMUSUKE_STR_2",
            "KS_CHOMUSUKE_STR_2",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": 2},
        ),
        (
            "ABILITY_KS_CHOMUSUKE_STR_4",
            "KS_CHOMUSUKE_STR_4",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": 4},
        ),
        (
            "ABILITY_KS_CHOMUSUKE_STR_8",
            "KS_CHOMUSUKE_STR_8",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": 8},
        ),
        (
            "ABILITY_KS_CHOMUSUKE_STR_16",
            "KS_CHOMUSUKE_STR_16",
            "MODIFIER_UNIT_ADJUST_COMBAT_STRENGTH",
            None,
            {"Amount": 16},
        ),
    ]:
        if ab.startswith("ABILITY_KS_CHOMUSUKE_STR_"):
            amount = args["Amount"]
            row(
                "ModifierStrings",
                ModifierId=mid,
                Context="Preview",
                Text=loc(
                    mid + "_PREVIEW",
                    f"+{amount} [ICON_Strength] 魔力吞噬",
                    f"+{amount} [ICON_Strength] Soul Devouring",
                ),
            )
        kind(ab, "ABILITY")
        row(
            "UnitAbilities",
            UnitAbilityType=ab,
            Name="LOC_" + (water if ab == "ABILITY_KS_DEBT" else base) + "_NAME",
            Description="LOC_" + (water if ab == "ABILITY_KS_DEBT" else base) + "_DESCRIPTION",
            Inactive=1,
        )
        row(
            "Modifiers",
            ModifierId=mid,
            ModifierType=mtype,
            SubjectRequirementSetId=cond,
        )
        for k, v in args.items():
            row("ModifierArguments", ModifierId=mid, Name=k, Value=v)
        row("UnitAbilityModifiers", UnitAbilityType=ab, ModifierId=mid)
    kind("ABILITY_KS_IRIS_PILLAGE", "ABILITY")
    row(
        "UnitAbilities",
        UnitAbilityType="ABILITY_KS_IRIS_PILLAGE",
        Name="LOC_GOVERNOR_IRIS_4_NAME",
        Description="LOC_GOVERNOR_IRIS_4_DESCRIPTION",
        Inactive=1,
    )
    row(
        "UnitAbilityModifiers",
        UnitAbilityType="ABILITY_KS_IRIS_PILLAGE",
        ModifierId="DEPREDATION_BONUS_ADVANCED_PILLAGING",
    )
    for mid, mtype in [
        ("KS_IRIS_PILLAGE_IMP", "MODIFIER_PLAYER_ADJUST_IMPROVEMENT_PILLAGE"),
        ("KS_IRIS_PILLAGE_DIST", "MODIFIER_PLAYER_ADJUST_DISTRICT_PILLAGE"),
    ]:
        row("Modifiers", ModifierId=mid, ModifierType=mtype)
        row("ModifierArguments", ModifierId=mid, Name="Amount", Value=50)
        row("UnitAbilityModifiers", UnitAbilityType="ABILITY_KS_IRIS_PILLAGE", ModifierId=mid)
    row(
        "ProjectCompletionModifiers",
        ProjectType="PROJECT_KAZUMA_STEAL_TRAINING",
        ModifierId="KS_GRANT_SPY",
    )
    row(
        "Modifiers",
        ModifierId="KS_GRANT_SPY",
        ModifierType="MODIFIER_PLAYER_GRANT_SPY",
        RunOnce=1,
        Permanent=1,
    )
    row("ModifierArguments", ModifierId="KS_GRANT_SPY", Name="Amount", Value=1)
