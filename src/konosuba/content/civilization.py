import itertools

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
        "[NEWLINE]盗贼替代侦察兵、散兵、游骑兵和特种部队，随科技自动成长。所有文明均以三阶红魔族法师分别替代弩手、野战加农炮和机关枪队。",
        "All cities gain +100% [ICON_Production] Production toward constructing and repairing buildings and +3 [ICON_Amenities] Amenities. Unlocks 6 unique Governors."
        "[NEWLINE]The Adventurers Guild replaces the Encampment. The Tavern replaces the Entertainment Complex."
        "[NEWLINE]Thieves replace the entire recon line and scale with technology. Three tiers of Crimson Mages replace the Crossbowman, Field Cannon and Machine Gun for all civilizations.",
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
    register_units()


# One recruitment template per stock unit (UnitReplaces has a single-column primary key).
# Earlier units stay on the map. Their strength bonuses are the differences between rows.
THIEVES = (
    ("UNIT_AXEL_THIEF", "UNIT_SCOUT", None, 14, 20, 1),
    ("UNIT_AXEL_THIEF_SKIRMISHER", "UNIT_SKIRMISHER", "TECH_MACHINERY", 20, 30, 1),
    ("UNIT_AXEL_THIEF_RANGER", "UNIT_RANGER", "TECH_RIFLING", 45, 60, 1),
    ("UNIT_AXEL_THIEF_SPEC_OPS", "UNIT_SPEC_OPS", "TECH_PLASTICS", 60, 65, 2),
)


def register_thieves():
    thief = "UNIT_AXEL_THIEF"
    thief_trait = item_trait(thief, base)
    thief_class = "PROMOTION_CLASS_AXEL_THIEF"
    kind(thief_class, "PROMOTION_CLASS")
    row(
        "UnitPromotionClasses",
        PromotionClassType=thief_class,
        Name=loc(thief_class, "盗贼", "Thief"),
    )
    row("Tags", Tag="CLASS_KS_THIEF", Vocabulary="ABILITY_CLASS")
    row("TypeTags", Type="ABILITY_KS_THIEF", Tag="CLASS_KS_THIEF")
    for i, (unit, src, tech, combat, ranged, distance) in enumerate(THIEVES):
        kind(unit, "UNIT")
        icon(unit, "UNITS", 19)
        icon(unit + "_PORTRAIT", "UNIT_PORTRAITS", 17)
        entry(
            unit,
            "盗贼",
            "Thief",
            "阿克塞尔特色侦察单位，替代侦察兵、散兵、游骑兵和特种部队。拥有 5 点 [ICON_Movement] 移动力和 3 格视野。研究机械、膛线和塑料后，已有盗贼自动成长，远程战斗力从 20 依次升至 30、60、65。塑料还解锁空降，射程从 1 增至 2。[NEWLINE]隐身，无视树林和丘陵移动惩罚，掠夺只需 1 点移动力。攻击敌方单位时有 40% 概率偷取 20 [ICON_Gold] 金币，访问部落村庄额外获得 25 [ICON_Gold] 金币。",
            "Axel recon unit replacing the Scout, Skirmisher, Ranger and Spec Ops. 5 Movement and 3 Sight. Machinery, Rifling and Plastics automatically raise Ranged Strength from 20 to 30, 60 and 65 respectively. Plastics grants Paradrop and increases Range from 1 to 2.[NEWLINE]Stealth. Ignores Woods and Hills penalties. Pillaging costs 1 Movement. Attacks have a 40% chance to steal 20 [ICON_Gold] Gold. +25 [ICON_Gold] Gold from Tribal Villages.",
        )
        next_tech = THIEVES[i + 1][2] if i + 1 < len(THIEVES) else None
        obsolete = f"'{next_tech}'" if next_tech else "NULL"
        sql(f"""INSERT INTO Units (UnitType,Name,Description,TraitType,Cost,BaseMoves,BaseSightRange,
            Combat,RangedCombat,Maintenance,CanTrain,PurchaseYield,Range,Domain,FormationClass,
            PromotionClass,ZoneOfControl,AdvisorType,PrereqTech,MandatoryObsoleteTech)
            SELECT '{unit}','LOC_{unit}_NAME','LOC_{unit}_DESCRIPTION','{thief_trait}',Cost,5,3,
            {combat},{ranged},Maintenance,1,PurchaseYield,{distance},Domain,FormationClass,
            '{thief_class}',0,AdvisorType,PrereqTech,{obsolete}
            FROM Units WHERE UnitType='{src}'""")
        sql(f"""INSERT INTO UnitReplaces (CivUniqueUnitType,ReplacesUnitType)
            SELECT '{unit}','{src}' FROM Units WHERE UnitType='{unit}'""")
        for tag in ("CLASS_RECON", "CLASS_REVEAL_STEALTH", "CLASS_MOBILE_RANGED", "CLASS_KS_THIEF"):
            row("TypeTags", Type=unit, Tag=tag)
        for ai in ("UNITAI_EXPLORE", "UNITTYPE_LAND_COMBAT", "UNITTYPE_RANGED"):
            sql(
                f"INSERT INTO UnitAiInfos (UnitType,AiType) SELECT '{unit}','{ai}' FROM Units WHERE UnitType='{unit}'"
            )

    def ability(key, modifier):
        name = "ABILITY_KS_THIEF_" + key
        kind(name, "ABILITY")
        row(
            "UnitAbilities",
            UnitAbilityType=name,
            Name="LOC_UNIT_AXEL_THIEF_NAME",
            Description="LOC_UNIT_AXEL_THIEF_DESCRIPTION",
            Inactive=1,
        )
        row("TypeTags", Type=name, Tag="CLASS_KS_THIEF")
        row("UnitAbilityModifiers", UnitAbilityType=name, ModifierId=modifier)

    def effect(key, typ, amount, condition=None):
        mid = "KS_THIEF_" + key
        row(
            "Modifiers",
            ModifierId=mid,
            ModifierType="MODIFIER_UNIT_ADJUST_" + typ,
            SubjectRequirementSetId=condition,
        )
        row("ModifierArguments", ModifierId=mid, Name="Amount", Value=amount)
        if condition:
            row(
                "ModifierStrings",
                ModifierId=mid,
                Context="Preview",
                Text=loc(
                    mid + "_PREVIEW",
                    f"{amount:+} 盗贼科技成长",
                    f"{amount:+} Thief technology bonus",
                ),
            )
        ability(key, mid)

    attack = group("THIEF_ATTACK", req("THIEF_ATTACK", "PLAYER_IS_ATTACKING"))
    for old, new in itertools.pairwise(THIEVES):
        key = new[1].removeprefix("UNIT_")
        defense = new[3] - old[3]
        ranged = new[4] - old[4]
        effect(key, "BASE_COMBAT_STRENGTH", defense)
        effect(key + "_ATTACK", "COMBAT_STRENGTH", ranged, attack)
        effect(key + "_REMAINDER", "COMBAT_STRENGTH", ranged - defense, attack)
    effect("RANGE", "ATTACK_RANGE", 1)
    ability("PARADROP", "SPEC_OPS_PARADROP_ABILITY")


def register_units():
    register_thieves()
    thief_class = "PROMOTION_CLASS_AXEL_THIEF"
    # Keep the original unit ID for the final tier and share one trait across the line.
    mage_trait = item_trait("UNIT_CRIMSON_MAGE", base)
    sql(f"""INSERT OR IGNORE INTO CivilizationTraits (CivilizationType,TraitType)
        SELECT CivilizationType,'{mage_trait}' FROM Civilizations
        WHERE StartingCivilizationLevelType='CIVILIZATION_LEVEL_FULL_CIV'""")
    mages = [
        (
            "UNIT_CRIMSON_MAGE_I",
            "UNIT_CROSSBOWMAN",
            "I",
            "弩手",
            "Crossbowman",
            "机械",
            "Machinery",
            25,
            46,
        ),
        (
            "UNIT_CRIMSON_MAGE_II",
            "UNIT_FIELD_CANNON",
            "II",
            "野战加农炮",
            "Field Cannon",
            "弹道学",
            "Ballistics",
            45,
            66,
        ),
        (
            "UNIT_CRIMSON_MAGE",
            "UNIT_MACHINE_GUN",
            "III",
            "机关枪队",
            "Machine Gun",
            "高级弹道学",
            "Advanced Ballistics",
            65,
            91,
        ),
    ]
    row("Tags", Tag="CLASS_KS_CRIMSON_MAGE", Vocabulary="ABILITY_CLASS")
    row("TypeTags", Type="ABILITY_KS_MAGE", Tag="CLASS_KS_CRIMSON_MAGE")
    for t, src, tier, original, original_en, tech, tech_en, combat, ranged in mages:
        kind(t, "UNIT")
        icon(t, "UNITS", 83)
        icon(t + "_PORTRAIT", "UNIT_PORTRAITS_2", 17)
        entry(
            t,
            f"红魔族法师 {tier}",
            f"Crimson Mage {tier}",
            f"所有文明共享的远程单位，替代{original}，由{tech}解锁。移动力、射程和视野均为 3。拥有 {ranged} 点 [ICON_Ranged] 远程战斗力与 {combat} 点近战防御，无视树林与丘陵移动惩罚。主动攻击时 +5 [ICON_Strength] 战斗力，防御时 -5 [ICON_Strength] 战斗力。每次击杀敌方单位额外获得 15 点 [ICON_Culture] 文化值。惠惠击杀文明或城邦单位时有 20% 概率恢复爆裂魔力。",
            f"Replaces the {original_en} for all civilizations. Unlocked by {tech_en}. 3 Movement, 3 Range, 3 Sight, {ranged} [ICON_Ranged] Ranged Strength, {combat} Melee Strength. Ignores Woods and Hills penalties. +5 [ICON_Strength] Combat Strength when attacking, -5 when defending. Gains 15 [ICON_Culture] Culture per kill. Megumin has a 20% chance to recharge Explosion Mana when defeating a civilization or city-state unit.",
        )
        row("TypeTags", Type=t, Tag="CLASS_KS_CRIMSON_MAGE")
        sql(f"""INSERT INTO Units (UnitType,Name,Description,TraitType,Cost,BaseMoves,BaseSightRange,
            Combat,RangedCombat,Maintenance,CanTrain,PurchaseYield,Range,Domain,FormationClass,
            PromotionClass,PrereqTech,StrategicResource,ZoneOfControl,AdvisorType)
            SELECT '{t}','LOC_{t}_NAME','LOC_{t}_DESCRIPTION','{mage_trait}',Cost,3,3,
            {combat},{ranged},Maintenance,1,PurchaseYield,3,Domain,FormationClass,
            PromotionClass,PrereqTech,StrategicResource,ZoneOfControl,AdvisorType
            FROM Units WHERE UnitType='{src}'""")

    for t, src, *_ in mages:
        for table, field, col in [
            ("TypeTags", "Type", "Tag"),
            ("UnitAiInfos", "UnitType", "AiType"),
        ]:
            sql(
                f"INSERT INTO {table} ({field},{col}) SELECT '{t}',{col} FROM {table} WHERE {field}='{src}'"
            )
        row("UnitReplaces", CivUniqueUnitType=t, ReplacesUnitType=src)
        # The game resolves each base upgrade target through UnitReplaces for its owner.
        sql(
            f"INSERT INTO UnitUpgrades (Unit,UpgradeUnit) SELECT '{t}',UpgradeUnit FROM UnitUpgrades WHERE Unit='{src}'"
        )
    thief_promos = [
        (
            "PROMOTION_KS_THIEF_EAGLE_EYE",
            1,
            1,
            "鹰眼",
            "Eagle Eye",
            "视野可穿透树林与雨林。攻击陆地单位时 +5 [ICON_Strength] 战斗力。",
            "See through Woods and Rainforest. +5 [ICON_Strength] Combat Strength when attacking land units.",
            ["SENTRY_SEE_THROUGH_FEATURES", "VOLLEY_BONUS_VS_LAND_UNITS"],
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
            "+1 视野范围。攻击陆地和海军单位时 +7 [ICON_Strength] 战斗力。",
            "+1 Sight range. +7 [ICON_Strength] Combat Strength when attacking land and naval units.",
            ["SPYGLASS_BONUS_SIGHT", "ARROW_STORM_BONUS_VS_LAND_AND_SEA_UNITS"],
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
    mage_req = req("MAGE_UNIT", "UNIT_TAG_MATCHES", Tag="CLASS_KS_CRIMSON_MAGE")
    entry(
        "ABILITY_KS_MAGE",
        "机动施法",
        "Mobile Casting",
        "无视树林与丘陵移动惩罚。",
        "Ignores Woods and Hills movement penalties.",
    )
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
        label = ab if ab == "ABILITY_KS_MAGE" else unit_t
        row(
            "UnitAbilities",
            UnitAbilityType=ab,
            Name="LOC_" + label + "_NAME",
            Description="LOC_" + label + "_DESCRIPTION",
            Inactive=1,
        )
        for ref in refs:
            row("UnitAbilityModifiers", UnitAbilityType=ab, ModifierId=ref)
        mod(
            mage_trait if unit_t == "UNIT_CRIMSON_MAGE" else base,
            "PLAYER_UNITS_GRANT_ABILITY",
            condition=group(
                ab,
                mage_req
                if ab == "ABILITY_KS_MAGE"
                else req(ab, "UNIT_TAG_MATCHES", Tag="CLASS_KS_THIEF"),
            ),
            AbilityType=ab,
        )
    for inv, n in [(0, 5), (1, -5)]:
        k = "MAGE_ATK_" + str(inv)
        mod(
            mage_trait,
            "PLAYER_UNITS_ADJUST_COMBAT_STRENGTH",
            n,
            group(k, mage_req, req(k, "PLAYER_IS_ATTACKING", inv)),
        )
