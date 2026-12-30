from .builder import (
    base,
    civ,
    entry,
    group,
    guild,
    icon,
    item_trait,
    kind,
    loc,
    mod,
    religions,
    req,
    row,
    sql,
    temple,
    trait,
    water,
    yields,
)


def register():
    for t, cn, en, src in zip(
        religions,
        ["阿克西斯教", "厄里斯教"],
        ["Axis Church", "Eris Church"],
        ["BUDDHISM", "CATHOLICISM"],
    ):
        kind(t, "RELIGION")
        # ReligionScreen requests the shared atlas at 22/50/100 and a separate 270px preview.
        icon(t, "RELIGIONS", {"BUDDHISM": 1, "CATHOLICISM": 2}[src])
        icon(t, "RELIGIONS_" + src, 0)
        sql(
            f"INSERT INTO Religions (ReligionType,Name,IconString,Color) SELECT '{t}','{loc(t, cn, en)}',IconString,Color FROM Religions WHERE ReligionType='RELIGION_{src}'"
        )
    kind(civ, "CIVILIZATION")
    icon(civ, "CIVILIZATIONS", 5)
    row(
        "Civilizations",
        CivilizationType=civ,
        **entry(civ, "阿克塞尔", "Axel", "阿克塞尔", "Axel"),
        Adjective=loc(civ + "_ADJECTIVE", "阿克塞尔", "Axel"),
        StartingCivilizationLevelType="CIVILIZATION_LEVEL_FULL_CIV",
        Ethnicity="ETHNICITY_ASIAN",
    )
    trait(
        base,
        "美好的世界",
        "Wonderful World",
        "所有城市建造和修复建筑时 +100% [ICON_Production] 生产力，另获 +3 [ICON_Amenities] 宜居度。可任命 6 位专属总督。"
        "[NEWLINE]冒险者公会替代军营，酒馆替代娱乐中心。"
        "[NEWLINE]盗贼替代侦察兵。所有文明均可以红魔族法师替代机关枪队。",
        "All cities gain +100% [ICON_Production] Production toward constructing and repairing buildings and +3 [ICON_Amenities] Amenities. Unlocks 6 unique Governors."
        "[NEWLINE]The Adventurers Guild replaces the Encampment. The Tavern replaces the Entertainment Complex."
        "[NEWLINE]The Thief replaces the Scout. The Crimson Mage replaces the Machine Gun for all civilizations.",
    )
    row("CivilizationTraits", CivilizationType=civ, TraitType=base)
    mod(base, "PLAYER_CITIES_ADJUST_POLICY_AMENITY", 3)
    mod(base, "PLAYER_CITIES_ADJUST_BUILDING_PRODUCTION_MODIFIER", 100)
    cities = [
        ("阿克塞尔", "Axel"),
        ("阿尔坎雷蒂亚", "Alcanretia"),
        ("红魔族之里", "Crimson Demon Village"),
        ("贝尔泽尔格王都", "Belzerg Capital"),
        ("阿克塞尔郊外", "Axel Outskirts"),
        ("艾尔罗德", "Elroad"),
        ("乌鲁克", "Uruk"),
        ("贝尔泽尔格港", "Belzerg Port"),
        ("阿尔坎雷蒂亚温泉街", "Alcanretia Hot Springs"),
        ("无头骑士之城", "Beldia's Castle"),
        ("机动要塞毁灭者遗址", "Destroyer Ruins"),
        ("红魔族学院", "Crimson Magic Academy"),
        ("达斯提尼斯领", "Dustiness Estate"),
        ("阿克塞尔公会镇", "Axel Guild Town"),
        ("阿克西斯温泉乡", "Axis Springville"),
        ("厄里斯教大教堂", "Eris Cathedral"),
        ("巴尼尔魔道具店街", "Vanir's District"),
        ("王城郊外", "Royal Outskirts"),
    ]
    for i, (zh, en) in enumerate(cities):
        row(
            "CityNames",
            CivilizationType=civ,
            CityName=loc("KS_CITY_" + str(i), zh, en),
            SortIndex=i,
        )
    sql(
        f"INSERT INTO CivilizationCitizenNames (CivilizationType,CitizenName,Female,Modern) SELECT '{civ}',CitizenName,Female,Modern FROM CivilizationCitizenNames WHERE CivilizationType='CIVILIZATION_CHINA'"
    )
    tavern = "DISTRICT_AXEL_TAVERN"
    replaces = {"ENCAMPMENT": "军营", "ENTERTAINMENT_COMPLEX": "娱乐中心", "HOLY_SITE": "圣地"}
    for d, src, owner, cn, en, y, idx in [
        (guild, "ENCAMPMENT", base, "冒险者公会", "Adventurers Guild", "GOLD", 3),
        (tavern, "ENTERTAINMENT_COMPLEX", base, "酒馆", "Tavern", "GOLD", 7),
        (temple, "HOLY_SITE", water, "阿克西斯教团总部", "Axis Church Headquarters", "FAITH", 1),
    ]:
        loc(
            "KS_LOADING_" + d,
            "替代" + replaces[src] + "的特色区域",
            "Replaces the " + src.replace("_", " ").title(),
        )
        kind(d, "DISTRICT")
        icon(d, "DISTRICTS", idx)
        entry(
            d,
            cn,
            en,
            "冒险者公会替代军营，建造所需的 [ICON_Production] 生产力更少。[NEWLINE][NEWLINE]继承军营防御与军事训练职能，建成后提供 +2 [ICON_Gold] 金币、+1 [ICON_Amenities] 宜居度与 1 个专属遗物收藏位，且本城用 [ICON_Gold] 金币购买军事单位费用 -50%。与市中心相邻时 +1 [ICON_Gold] 金币，每相邻 2 个区域 +1 [ICON_Gold] 金币。市中心 5 单元格内清除蛮族哨站奖励 +50 [ICON_Gold] 金币、+15 [ICON_Culture] 文化值与 +15 [ICON_Science] 科技值；击杀蛮族单位奖励 +15 [ICON_Gold] 金币并回复 15 点生命值（露娜左 L1 可翻倍）。首座冒险者公会建成时，免费获得圣剑「啾啾丸」。[NEWLINE]每次发掘文物有 30% 概率额外获得一件尚未收藏或预留的专属遗物。槽位已满时暂存，定向奖励优先入藏。"
            if d == guild
            else "酒馆替代娱乐中心，建造所需的 [ICON_Production] 生产力更少。[NEWLINE][NEWLINE]建成后提供 +2 [ICON_Amenities] 宜居度、+2 [ICON_Gold] 金币、+2 [ICON_Food] 食物与 +1 [ICON_Culture] 文化值。每相邻 1 个市中心或冒险者公会额外提供 +2 [ICON_Gold] 金币与 +1 [ICON_Culture] 文化值。作为阿库娅“大宴会艺：花鸟风月”项目的前置区域。"
            if d == tavern
            else "阿克西斯教团总部替代圣地，仅限阿库娅建造，所需的 [ICON_Production] 生产力更少。总部及其内部建筑免受自然灾害破坏。[NEWLINE][NEWLINE]建成后提供 +2 [ICON_Faith] 信仰值与 1 个专属遗物收藏位，并使本城向外释放的宗教传播压力 +100%。每处相邻山脉或自然奇观 +2 [ICON_Faith] 信仰值；每处相邻河流或树林 +1 [ICON_Faith] 信仰值。解锁城市项目“强行入教推广”。",
            "The Adventurers Guild replaces the Encampment and costs less to build. It retains the Encampment’s defenses and military training facilities.[NEWLINE][NEWLINE]Provides +2 [ICON_Gold] Gold, +1 [ICON_Amenities] Amenity, 1 unique relic slot, and -50% [ICON_Gold] Gold cost to purchase military units in this city. +1 [ICON_Gold] Gold from an adjacent City Center and +1 [ICON_Gold] Gold for every 2 adjacent districts. Clearing a Barbarian Outpost within 5 tiles grants +50 [ICON_Gold] Gold, +15 [ICON_Culture] Culture, and +15 [ICON_Science] Science; defeating a Barbarian unit grants +15 [ICON_Gold] Gold and heals 15 HP. Completing your first Adventurers Guild grants Chunchunmaru for free.[NEWLINE]Each excavated artifact has a 30% chance to grant an extra unique relic not already held or pending. If all slots are full, the relic waits. Targeted rewards take priority."
            if d == guild
            else "The Tavern replaces the Entertainment Complex and costs less to build.[NEWLINE][NEWLINE]Provides +2 [ICON_Amenities] Amenities, +2 [ICON_Gold] Gold, +2 [ICON_Food] Food, and +1 [ICON_Culture] Culture. +2 [ICON_Gold] Gold and +1 [ICON_Culture] Culture for each adjacent City Center or Adventurers Guild. Prerequisite district for Aqua's Nature's Beauty project."
            if d == tavern
            else "Aqua’s Axis Church Headquarters replaces the Holy Site and costs less to build. Natural disasters cannot pillage this district or its buildings.[NEWLINE][NEWLINE]Provides +2 [ICON_Faith] Faith, 1 unique relic slot, and +100% religious pressure exerted by this city. +2 [ICON_Faith] Faith for each adjacent Mountain or Natural Wonder; +1 [ICON_Faith] Faith for each adjacent River or Woods tile. Unlocks the Forced Conversion project.",
        )
        cols = "PrereqTech,PrereqCivic,RequiresPlacement,RequiresPopulation,NoAdjacentCity,Aqueduct,InternalOnly,CaptureRemovesBuildings,CaptureRemovesCityDefenses,MilitaryDomain,PlunderType,PlunderAmount,CostProgressionModel,CostProgressionParam1,Appeal,AllowsHolyCity,Maintenance,ZOC,HitPoints,CityStrengthModifier,AdvisorType"
        ent = 2 if d == tavern else 1 if d == guild else 0
        sql(
            f"INSERT INTO Districts (DistrictType,Name,Description,TraitType,Cost,Entertainment,{cols}) SELECT '{d}','LOC_{d}_NAME','LOC_{d}_DESCRIPTION','{item_trait(d, owner)}',43,{ent},{cols} FROM Districts WHERE DistrictType='DISTRICT_{src}'"
        )
        row("DistrictReplaces", CivUniqueDistrictType=d, ReplacesDistrictType="DISTRICT_" + src)
        for table, fields in [
            ("District_GreatPersonPoints", "GreatPersonClassType,PointsPerTurn"),
            (
                "District_TradeRouteYields",
                "YieldType,YieldChangeAsOrigin,YieldChangeAsDomesticDestination,YieldChangeAsInternationalDestination",
            ),
            ("District_CitizenYieldChanges", "YieldType,YieldChange"),
        ]:
            sql(
                f"INSERT INTO {table} (DistrictType,{fields}) SELECT '{d}',{fields} FROM {table} WHERE DistrictType='DISTRICT_{src}'"
            )
        if d == tavern:
            yields(
                owner,
                {"GOLD": 2, "FOOD": 2, "CULTURE": 1},
                False,
                group(d, req(d, "CITY_HAS_DISTRICT", DistrictType=d)),
            )
        else:
            yields(owner, {y: 2}, False, group(d, req(d, "CITY_HAS_DISTRICT", DistrictType=d)))
        adj = (
            [
                (
                    1,
                    2,
                    "GOLD",
                    {"OtherDistrictAdjacent": 1},
                    "+{1_num} [ICON_Gold] 金币来自每 2 个相邻区域。",
                    "+{1_num} [ICON_Gold] Gold from every 2 adjacent districts.",
                ),
                (
                    1,
                    1,
                    "GOLD",
                    {"AdjacentDistrict": "DISTRICT_CITY_CENTER"},
                    "+{1_num} [ICON_Gold] 金币来自相邻市中心。",
                    "+{1_num} [ICON_Gold] Gold from the adjacent City Center.",
                ),
            ]
            if d == guild
            else [
                (
                    2,
                    1,
                    "GOLD",
                    {"AdjacentDistrict": "DISTRICT_CITY_CENTER"},
                    "+{1_num} [ICON_Gold] 金币来自相邻市中心。",
                    "+{1_num} [ICON_Gold] Gold from the adjacent City Center.",
                ),
                (
                    1,
                    1,
                    "CULTURE",
                    {"AdjacentDistrict": "DISTRICT_CITY_CENTER"},
                    "+{1_num} [ICON_Culture] 文化值来自相邻市中心。",
                    "+{1_num} [ICON_Culture] Culture from the adjacent City Center.",
                ),
                (
                    2,
                    1,
                    "GOLD",
                    {"AdjacentDistrict": guild},
                    "+{1_num} [ICON_Gold] 金币来自相邻冒险者公会。",
                    "+{1_num} [ICON_Gold] Gold from an adjacent Adventurers Guild.",
                ),
                (
                    1,
                    1,
                    "CULTURE",
                    {"AdjacentDistrict": guild},
                    "+{1_num} [ICON_Culture] 文化值来自相邻冒险者公会。",
                    "+{1_num} [ICON_Culture] Culture from an adjacent Adventurers Guild.",
                ),
            ]
            if d == tavern
            else [
                (
                    2,
                    1,
                    "FAITH",
                    {"AdjacentNaturalWonder": 1},
                    "+{1_num} [ICON_Faith] 信仰值来自每个相邻自然奇观。",
                    "+{1_num} [ICON_Faith] Faith from each adjacent Natural Wonder.",
                ),
                (
                    1,
                    1,
                    "FAITH",
                    {"AdjacentRiver": 1},
                    "+{1_num} [ICON_Faith] 信仰值来自相邻河流。",
                    "+{1_num} [ICON_Faith] Faith from the adjacent River.",
                ),
                (
                    1,
                    1,
                    "FAITH",
                    {"AdjacentFeature": "FEATURE_FOREST"},
                    "+{1_num} [ICON_Faith] 信仰值来自每个相邻树林单元格。",
                    "+{1_num} [ICON_Faith] Faith from each adjacent Woods tile.",
                ),
            ]
            + [
                (
                    2,
                    1,
                    "FAITH",
                    {"AdjacentTerrain": "TERRAIN_" + v + "_MOUNTAIN"},
                    "+{1_num} [ICON_Faith] 信仰值来自每个相邻山脉单元格。",
                    "+{1_num} [ICON_Faith] Faith from each adjacent Mountain tile.",
                )
                for v in ["GRASS", "PLAINS", "DESERT", "TUNDRA", "SNOW"]
            ]
        )
        for j, (n, tiles, yld, rule, zh_adj, en_adj) in enumerate(adj):
            a = "KS_" + d + str(j)
            row(
                "Adjacency_YieldChanges",
                ID=a,
                Description=loc(a, zh_adj, en_adj),
                YieldType="YIELD_" + yld,
                YieldChange=n,
                TilesRequired=tiles,
                **rule,
            )
            row("District_Adjacencies", DistrictType=d, YieldChangeId=a)
    kind("MODIFIER_KS_GUILD_CHEAP_MIL", "MODIFIER")
    row(
        "DynamicModifiers",
        ModifierType="MODIFIER_KS_GUILD_CHEAP_MIL",
        CollectionType="COLLECTION_PLAYER_CITIES",
        EffectType="EFFECT_ADJUST_ALL_UNITS_PURCHASE_COST",
    )
    mod(base, "KS_GUILD_CHEAP_MIL", 50, "KS_SET_" + guild, IncludeCivilian=0)
    kind("MODIFIER_KS_CITIES_RELIGION_PRESSURE", "MODIFIER")
    row(
        "DynamicModifiers",
        ModifierType="MODIFIER_KS_CITIES_RELIGION_PRESSURE",
        CollectionType="COLLECTION_PLAYER_CITIES",
        EffectType="EFFECT_ADJUST_CITY_RELIGION_PRESSURE",
    )
    mod(
        water,
        "KS_CITIES_RELIGION_PRESSURE",
        100,
        group(
            "AXIS_HQ_PRESSURE", req("AXIS_HQ_PRESSURE", "CITY_HAS_DISTRICT", DistrictType=temple)
        ),
    )
    # Thief is exclusive to Axel. The Mage replaces the Machine Gun for all major civilizations.
    for t, src, cn, en, cost, moves, sight, strength, ranged, maint, idx, portrait, zh_d, en_d in [
        (
            "UNIT_AXEL_THIEF",
            "SCOUT",
            "盗贼",
            "Thief",
            30,
            4,
            3,
            14,
            0,
            0,
            19,
            17,
            "阿克塞尔远古时代共享特色侦察单位，替代侦察兵。拥有 4 点 [ICON_Movement] 移动力、3 格视野与 14 点 [ICON_Strength] 战斗力（0 维护费）；自带隐身潜伏特性，无视树林与丘陵移动惩罚，掠夺仅消耗 1 点 [ICON_Movement] 移动力。攻击敌方单位时有 40% 概率顺手偷窃 20 [ICON_Gold] 金币，踩踏部落村庄额外获得 +25 [ICON_Gold] 金币（可与和真能力叠加）。",
            "Axel's unique Ancient era recon unit that replaces the Scout. 4 [ICON_Movement] Movement, 3 Sight, 14 [ICON_Strength] Combat Strength, 0 maintenance. Gains Stealth, ignores Woods and Hills penalties, and spends 1 Movement to pillage. 40% chance on attack to steal 20 [ICON_Gold] Gold, and +25 extra [ICON_Gold] Gold from Tribal Villages.",
        ),
        (
            "UNIT_CRIMSON_MAGE",
            "MACHINE_GUN",
            "红魔族法师",
            "Crimson Mage",
            540,
            3,
            3,
            65,
            91,
            6,
            83,
            17,
            "所有文明共享的原子能时代远程单位，替代机关枪队，由高级弹道学解锁。移动力 3，射程 3 格。拥有 91 点 [ICON_Ranged] 远程战斗力、3 格视野与 65 点近战防御，无视树林与丘陵移动惩罚。主动攻击时 +5 [ICON_Strength] 战斗力，防御时 -5 [ICON_Strength] 战斗力；每次击杀敌方单位额外为帝国提供 +15 [ICON_Culture] 文化值（惠惠操控并击杀文明/城邦单位时有 20% 概率立即恢复爆裂魔力）。",
            "Replaces the Machine Gun for all civilizations. Unlocked by Advanced Ballistics. 3 Movement, 3 Range. 91 [ICON_Ranged] Ranged Strength, 3 Sight, 65 Melee Strength, ignores Woods and Hills penalties. +5 [ICON_Strength] Combat Strength when attacking, -5 when defending. Defeating an enemy unit grants +15 [ICON_Culture] Culture (20% chance for Megumin to recharge Explosion Mana when killing a Civ/City-State unit).",
        ),
    ]:
        kind(t, "UNIT")
        icon(t, "UNITS", idx)
        icon(
            t + "_PORTRAIT",
            "UNIT_PORTRAITS_2" if src == "MACHINE_GUN" else "UNIT_PORTRAITS",
            portrait,
        )
        entry(t, cn, en, zh_d, en_d)
        unit_trait = item_trait(t, base)
        if t == "UNIT_CRIMSON_MAGE":
            mage_trait = unit_trait
            sql(f"""INSERT OR IGNORE INTO CivilizationTraits (CivilizationType,TraitType)
                SELECT CivilizationType,'{mage_trait}' FROM Civilizations
                WHERE StartingCivilizationLevelType='CIVILIZATION_LEVEL_FULL_CIV'""")
        ucols = "Domain,FormationClass,PromotionClass,PrereqTech,StrategicResource,ZoneOfControl,AdvisorType"
        attack_range = "3" if t == "UNIT_CRIMSON_MAGE" else "Range"
        sql(
            f"INSERT INTO Units (UnitType,Name,Description,TraitType,Cost,BaseMoves,BaseSightRange,Combat,RangedCombat,Maintenance,CanTrain,PurchaseYield,Range,{ucols}) SELECT '{t}','LOC_{t}_NAME','LOC_{t}_DESCRIPTION','{unit_trait}',{cost},{moves},{sight},{strength},{ranged},{maint},1,PurchaseYield,{attack_range},{ucols} FROM Units WHERE UnitType='UNIT_{src}'"
        )
        for table, col in [("TypeTags", "Tag"), ("UnitAiInfos", "AiType")]:
            field = "Type" if table == "TypeTags" else "UnitType"
            sql(
                f"INSERT INTO {table} ({field},{col}) SELECT '{t}',{col} FROM {table} WHERE {field}='UNIT_{src}'"
            )
        row("UnitReplaces", CivUniqueUnitType=t, ReplacesUnitType="UNIT_" + src)
        sql(
            f"INSERT INTO UnitUpgrades (Unit,UpgradeUnit) SELECT '{t}',UpgradeUnit FROM UnitUpgrades WHERE Unit='UNIT_{src}'"
        )
    # Dedicated promotion class for Thief so promotions never overlap with innate abilities.
    thief_class = "PROMOTION_CLASS_AXEL_THIEF"
    kind(thief_class, "PROMOTION_CLASS")
    row(
        "UnitPromotionClasses",
        PromotionClassType=thief_class,
        Name=loc(thief_class, "盗贼", "Thief"),
    )
    sql(f"UPDATE Units SET PromotionClass='{thief_class}' WHERE UnitType='UNIT_AXEL_THIEF'")
    thief_promos = [
        (
            "PROMOTION_KS_THIEF_EAGLE_EYE",
            1,
            1,
            "鹰眼",
            "Eagle Eye",
            "视野可穿透树林与雨林。",
            "See through Woods and Rainforest.",
            ["SENTRY_SEE_THROUGH_FEATURES"],
        ),
        (
            "PROMOTION_KS_THIEF_SHADOW_STEP",
            1,
            3,
            "阴影步",
            "Shadow Step",
            "攻击后可以继续移动。",
            "Can move after attacking.",
            ["FADE_BONUS_MOVE_AFTER_ATTACKING"],
        ),
        (
            "PROMOTION_KS_THIEF_SWIFT_FOOT",
            2,
            1,
            "疾行",
            "Swift Foot",
            "+1 [ICON_Movement] 移动力。",
            "+1 [ICON_Movement] Movement.",
            ["COMMANDO_BONUS_MOVEMENT"],
        ),
        (
            "PROMOTION_KS_THIEF_SLIP_AWAY",
            2,
            3,
            "脱身术",
            "Slip Away",
            "无视敌方控制区（ZOC）且无视河流移动惩罚。",
            "Ignores Zone of Control and river crossing penalties.",
            ["IGNOREZOC_IGNORE_ZOC", "AMPHIBIOUS_BONUS_IGNORE_RIVERS"],
        ),
        (
            "PROMOTION_KS_THIEF_SPYGLASS",
            3,
            1,
            "远眺",
            "Spyglass",
            "+1 视野范围。",
            "+1 Sight range.",
            ["SPYGLASS_BONUS_SIGHT"],
        ),
        (
            "PROMOTION_KS_THIEF_BACKSTAB",
            3,
            3,
            "背刺要害",
            "Backstab",
            "在所有情况下 +20 [ICON_Strength] 战斗力。",
            "+20 [ICON_Strength] Combat Strength in all situations.",
            ["AMBUSH_INCREASED_COMBAT_STRENGTH"],
        ),
        (
            "PROMOTION_KS_THIEF_MASTER",
            4,
            2,
            "绝世神偷",
            "Master Thief",
            "防御远程攻击 +10 [ICON_Strength] 战斗力，可在中立领土额外回复生命值，并再获 +1 [ICON_Movement] 移动力。",
            "+10 [ICON_Strength] Combat Strength when defending vs ranged, heals in neutral territory, and +1 [ICON_Movement] Movement.",
            [
                "TORTOISE_DEFENSE_BONUS_VS_RANGED_COMBAT",
                "SUPPLY_FLEET_NEUTRAL_TERRITORY_HEAL",
                "COMMANDO_BONUS_MOVEMENT",
            ],
        ),
    ]
    for ptype, lvl, col, zh_n, en_n, zh_d, en_d, mods in thief_promos:
        kind(ptype, "PROMOTION")
        row(
            "UnitPromotions",
            UnitPromotionType=ptype,
            Name=loc(ptype + "_NAME", zh_n, en_n),
            Description=loc(ptype + "_DESCRIPTION", zh_d, en_d),
            Level=lvl,
            Column=col,
            PromotionClass=thief_class,
        )
        for m in mods:
            row("UnitPromotionModifiers", UnitPromotionType=ptype, ModifierId=m)
    for src_p, dst_p in [
        ("PROMOTION_KS_THIEF_EAGLE_EYE", "PROMOTION_KS_THIEF_SWIFT_FOOT"),
        ("PROMOTION_KS_THIEF_SHADOW_STEP", "PROMOTION_KS_THIEF_SLIP_AWAY"),
        ("PROMOTION_KS_THIEF_SWIFT_FOOT", "PROMOTION_KS_THIEF_SPYGLASS"),
        ("PROMOTION_KS_THIEF_SLIP_AWAY", "PROMOTION_KS_THIEF_BACKSTAB"),
        ("PROMOTION_KS_THIEF_SPYGLASS", "PROMOTION_KS_THIEF_MASTER"),
        ("PROMOTION_KS_THIEF_BACKSTAB", "PROMOTION_KS_THIEF_MASTER"),
    ]:
        row("UnitPromotionPrereqs", UnitPromotion=dst_p, PrereqUnitPromotion=src_p)
    for ab, unit_t, refs in [
        (
            "ABILITY_KS_THIEF",
            "UNIT_AXEL_THIEF",
            [
                "CAMOUFLAGE_STEALTH",
                "RANGER_IGNORE_FOREST_MOVEMENT_PENALTY",
                "ALPINE_IGNORE_HILLS_MOVEMENT_PENALTY",
                "DEPREDATION_BONUS_ADVANCED_PILLAGING",
            ],
        ),
        (
            "ABILITY_KS_MAGE",
            "UNIT_CRIMSON_MAGE",
            [
                "RANGER_IGNORE_FOREST_MOVEMENT_PENALTY",
                "ALPINE_IGNORE_HILLS_MOVEMENT_PENALTY",
            ],
        ),
    ]:
        kind(ab, "ABILITY")
        row(
            "UnitAbilities",
            UnitAbilityType=ab,
            Name="LOC_" + unit_t + "_NAME",
            Description="LOC_" + unit_t + "_DESCRIPTION",
            Inactive=1,
        )
        for ref in refs:
            row("UnitAbilityModifiers", UnitAbilityType=ab, ModifierId=ref)
        mod(
            mage_trait if unit_t == "UNIT_CRIMSON_MAGE" else base,
            "PLAYER_UNITS_GRANT_ABILITY",
            condition=group(ab, req(ab, "UNIT_TYPE_MATCHES", UnitType=unit_t)),
            AbilityType=ab,
        )
    row("Tags", Tag="CLASS_KS_CRIMSON_MAGE", Vocabulary="ABILITY_CLASS")
    for tag_target in ("UNIT_CRIMSON_MAGE", "ABILITY_KS_MAGE"):
        row("TypeTags", Type=tag_target, Tag="CLASS_KS_CRIMSON_MAGE")
    mage_req = req("MAGE_UNIT", "UNIT_TYPE_MATCHES", UnitType="UNIT_CRIMSON_MAGE")
    for inv, n in [(0, 5), (1, -5)]:
        k = "MAGE_ATK_" + str(inv)
        mod(
            mage_trait,
            "PLAYER_UNITS_ADJUST_COMBAT_STRENGTH",
            n,
            group(k, mage_req, req(k, "PLAYER_IS_ATTACKING", inv)),
        )
