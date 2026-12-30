from . import builder as db
from . import moments
from .builder import base, bonus, entry, group, icon, kind, loc, mod, req, row, sql


def register():
    db.section = "Civ"

    def dynamic(name, effect):
        kind("MODIFIER_KS_" + name, "MODIFIER")
        row(
            "DynamicModifiers",
            ModifierType="MODIFIER_KS_" + name,
            CollectionType="COLLECTION_OWNER",
            EffectType="EFFECT_" + effect,
        )

    dynamic("PROJECTS", "ADJUST_ALL_PROJECTS_PRODUCTION")
    dynamic("WONDERS", "ADJUST_WONDER_PRODUCTION")
    kind("MODIFIER_KS_CITY_DISTRICT_YIELD", "MODIFIER")
    row(
        "DynamicModifiers",
        ModifierType="MODIFIER_KS_CITY_DISTRICT_YIELD",
        CollectionType="COLLECTION_CITY_DISTRICTS",
        EffectType="EFFECT_ADJUST_DISTRICT_YIELD_CHANGE",
    )

    db.section = "Governors"
    governors = [
        (
            "WIZ",
            "维兹",
            "Wiz",
            "THE_DEFENDER",
            [
                ("店主的日常", "Shopkeeper's Routine", "GOLD%:-10 D:5"),
                ("魔法道具大甩卖", "Magic Item Clearance", "GOLD:-10 SCIENCE:8 CULTURE:8"),
                ("破产边缘的执着", "On the Brink of Bankruptcy", ""),
                ("诅咒水晶与寒冰结界", "Cursed Crystal and Ice Barrier", "D:5"),
                ("不死之身", "Undying", ""),
                ("昔日的最强巫妖", "The Once-Mighty Lich", "D:5"),
            ],
        ),
        (
            "VANIR",
            "巴尼尔",
            "Vanir",
            "THE_MERCHANT",
            [
                ("恶魔商人", "Devil Merchant", "GOLD%:30"),
                ("看穿一切的微笑", "All-Seeing Smile", ""),
                ("黑心商会的独占", "Unscrupulous Monopoly", ""),
                ("品尝绝望与不满", "A Taste of Despair", ""),
                ("地狱公爵的契约", "Duke of Hell's Pact", ""),
                ("巴尼尔的玩具箱", "Vanir's Toy Box", ""),
            ],
        ),
        (
            "IRIS",
            "爱丽丝",
            "Iris",
            "THE_AMBASSADOR",
            [
                ("王室特派员", "Royal Envoy", "L:10 CULTURE%:15 A:1"),
                ("贝尔泽尔格的荣耀", "Glory of Belzerg", "W:30"),
                ("向往冒险的王女", "A Princess Longing for Adventure", ""),
                ("王族剑术（随手屠龙）", "Royal Swordsmanship", ""),
                ("兄长的阴招", "Big Brother's Dirty Tricks", ""),
                ("国民的偶像", "The People's Idol", "A:1"),
            ],
        ),
        (
            "YUNYUN",
            "芸芸",
            "Yunyun",
            "THE_EDUCATOR",
            [
                ("红魔族正常人", "Ordinary Crimson Demon", "SCIENCE%:20"),
                ("独自一人的生日派对", "Birthday Party for One", ""),
                ("红魔族首席的自觉", "Pride of the Top Student", ""),
                ("友谊的便当", "Lunchbox of Friendship", ""),
                ("复合魔法精通", "Composite Magic Mastery", "D:4"),
                ("光线魔法", "Light Magic", "P:40"),
            ],
        ),
        (
            "CHRIS",
            "克里斯",
            "Chris",
            "THE_CARDINAL",
            [
                ("盗贼与祭司", "Thief and Priest", "FAITH%:20 GOLD%:10"),
                ("银发盗贼团", "Silver-Haired Thieves", ""),
                ("神器回收计划", "Sacred Artifact Recovery", ""),
                ("垫子什么的才没有！", "No Padding Here!", "A:2 L:6"),
                ("厄里斯的加护", "Blessing of Eris", "FAITH:4 GOLD:10"),
                (
                    "女神的幸运",
                    "Goddess of Luck",
                    "FOOD%:10 PRODUCTION%:10 GOLD%:10 SCIENCE%:10 CULTURE%:10 FAITH%:10",
                ),
            ],
        ),
        (
            "LUNA",
            "露娜",
            "Luna",
            "THE_RESOURCE_MANAGER",
            [
                ("公会看板娘", "Guild Receptionist", "GOLD%:15 PRODUCTION%:15"),
                ("紧抓钱袋不放", "Tight Grip on the Purse", ""),
                ("通缉令与黑名单", "Wanted Posters & Blacklist", "L:4"),
                ("红魔童工清理委托", "Crimson Demon Bounty Desk", "P:30"),
                ("全年无休的社畜", "Year-Round Workaholic", ""),
                ("深夜酒友与公会的掌控者", "Late-Night Drinking Buddy", ""),
            ],
        ),
    ]
    extra = {
        "WIZ0": (
            "就职城市 -10% [ICON_Gold] 金币产出，防御战斗力 +5，城市远程攻击力 +4。每座非隐藏建筑每回合提供 +1 [ICON_Culture] 文化值，最多 +8。",
            "-10% [ICON_Gold] Gold, +5 City Defense Strength and +4 City Ranged Strike Strength here. Gain +1 [ICON_Culture] Culture per non-internal building each turn, up to +8.",
        ),
        "WIZ1": (
            "就职城市每回合 -10 [ICON_Gold] 金币，+8 [ICON_Science] 科技值、+8 [ICON_Culture] 文化值与 +3 [ICON_GreatMerchant] 大商人点数。",
            "-10 [ICON_Gold] Gold, +8 [ICON_Science] Science, +8 [ICON_Culture] Culture, and +3 [ICON_GreatMerchant] Great Merchant points per turn in this city.",
        ),
        "WIZ2": (
            "就职城市商业中心相邻加成 +100%，用 [ICON_Gold] 金币购买任意建筑与单位的费用 -25%。",
            "+100% Commercial Hub adjacency bonus and -25% [ICON_Gold] Gold cost to purchase buildings and units in this city.",
        ),
        "WIZ3": (
            "就职城市防御战斗力 +5，建筑与改良设施完全免疫自然灾害损坏；进入本城领土及相邻 1 单元格的敌方单位每回合损失 10 点生命值且 -1 [ICON_Movement] 移动力。",
            "+5 City Defense Strength and prevents natural disaster damage. Hostile units in or adjacent to this city's territory lose 10 HP each turn and suffer -1 [ICON_Movement] Movement.",
        ),
        "WIZ4": (
            "就职城市被围攻时依然每回合回复 10 点城防生命值；驻守本城及相邻 1 单元格的友军每回合额外回复 10 点生命值。",
            "This city heals 10 defense HP per turn even while under siege, and friendly units stationed in or adjacent to this city heal +10 HP per turn.",
        ),
        "WIZ5": (
            "就职城市防御战斗力 +5，城市远程攻击力 +3；处于防御战争期间，本城及 3 单元格内所有己方单位防御时 +5 [ICON_Strength] 战斗力。首次就职并拥有此晋升时定向获得遗物“维兹魔道具店的神奇废品”。",
            "+5 City Defense Strength and +3 City Ranged Strike Strength. During a defensive war, friendly units within 3 tiles of this city gain +5 [ICON_Strength] Combat Strength when defending. Grants Wiz's Magical Junk once established.",
        ),
        "VANIR0": (
            "就职城市 +30% [ICON_Gold] 金币产出；巴尼尔就职期间帝国获得 +1 外交能见度。",
            "+30% [ICON_Gold] Gold in this city, and +1 Diplomatic Visibility while established.",
        ),
        "VANIR1": (
            "就职城市商业中心相邻加成 +150%；从本城出发或经过本城的国际 [ICON_TradeRoute] 贸易路线额外提供 +6 [ICON_Gold] 金币与 +2 [ICON_Science] 科技值。",
            "+150% Commercial Hub adjacency bonus. International [ICON_TradeRoute] Trade Routes starting from or foreign routes passing through this city provide +6 [ICON_Gold] Gold and +2 [ICON_Science] Science.",
        ),
        "VANIR2": (
            "就职城市用 [ICON_Gold] 金币购买单位与建筑的费用 -25%，每回合额外提供 +6 [ICON_GreatMerchant] 大商人点数。",
            "-25% [ICON_Gold] Gold cost to purchase units and buildings in this city, and +6 [ICON_GreatMerchant] Great Merchant points per turn.",
        ),
        "VANIR3": (
            "就职城市每缺少 1 点 [ICON_Amenities] 宜居度，每回合获得 +6 [ICON_Gold] 金币和 +2 [ICON_Culture] 文化值，最多计算 3 点。帝国因厌战每损失 1 点宜居度，额外获得 +2 [ICON_Gold] 金币，最多计算 5 点。",
            "Gain +6 [ICON_Gold] Gold and +2 [ICON_Culture] Culture per missing [ICON_Amenities] Amenity here (up to 3), plus +2 [ICON_Gold] Gold per Amenity lost to war weariness across your empire (up to 5) each turn.",
        ),
        "VANIR4": (
            "敌方间谍在本城行动等级 -3，且进入本城领土的敌方单位 -3 [ICON_Strength] 战斗力。",
            "Enemy Spies operate 3 levels lower here, and hostile units in this city's territory suffer -3 [ICON_Strength] Combat Strength.",
        ),
        "VANIR5": (
            "首次就职并拥有此晋升时获得遗物“巴尼尔的假面”。本城每建成一座奇观，获得 200 [ICON_Gold] 金币、15 [ICON_GreatMerchant] 大商人点数和一次随机尤里卡或鼓舞。完成商业中心项目仅获得 50 [ICON_Gold] 金币和 5 [ICON_GreatMerchant] 大商人点数。",
            "Grants Vanir’s Mask once established. Wonders completed here grant 200 [ICON_Gold] Gold, 15 [ICON_GreatMerchant] Great Merchant points and a random Eureka or Inspiration. Commercial Hub projects grant only 50 [ICON_Gold] Gold and 5 [ICON_GreatMerchant] Great Merchant points.",
        ),
        "IRIS0": (
            "就职城市额外 +10 忠诚度、+15% [ICON_Culture] 文化值和 +1 [ICON_Amenities] 宜居度。",
            "This city gains +10 Loyalty per turn, +15% [ICON_Culture] Culture and +1 [ICON_Amenities] Amenity.",
        ),
        "IRIS1": (
            "就职城市建造奇观时 +30% [ICON_Production] 生产力，本城著作、艺术品与音乐巨作产出的 [ICON_Tourism] 旅游业绩 +50%。",
            "+30% [ICON_Production] Production toward Wonders and +50% [ICON_Tourism] Tourism from Great Works of Writing, Art, and Music in this city.",
        ),
        "IRIS2": (
            "每个正式盟友或宗主城邦每回合提供 +2 [ICON_Culture] 文化值、+2 [ICON_Science] 科技值和 +2 [ICON_Gold] 金币，最多计算 5 个。",
            "Each Ally or city-state under your suzerainty grants +2 [ICON_Culture] Culture, +2 [ICON_Science] Science and +2 [ICON_Gold] Gold per turn. Counts up to 5 combined.",
        ),
        "IRIS3": (
            "就职城市训练的近战、重骑兵与攻城单位出生自带 +30 经验值，并永久获得 +5 [ICON_Strength] 战斗力。",
            "Melee, heavy cavalry, and siege units trained in this city start with +30 XP and permanently gain +5 [ICON_Strength] Combat Strength.",
        ),
        "IRIS4": (
            "就职城市训练的陆地单位掠夺仅消耗 1 点 [ICON_Movement] 移动力且掠夺收益 +50%，攻击敌方单位时有 20% 概率顺手偷窃 15 [ICON_Gold] 金币。",
            "Land units trained in this city spend only 1 [ICON_Movement] Movement to pillage, gain +50% pillage yields, and have a 20% chance on attack to steal 15 [ICON_Gold] Gold.",
        ),
        "IRIS5": (
            "就职城市额外 +1 [ICON_Amenities] 宜居度，帝国其他城市 +5% [ICON_Culture] 文化值。6 格内其他主要文明的城市每回合 -2 忠诚度。城邦不受影响，多个爱丽丝的效果不叠加。",
            "+1 [ICON_Amenities] Amenity here and +5% [ICON_Culture] Culture in your other cities. Cities of other major civilizations within 6 tiles lose 2 Loyalty per turn. Excludes city-states and does not stack with other copies of Iris.",
        ),
        "YUNYUN0": (
            "就职城市 +20% [ICON_Science] 科技值，本城学院区域直接 +4 [ICON_Science] 科技值。",
            "+20% [ICON_Science] Science in this city, and +4 [ICON_Science] Science to its Campus district.",
        ),
        "YUNYUN1": (
            "就职城市每回合 +3 [ICON_GreatScientist] 大科学家点数，且本城不会因负 [ICON_Amenities] 宜居度损失科技值产出。",
            "+3 [ICON_GreatScientist] Great Scientist points per turn in this city, and offsets [ICON_Science] Science loss from negative [ICON_Amenities] Amenities.",
        ),
        "YUNYUN2": (
            "就职城市建造学院建筑时 +40% [ICON_Production] 生产力，且图书馆、大学与研究实验室的维护费全免（等价返还金币）。",
            "+40% [ICON_Production] Production toward Campus buildings in this city, and refunds full [ICON_Gold] Gold maintenance of Library, University, and Research Lab.",
        ),
        "YUNYUN3": (
            "帝国每与 1 个其他主要文明宣布友谊或结盟，就职城市 +4% [ICON_Science] 科技值、[ICON_Culture] 文化值与 [ICON_Production] 生产力（最高 +20%）。",
            "+4% [ICON_Science] Science, [ICON_Culture] Culture, and [ICON_Production] Production in this city for each Declared Friend or Ally (up to +20%).",
        ),
        "YUNYUN4": (
            "就职城市防御战斗力 +4；本城每拥有学院、圣地或剧院广场，每回合额外提供 +2 [ICON_Science] 科技值与 +2 [ICON_Faith] 信仰值。",
            "+4 City Defense Strength. Grants +2 [ICON_Science] Science and +2 [ICON_Faith] Faith per turn for each Campus, Holy Site, or Theater Square in this city.",
        ),
        "YUNYUN5": (
            "就职城市执行所有城市项目时 +40% [ICON_Production] 生产力；驻守本城及 2 单元格内的己方远程与攻城单位 +7 [ICON_Strength] 战斗力。",
            "+40% [ICON_Production] Production toward all city projects in this city. Friendly ranged and siege units within 2 tiles gain +7 [ICON_Strength] Combat Strength.",
        ),
        "CHRIS0": (
            "敌方间谍在就职城市的行动等级 -2，且本城 +20% [ICON_Faith] 信仰值与 +10% [ICON_Gold] 金币产出。",
            "Enemy Spies operate 2 levels below normal in this city, with +20% [ICON_Faith] Faith and +10% [ICON_Gold] Gold.",
        ),
        "CHRIS1": (
            "就职城市招募的间谍初始获得 1 次免费晋升，且执行进攻性间谍任务时额外提升 2 级行动等级。",
            "Spies trained in this city start with 1 free promotion and operate 2 levels higher on offensive missions.",
        ),
        "CHRIS2": (
            "就职期间帝国间谍容量 +1；每次间谍任务完成时额外获得 +100 [ICON_Gold] 金币与 +30 [ICON_Culture] 文化值。",
            "+1 Spy capacity while established; completing a Spy mission grants +100 [ICON_Gold] Gold and +30 [ICON_Culture] Culture.",
        ),
        "CHRIS3": (
            "就职城市 +2 [ICON_Amenities] 宜居度、每回合 +6 忠诚度；若本城主流宗教为厄里斯教，本城 +100% [ICON_Faith] 信仰值产出且宗教传播压力 +100%。",
            "+2 [ICON_Amenities] Amenities and +6 Loyalty per turn in this city. If Eris Church is the majority religion here, +100% [ICON_Faith] Faith and +100% religious pressure.",
        ),
        "CHRIS4": (
            "就职城市每回合 +4 [ICON_Faith] 信仰值与 +10 [ICON_Gold] 金币；位于本城领土内的友军 +1 [ICON_Movement] 移动力。",
            "+4 [ICON_Faith] Faith and +10 [ICON_Gold] Gold per turn in this city; friendly units within this city's territory gain +1 [ICON_Movement] Movement.",
        ),
        "CHRIS5": (
            "就职城市建筑与改良设施完全免疫自然灾害破坏，建造与修复建筑速度 +50%，且本城全部基础产出 +10%。",
            "Prevents natural disaster damage to buildings and improvements, +50% building construction/repair speed, and +10% to all yields in this city.",
        ),
        "LUNA0": (
            "可派遣至城邦（视作 2 名使者）。就职于己方城市时 +15% [ICON_Gold] 金币与 +15% [ICON_Production] 生产力；若本城建成冒险者公会，其基础金币与宜居度产出翻倍（额外 +2 [ICON_Gold] 金币、+1 [ICON_Amenities] 宜居度）。",
            "Can be assigned to a City-State (acts as 2 Envoys). In your own city, +15% [ICON_Gold] Gold and +15% [ICON_Production] Production, and doubles the base Gold and Amenity yields of an Adventurers Guild here.",
        ),
        "LUNA1": (
            "就职城市用 [ICON_Gold] 金币购买单位与建筑的费用 -25%；本城市中心 6 单元格范围内清除蛮族哨站或击杀蛮族的公会讨伐赏金翻倍（×2）。",
            "-25% [ICON_Gold] Gold cost to purchase units and buildings here, and doubles Adventurers Guild barbarian bounties within 6 tiles of this city.",
        ),
        "LUNA2": (
            "就职城市每回合 +4 忠诚度，敌方间谍在本城行动等级 -3；位于本城领土内的敌方单位 -1 [ICON_Movement] 移动力且 -3 [ICON_Strength] 战斗力。",
            "+4 Loyalty per turn and enemy Spies operate 3 levels lower here; hostile units in this city's territory suffer -1 [ICON_Movement] Movement and -3 [ICON_Strength] Combat Strength.",
        ),
        "LUNA3": (
            "就职城市执行城市项目与建造区域时 +30% [ICON_Production] 生产力；本城每有 1 点过剩 [ICON_Amenities] 宜居度，每回合额外提供 +2 [ICON_Gold] 金币与 +2 [ICON_Culture] 文化值。",
            "+30% [ICON_Production] Production toward projects and districts here; each surplus [ICON_Amenities] Amenity grants +2 [ICON_Gold] Gold and +2 [ICON_Culture] Culture per turn.",
        ),
        "LUNA4": (
            "就职城市建造建筑时 +40% [ICON_Production] 生产力，每回合额外提供 +4 [ICON_GreatMerchant] 大商人点数与 +4 [ICON_GreatEngineer] 大工程师点数；本城存在厌战情绪时自动补偿生产力与金币产出。",
            "+40% [ICON_Production] Production toward buildings here, +4 [ICON_GreatMerchant] Great Merchant and +4 [ICON_GreatEngineer] Great Engineer points per turn, and offsets Production and Gold loss from war weariness.",
        ),
        "LUNA5": (
            "派遣至城邦时额外视作 +2 名使者（累计 4 名），并每回合提供 +1 外交支持；全帝国所有拥有冒险者公会的城市 +5% [ICON_Gold] 金币、[ICON_Production] 生产力与 [ICON_Culture] 文化值。",
            "Acts as +2 additional Envoys in a City-State (4 total) and provides +1 Diplomatic Favor per turn; +5% [ICON_Gold] Gold, [ICON_Production] Production, and [ICON_Culture] Culture in all cities with an Adventurers Guild.",
        ),
    }
    markers = {
        "GOVERNOR_WIZ_0",
        "GOVERNOR_WIZ_3",
        "GOVERNOR_WIZ_4",
        "GOVERNOR_WIZ_5",
        "GOVERNOR_VANIR_0",
        "GOVERNOR_VANIR_3",
        "GOVERNOR_VANIR_4",
        "GOVERNOR_VANIR_5",
        "GOVERNOR_IRIS_2",
        "GOVERNOR_IRIS_5",
        "GOVERNOR_YUNYUN_1",
        "GOVERNOR_YUNYUN_3",
        "GOVERNOR_YUNYUN_4",
        "GOVERNOR_YUNYUN_5",
        "GOVERNOR_CHRIS_2",
        "GOVERNOR_CHRIS_3",
        "GOVERNOR_CHRIS_4",
        "GOVERNOR_LUNA_0",
        "GOVERNOR_LUNA_1",
        "GOVERNOR_LUNA_2",
        "GOVERNOR_LUNA_3",
        "GOVERNOR_LUNA_4",
        "GOVERNOR_LUNA_5",
    }
    layout = [(0, 1, []), (1, 0, [0]), (2, 0, [1]), (1, 2, [0]), (2, 2, [3]), (3, 1, [2, 4])]
    # Historic moments concatenate ShortTitle and Name in Chinese.
    titles = {
        "WIZ": ("魔道具店主", "Magic Item Shopkeeper"),
        "VANIR": ("大恶魔", "Archdevil"),
        "IRIS": ("王女", "Princess"),
        "YUNYUN": ("红魔族法师", "Crimson Demon Mage"),
        "CHRIS": ("盗贼", "Thief"),
        "LUNA": ("公会接待员", "Guild Receptionist"),
    }
    for key, zh, en, src, skills in governors:
        g = "GOVERNOR_" + key
        kind(g, "GOVERNOR")
        moments.fallbacks[g] = "GOVERNOR_" + src
        loc(g, zh, en)
        short_title = loc(g + "_SHORT_TITLE", *titles[key])
        assign_cs = 1 if key == "LUNA" else 0
        sql(
            f"INSERT INTO Governors (GovernorType,Name,Description,Title,ShortTitle,IdentityPressure,TransitionStrength,AssignCityState,Image,PortraitImage,PortraitImageSelected,TraitType) SELECT '{g}','LOC_{g}','LOC_{g}_0_DESCRIPTION','LOC_{g}_0_NAME','{short_title}',8,125,{assign_cs},Image,PortraitImage,PortraitImageSelected,'{base}' FROM Governors WHERE GovernorType='GOVERNOR_{src}'"
        )
        for i, ((title, eng, vals), (level, col, parents)) in enumerate(zip(skills, layout)):
            t = g + "_" + str(i)
            kind(t, "GOVERNOR_PROMOTION")
            icon(t, "PROJECTS", 15)
            row(
                "GovernorPromotions",
                GovernorPromotionType=t,
                **entry(t, title, eng, *extra[key + str(i)]),
                Level=level,
                Column=col,
                BaseAbility=int(i == 0),
            )
            row("GovernorPromotionSets", GovernorType=g, GovernorPromotion=t)
            for j in parents:
                row(
                    "GovernorPromotionPrereqs",
                    GovernorPromotionType=t,
                    PrereqGovernorPromotion=g + "_" + str(j),
                )
            bonus(t, vals)
            if t in markers:
                mod(t, "SINGLE_CITY_ADJUST_PROPERTY", 1, Key="KS_" + t)

    # Wiz
    mod("GOVERNOR_WIZ_0", "CITY_ADJUST_CITY_COMBAT_BONUS", 4)
    mod(
        "GOVERNOR_WIZ_1",
        "SINGLE_CITY_ADJUST_GREAT_PERSON_POINT",
        3,
        GreatPersonClassType="GREAT_PERSON_CLASS_MERCHANT",
    )
    mod(
        "GOVERNOR_WIZ_2",
        "CITY_DISTRICTS_ADJUST_YIELD_MODIFIER",
        100,
        "DISTRICT_IS_COMMERCIAL_HUB",
        YieldType="YIELD_GOLD",
    )
    mod("GOVERNOR_WIZ_2", "SINGLE_CITY_ADJUST_ALL_BUILDINGS_PURCHASE_COST", 25)
    mod("GOVERNOR_WIZ_2", "SINGLE_CITY_ADJUST_ALL_UNITS_PURCHASE_COST", 25, IncludeCivilian=1)
    mod("GOVERNOR_WIZ_3", "GOVERNOR_ADJUST_PREVENET_STRUCTURAL_DAMAGE", Prevent="true")
    mod("GOVERNOR_WIZ_4", "CITY_ADJUST_SIEGE_PROTECTION", Protected=1)
    mod("GOVERNOR_WIZ_5", "CITY_ADJUST_CITY_COMBAT_BONUS", 3)

    # Vanir
    mod(
        "GOVERNOR_VANIR_1",
        "CITY_DISTRICTS_ADJUST_YIELD_MODIFIER",
        150,
        "DISTRICT_IS_COMMERCIAL_HUB",
        YieldType="YIELD_GOLD",
    )
    for y, amt in [("GOLD", 6), ("SCIENCE", 2)]:
        mod(
            "GOVERNOR_VANIR_1",
            "SINGLE_CITY_ADJUST_TRADE_ROUTE_YIELD_FOR_INTERNATIONAL",
            amt,
            YieldType="YIELD_" + y,
        )
        mod(
            "GOVERNOR_VANIR_1",
            "CITY_ADJUST_YIELD_FROM_FOREIGN_TRADE_ROUTES_PASSING_THROUGH",
            amt,
            YieldType="YIELD_" + y,
        )
    mod("GOVERNOR_VANIR_2", "SINGLE_CITY_ADJUST_ALL_BUILDINGS_PURCHASE_COST", 25)
    mod("GOVERNOR_VANIR_2", "SINGLE_CITY_ADJUST_ALL_UNITS_PURCHASE_COST", 25, IncludeCivilian=1)
    mod(
        "GOVERNOR_VANIR_2",
        "SINGLE_CITY_ADJUST_GREAT_PERSON_POINT",
        6,
        GreatPersonClassType="GREAT_PERSON_CLASS_MERCHANT",
    )
    mod("GOVERNOR_VANIR_4", "CITY_ADJUST_SPY_BONUS", 3)

    # Iris
    for gw in ("WRITING", "SCULPTURE", "PORTRAIT", "LANDSCAPE", "RELIGIOUS", "MUSIC"):
        mod(
            "GOVERNOR_IRIS_1",
            "SINGLE_CITY_ADJUST_TOURISM",
            GreatWorkObjectType="GREATWORKOBJECT_" + gw,
            ScalingFactor=150,
        )
    iris_req = group(
        "EXCALIBUR_CLASS",
        req("EX_MELEE", "UNIT_PROMOTION_CLASS_MATCHES", UnitPromotionClass="PROMOTION_CLASS_MELEE"),
        req(
            "EX_HCAV",
            "UNIT_PROMOTION_CLASS_MATCHES",
            UnitPromotionClass="PROMOTION_CLASS_HEAVY_CAVALRY",
        ),
        req(
            "EX_SIEGE",
            "UNIT_PROMOTION_CLASS_MATCHES",
            UnitPromotionClass="PROMOTION_CLASS_SIEGE",
        ),
        anyof=True,
    )
    mod("GOVERNOR_IRIS_3", "CITY_TRAINED_UNITS_ADJUST_GRANT_EXPERIENCE", 30, iris_req)
    mod(
        "GOVERNOR_IRIS_3",
        "SINGLE_CITY_GRANT_ABILITY_FOR_TRAINED_UNITS",
        condition=iris_req,
        AbilityType="ABILITY_KS_EXCALIBUR",
    )
    mod(
        "GOVERNOR_IRIS_4",
        "SINGLE_CITY_GRANT_ABILITY_FOR_TRAINED_UNITS",
        AbilityType="ABILITY_KS_IRIS_PILLAGE",
    )
    # Yunyun
    mod(
        "GOVERNOR_YUNYUN_0",
        "KS_CITY_DISTRICT_YIELD",
        4,
        "DISTRICT_IS_CAMPUS",
        YieldType="YIELD_SCIENCE",
    )
    mod(
        "GOVERNOR_YUNYUN_1",
        "SINGLE_CITY_ADJUST_GREAT_PERSON_POINT",
        3,
        GreatPersonClassType="GREAT_PERSON_CLASS_SCIENTIST",
    )
    for bld, maint in [
        ("BUILDING_LIBRARY", 1),
        ("BUILDING_UNIVERSITY", 2),
        ("BUILDING_RESEARCH_LAB", 3),
    ]:
        mod("GOVERNOR_YUNYUN_2", "SINGLE_CITY_ADJUST_BUILDING_PRODUCTION", 40, BuildingType=bld)
        mod(
            "GOVERNOR_YUNYUN_2",
            "BUILDING_YIELD_CHANGE",
            maint,
            BuildingType=bld,
            YieldType="YIELD_GOLD",
        )

    # Chris
    mod("GOVERNOR_CHRIS_0", "CITY_ADJUST_SPY_BONUS", 2)
    spy_req = group("CHRIS_SPY", req("CHRIS_SPY", "UNIT_TYPE_MATCHES", UnitType="UNIT_SPY"))
    mod("GOVERNOR_CHRIS_1", "CITY_TRAINED_UNITS_ADJUST_GRANT_EXPERIENCE", -1, spy_req)
    mod(
        "GOVERNOR_CHRIS_1",
        "SINGLE_CITY_GRANT_ABILITY_FOR_TRAINED_UNITS",
        condition=spy_req,
        AbilityType="ABILITY_KS_THIEF_GUILD",
    )
    mod("GOVERNOR_CHRIS_5", "GOVERNOR_ADJUST_PREVENET_STRUCTURAL_DAMAGE", Prevent="true")
    mod("GOVERNOR_CHRIS_5", "SINGLE_CITY_ADJUST_BUILDING_PRODUCTION_MODIFIER", 50)

    # Luna
    mod("GOVERNOR_LUNA_0", "GOVERNOR_ADJUST_CITY_ENVOYS", 2)
    mod("GOVERNOR_LUNA_1", "SINGLE_CITY_ADJUST_ALL_BUILDINGS_PURCHASE_COST", 25)
    mod("GOVERNOR_LUNA_1", "SINGLE_CITY_ADJUST_ALL_UNITS_PURCHASE_COST", 25, IncludeCivilian=1)
    mod("GOVERNOR_LUNA_2", "CITY_ADJUST_SPY_BONUS", 3)
    mod("GOVERNOR_LUNA_3", "CITY_INCREASE_DISTRICT_PRODUCTION_RATE", 30)
    mod("GOVERNOR_LUNA_4", "SINGLE_CITY_ADJUST_BUILDING_PRODUCTION_MODIFIER", 40)
    mod(
        "GOVERNOR_LUNA_4",
        "SINGLE_CITY_ADJUST_GREAT_PERSON_POINT",
        4,
        GreatPersonClassType="GREAT_PERSON_CLASS_MERCHANT",
    )
    mod(
        "GOVERNOR_LUNA_4",
        "SINGLE_CITY_ADJUST_GREAT_PERSON_POINT",
        4,
        GreatPersonClassType="GREAT_PERSON_CLASS_ENGINEER",
    )
    mod("GOVERNOR_LUNA_5", "GOVERNOR_ADJUST_CITY_ENVOYS", 2)
