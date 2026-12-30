from xml.etree import ElementTree as E

from . import builder as db
from .builder import (
    base,
    circle,
    civ,
    entry,
    fire,
    group,
    guild,
    icon,
    item_trait,
    kind,
    leaders,
    loc,
    mod,
    palette,
    religions,
    req,
    row,
    sql,
    steel,
    temple,
    trade,
    trait,
    traits,
    water,
    yields,
)


def register():
    db.section = "Leaders"
    names = [
        (
            "阿库娅",
            "Aqua",
            "阿克西斯教的奇迹与负债",
            "Miracles and Debts of the Axis Church",
            "所有城市 +15% [ICON_Faith] 信仰值、-5% [ICON_Science] 科技值。拥有淡水来源的城市 +2 [ICON_Housing] 住房与 +1 [ICON_Amenities] 宜居度；建造水渠与浴场时 +50% [ICON_Production] 生产力。开局在首都免费获得专属宗教伟人“赛西莉”用于创教，无法再招募普通大预言家。所有陆地与海军军事单位每回合额外消耗 1 [ICON_Gold] 金币维护费；国库赤字会自动转入债务账本并垫平国库，负债期间所有城市 -2 [ICON_Amenities] 宜居度、所有军事单位 -3 [ICON_Strength] 战斗力，每回合正收入的 50% 自动用于还债。[NEWLINE]阿克西斯教团总部替代圣地。解锁 3 项专属城市项目。",
            "+15% [ICON_Faith] Faith and -5% [ICON_Science] Science in all cities. Cities with fresh water gain +2 [ICON_Housing] Housing and +1 [ICON_Amenities] Amenity; +50% [ICON_Production] Production toward Aqueducts and Baths. Starts with the unique Great Prophet Cecily in the Capital to found a religion. Cannot recruit other Great Prophets. Land and naval military units cost +1 [ICON_Gold] Gold maintenance per turn; deficits move to a debt ledger (while in debt, -2 [ICON_Amenities] Amenities and -3 [ICON_Strength] Combat Strength; 50% of positive income auto-repays debt).[NEWLINE]Axis Church Headquarters replaces the Holy Site. Unlocks 3 unique city projects.",
        ),
        (
            "惠惠",
            "Megumin",
            "吾名惠惠！",
            "My Name Is Megumin!",
            "开局免费解锁 10 项魔法与爆裂科技（占星术、写作、砌砖、军事工程学、攻城术、火药、弹道学、化学、核裂变、火箭技术）；建立首都时免费获得唯一特色单位“豆之助”。所有城市 -5% [ICON_Science] 科技值，+1 [ICON_Culture] 文化值，每回合 +3 忠诚度。[NEWLINE]市中心可额外建造“爆裂魔法阵”，每回合恢复 1 点爆裂魔力（上限 1，每日一发；基础射程 12 格，爆炸半径 2 格，本城咏唱后下次半径 3 格）。",
            "Starts with 10 magic and explosive technologies unlocked (Astrology, Writing, Masonry, Military Engineering, Siege Tactics, Gunpowder, Ballistics, Chemistry, Nuclear Fission, Rocketry) and spawns the unique unit Chomusuke upon founding your [ICON_Capital] Capital. -5% [ICON_Science] Science, +1 [ICON_Culture] Culture, and +3 Loyalty per turn in all cities.[NEWLINE]Build the Explosion Magic Circle in the City Center to cast Explosion Magic once per turn (base range 12, blast radius 2 or 3 for the next cast after chanting in this city).",
        ),
        (
            "达克尼斯",
            "Darkness",
            "拉拉蒂娜的受虐美学",
            "Lalatina's Aesthetics of Masochism",
            "所有近战与重骑兵单位进攻时 -6 [ICON_Strength] 战斗力，防御时 +15 [ICON_Strength] 战斗力；上述单位每次在防御战斗中受到伤害时，立即为帝国提供 +4 [ICON_Culture] 文化值与 +4 [ICON_Faith] 信仰值（无每回合上限）。拥有冒险者公会、军营或市政广场的城市 +20% [ICON_Gold] 金币，且每回合提供 +2 外交支持。处于被宣战的防御战争期间，所有城市 +20% [ICON_Production] 生产力，帝国厌战情绪累积 -50%。[NEWLINE]达斯提尼斯十字骑士替代披甲战士。解锁专属项目“达斯提尼斯家的慈善与宴会”。",
            "Melee and heavy cavalry units suffer -6 [ICON_Strength] Combat Strength when attacking, but gain +15 [ICON_Strength] Combat Strength when defending. Whenever one of these units takes damage while defending, immediately gain +4 [ICON_Culture] Culture and +4 [ICON_Faith] Faith (no per-turn limit). Cities with an Adventurers Guild, Encampment or Government Plaza gain +20% [ICON_Gold] Gold and +2 Diplomatic Favor per turn. During a defensive war, all cities receive +20% [ICON_Production] Production and war weariness is reduced by 50%.[NEWLINE]The Dustiness Crusader replaces the Man-At-Arms. Unlocks the House Dustiness Charity Banquet project.",
        ),
        (
            "佐藤和真",
            "Kazuma Satou",
            "性别平等的鬼畜冒险者",
            "The Adventurer Who Believes in Gender Equality",
            "踩踏部落村庄额外获得 +50 [ICON_Gold] 金币；每回合开始有 5% 概率触发“超绝幸运值”日常事件（随机横财、尤里卡或鼓舞）；间谍自动获得窃取与欺诈加成。所有城市 +20% [ICON_Gold] 金币；所有商业中心 +2 [ICON_Gold] 金币，所有剧院广场 +2 [ICON_Culture] 文化值；每条国际 [ICON_TradeRoute] 贸易路线额外提供 +3 [ICON_Gold] 金币与 +3 [ICON_Science] 科技值。用 [ICON_Gold] 金币购买单位、建筑与单元格的费用 -20%，所有 [ICON_GreatPerson] 伟人点数获取 -10%，侦察与近战单位 +1 [ICON_Movement] 移动力。己方军事单位每回合开始时自动回复 5 点生命值。[ICON_Capital] 首都 +15% [ICON_Production] 生产力、-1 [ICON_Amenities] 宜居度；和平时期所有城市 +10% [ICON_Gold] 金币与 +10% [ICON_Culture] 文化值，主动向主要文明宣战后 8 回合内全帝国城市 -1 [ICON_Amenities] 宜居度。[NEWLINE]和真的豪宅替代市场。解锁改良设施“梦魔咖啡厅”和城市项目“绝世神偷特训”。",
            "Clearing Tribal Villages grants an extra +50 [ICON_Gold] Gold; 5% chance each turn to trigger a Luck Stat windfall (50–150 Gold, Eureka, or Inspiration); Spies gain theft and deception bonuses. +20% [ICON_Gold] Gold in all cities; +2 [ICON_Gold] Gold to all Commercial Hubs and +2 [ICON_Culture] Culture to all Theater Squares; international [ICON_TradeRoute] Trade Routes provide +3 [ICON_Gold] Gold and +3 [ICON_Science] Science. -20% [ICON_Gold] Gold purchase cost for units, buildings, and tiles, -10% [ICON_GreatPerson] Great Person points, and +1 [ICON_Movement] Movement for recon and melee units. Military units heal 5 HP at the start of every turn. [ICON_Capital] Capital gains +15% [ICON_Production] Production and -1 [ICON_Amenities] Amenity; all cities gain +10% [ICON_Gold] Gold and +10% [ICON_Culture] Culture while at peace, while declaring war on a major civilization imposes -1 [ICON_Amenities] Amenity in all cities for 8 turns.[NEWLINE]Kazuma's Mansion replaces the Market. Unlocks the Succubus Cafe improvement and the Master Thief Training project.",
        ),
    ]
    introductions = [
        (
            "阿库娅，司掌流水与净化的阿克西斯教女神，你的信徒正期盼着神迹降临。在丰沛的淡水之畔建立阿克塞尔的圣城，让奔涌的河水承载你的恩泽与教义流向世界尽头。只是在举杯筹办下一场盛大宴会之前，别忘了留意一下国库里越积越高的欠条。",
            "Aqua, Goddess of Water and patron of the Axis Church, your faithful await your miracles. Found Axel's first cities beside fresh water, and let the rivers carry both your blessings and your creed to the ends of the earth. Just be sure to check the growing pile of IOUs in the treasury before throwing your next grand banquet.",
        ),
        (
            "惠惠，红魔族首屈一指的大魔法师，世间唯有爆裂魔法值得你倾尽一生。早早钻研砌砖，在城中铭刻爆裂魔法阵，再让忠实的使魔豆之助为你探明前线目标。当毁天灭地的红莲绽放之时，即便整座城市都会因魔力透支而精疲力竭，你的名字也将响彻寰宇。",
            "Megumin, foremost Arch Wizard of the Crimson Demons, only Explosion Magic is worthy of your devotion. Master Masonry early to inscribe the Explosion Magic Circle, and send your faithful familiar Chomusuke to scout the horizon. Though the casting city will collapse in exhaustion after each crimson blast, your name shall echo across the ages.",
        ),
        (
            "达克尼斯，达斯提尼斯家高洁的十字骑士，阿克塞尔的盾牌已交托于你手。在边境筑起坚不可摧的防线，率领你的十字骑士挺身迎向敌人的锋刃。无论是猛烈的围城炮火，还是无休止的刀剑交锋，你那令人敬畏的坚守都将为王国赢得崇高的荣耀、文化与信仰。",
            "Darkness, noble Crusader of House Dustiness, the shield of Axel rests in your hands. Fortify the frontier and lead your Crusaders straight into the teeth of every enemy assault. Through relentless siege and clashing steel, your unyielding resolve shall earn enduring Culture, Faith, and glory for the realm.",
        ),
        (
            "佐藤和真，凭着异世界智慧与一点微妙好运闯荡阿克塞尔的冒险者，这片混乱的土地需要一位精打细算的掌舵人。广开国际商路，搜寻散落各地的部落宝藏，把每一枚金币都花在刀刃上。只要能稳住和平局面、管好这群令人头疼的同伴，富甲天下的惬意生活终将属于你。",
            "Kazuma Satou, pragmatic adventurer armed with modern wits and uncanny luck, this chaotic realm needs a sharp manager. Open lucrative international trade routes, scour tribal villages for windfalls, and make every coin count. Keep the peace and wrangle your eccentric companions, and a prosperous, comfortable life shall be yours.",
        ),
    ]
    for i, (s, t, info) in enumerate(zip(leaders, traits, names)):
        l = "LEADER_" + s
        kind(l, "LEADER")
        icon(l, "LEADERS", [3, 19, 5, 17][i])
        E.SubElement(
            palette,
            "Row",
            Type=l,
            Usage="Unique",
            PrimaryColor="COLOR_STANDARD_" + ["BLUE_DK", "RED_MD", "GREEN_DK", "YELLOW_LT"][i],
            SecondaryColor="COLOR_STANDARD_" + ["WHITE_LT", "YELLOW_LT", "WHITE_LT", "BLUE_DK"][i],
        )
        trait(t, *info[2:])
        row(
            "Leaders",
            LeaderType=l,
            Name=loc(l + "_NAME", *info[:2]),
            InheritFrom="LEADER_DEFAULT",
            Sex="Female" if i < 3 else "Male",
        )
        row(
            "LoadingInfo",
            LeaderType=l,
            BackgroundImage="LEADER_T_ROOSEVELT_BACKGROUND",
            LeaderText=loc("LOADING_INFO_" + l, *introductions[i]),
            PlayDawnOfManAudio=0,
        )
        # The stock LeaderScene otherwise selects the Cleopatra layers for SceneLayers=0.
        row("DiplomacyInfo", Type=l, BackgroundImage="LEADER_T_ROOSEVELT_BACKGROUND")
        row("LeaderTraits", LeaderType=l, TraitType=t)
        row("CivilizationLeaders", LeaderType=l, CivilizationType=civ, CapitalName="LOC_KS_CITY_0")
        if i in (0, 2):
            row("FavoredReligions", LeaderType=l, ReligionType=religions[i // 2])
        agenda = "AGENDA_KS_" + s
        atrait = "TRAIT_AGENDA_KS_" + s
        agenda_info = [
            (
                "阿克西斯教狂热",
                "Axis Church Zealot",
                "欣赏重视 [ICON_Faith] 信仰值的文明，厌恶在 [ICON_Science] 科技值上领先自己的文明。",
                "Likes civilizations with high [ICON_Faith] Faith output. Dislikes civilizations that lead in [ICON_Science] Science.",
                [
                    (
                        "PLAYER_HAS_HIGH_FAITH",
                        6,
                        "对重视信仰的文明颇有好感",
                        "Likes high-Faith civilizations",
                        "既然你如此虔诚，不妨顺便填一下这份阿克西斯教入教申请书吧！",
                        "Since you are so devout, why not sign this Axis Church enrollment form too?",
                    ),
                    (
                        "PLAYER_HAS_HIGH_SCIENCE",
                        -10,
                        "嫉妒你的科技领先",
                        "Resents your Science lead",
                        "整天研究什么科学啊！女神的奇迹比那些枯燥的书本厉害多了！",
                        "Why obsess over Science? A goddess's miracles are far better than dusty books!",
                    ),
                ],
                [("Districts", temple), ("Yields", "YIELD_FAITH")],
            ),
            (
                "爆裂之道",
                "Path of Explosions",
                "欣赏拥有强大军力与火力的文明，厌恶在 [ICON_Science] 科技值上领先自己的文明。",
                "Likes civilizations with a strong military. Dislikes civilizations that lead in [ICON_Science] Science.",
                [
                    (
                        "PLAYER_HAS_HIGH_STANDING_ARMY",
                        6,
                        "欣赏你的强大军力",
                        "Admires your strong military",
                        "喔，相当壮观的军势呢！正好让我看看它们能不能承受一发爆裂魔法！",
                        "Oh, what an impressive army! Let us see if it can withstand an Explosion!",
                    ),
                    (
                        "PLAYER_HAS_HIGH_SCIENCE",
                        -8,
                        "厌恶你的科技领先",
                        "Dislikes your Science lead",
                        "居然把精力浪费在爆裂魔法以外的学问上，真是不可原谅！",
                        "Wasting effort on knowledge other than Explosion Magic is unforgivable!",
                    ),
                ],
                [
                    ("Buildings", circle),
                    ("Buildings", "BUILDING_WALLS"),
                    ("Districts", "DISTRICT_ENCAMPMENT"),
                ],
            ),
            (
                "钢铁受虐美学",
                "Masochistic Crusader",
                "面对宣战与冲突时反而心生愉悦并提升好感，讨厌长期和平毫无波澜的文明。",
                "Gains affinity for civilizations that declare war, and dislikes civilizations that stay completely peaceful.",
                [
                    (
                        "PLAYER_DECLARES_WAR",
                        15,
                        "对你的宣战感到莫名兴奋",
                        "Strangely thrilled by your war declaration",
                        "呜……居然如此毫不留情地向我宣战，请务必用最猛烈的攻势来考验我的防御吧！",
                        "Ngh... To declare war so ruthlessly! Please test my defenses with your fiercest assault!",
                    ),
                    (
                        "PLAYER_IS_AT_PEACE_WITH_ALL_MAJORS",
                        -5,
                        "嫌弃你过于和平",
                        "Finds your lasting peace dull",
                        "风平浪静的日子也太无聊了……难道就没有人愿意来攻打我的城墙吗？",
                        "Endless peace is far too dull... Won't anyone lay siege to my walls?",
                    ),
                ],
                [
                    ("Units", "UNIT_CRUSADER_DARKNESS"),
                    ("Districts", "DISTRICT_ENCAMPMENT"),
                    ("Districts", "DISTRICT_GOVERNMENT"),
                ],
            ),
            (
                "和平实用主义",
                "Pragmatic Pacifist",
                "偏好商业贸易与和平发育，欣赏不挑起战争的文明，极度反感主动发动战争的好战分子。",
                "Favors trade and peaceful growth. Likes peaceful civilizations and strongly dislikes warmongers.",
                [
                    (
                        "PLAYER_NOT_WARMONGER_SUBJECT",
                        6,
                        "欣赏你的和平务实",
                        "Appreciates your peaceful pragmatism",
                        "安安稳稳赚钱过日子多好，像你这样懂事的邻居可不多见。",
                        "Making money in peace is the best life. Sensible neighbors like you are rare.",
                    ),
                    (
                        "PLAYER_IS_WARMONGER_SUBJECT",
                        -10,
                        "反感你四处挑起战争",
                        "Despises your warmongering",
                        "别把我也卷进你的破烂战争里啊！打仗既花钱又麻烦，离我远点！",
                        "Don't drag me into your messy wars! Fighting is expensive and exhausting—stay away!",
                    ),
                ],
                [
                    ("Districts", "DISTRICT_COMMERCIAL_HUB"),
                    ("Districts", "DISTRICT_THEATER"),
                    ("Buildings", "BUILDING_KAZUMA_MANSION"),
                    ("Units", "UNIT_TRADER"),
                ],
            ),
        ][i]
        row(
            "Agendas",
            AgendaType=agenda,
            Name=loc(agenda + "_NAME", agenda_info[0], agenda_info[1]),
            Description=loc(agenda + "_DESCRIPTION", agenda_info[2], agenda_info[3]),
        )
        kind(atrait, "TRAIT")
        row("Traits", TraitType=atrait, InternalOnly=1)
        row("AgendaTraits", AgendaType=agenda, TraitType=atrait)
        row("HistoricalAgendas", LeaderType=l, AgendaType=agenda)
        for j, (reqset, val, desc_zh, desc_en, stmt_zh, stmt_en) in enumerate(agenda_info[4]):
            mod(
                atrait,
                "PLAYER_DIPLOMACY_SIMPLE_MODIFIER",
                condition=reqset,
                InitialValue=val,
                MessageThrottle=20,
                SimpleModifierDescription=loc(f"DIPLO_MOD_{agenda}_{j}", desc_zh, desc_en),
                StatementKey=loc(f"DIPLO_STMT_{agenda}_{j}", stmt_zh, stmt_en),
            )
        if s == "AQUA":
            aqua_heretic = group(
                "AQUA_OTHER_RELIGION",
                "REQUIRES_PLAYERS_HAVE_MET",
                "REQUIRES_MAJOR_CIV_OPPONENT",
                req("AQUA_OTHER_REL", "PLAYER_RELIGION_NOT_RECEIVED"),
            )
            mod(
                atrait,
                "PLAYER_DIPLOMACY_SIMPLE_MODIFIER",
                condition=aqua_heretic,
                InitialValue=-20,
                MessageThrottle=20,
                SimpleModifierDescription=loc(
                    "DIPLO_MOD_AQUA_OTHER_RELIGION",
                    "（痛恨你信奉阿克西斯教以外的宗教）",
                    "(Despises your devotion to a rival religion)",
                ),
                StatementKey=loc(
                    "DIPLO_STMT_AQUA_OTHER_RELIGION",
                    "厄里斯教徒也好异教徒也好，快把那些垫胸教义扔掉，马上改信阿克西斯教吧！",
                    "Drop those false teachings at once and convert to the glorious Axis Church!",
                ),
            )
        if s == "DARKNESS":
            dark_war = group(
                "DARKNESS_WAR_THRILL",
                "REQUIRES_AT_WAR_AND_HAS_MET",
                "REQUIRES_MAJOR_CIV_OPPONENT",
            )
            mod(
                atrait,
                "PLAYER_DIPLOMACY_SIMPLE_MODIFIER",
                condition=dark_war,
                InitialValue=2,
                IncrementTurns=1,
                IncrementValue=2,
                MaxValue=20,
                MessageThrottle=20,
                SimpleModifierDescription=loc(
                    "DIPLO_MOD_DARKNESS_WAR_THRILL",
                    "（在与你的持续激战中越打越兴奋）",
                    "(Growing increasingly thrilled during ongoing war with you)",
                ),
                StatementKey=loc(
                    "DIPLO_STMT_DARKNESS_WAR_THRILL",
                    "唔……这种毫不留情的猛烈攻势真是太棒了！请不要停下来！",
                    "Ngh... This relentless assault is exhilarating! Please don't hold back!",
                ),
            )
        by_sys = {}
        for sys_name, fav_item in agenda_info[5]:
            by_sys.setdefault(sys_name, []).append(fav_item)
        for sys_name, fav_items in by_sys.items():
            list_type = f"KS_AI_{s}_{sys_name.upper()}"
            row("AiListTypes", ListType=list_type)
            row("AiLists", ListType=list_type, AgendaType=atrait, System=sys_name)
            for fav_item in fav_items:
                row("AiFavoredItems", ListType=list_type, Item=fav_item, Favored=1)
        db.section = "Config"
        row(
            "Players",
            Domain="Players:Expansion2_Players",
            CivilizationType=civ,
            LeaderType=l,
            LeaderName="LOC_" + l + "_NAME",
            PortraitBackground="LEADER_T_ROOSEVELT_BACKGROUND",
            LeaderIcon="ICON_" + l,
            CivilizationName="LOC_" + civ + "_NAME",
            CivilizationIcon="ICON_" + civ,
            LeaderAbilityName="LOC_" + t + "_NAME",
            LeaderAbilityDescription="LOC_" + t + "_DESCRIPTION",
            LeaderAbilityIcon="ICON_" + l,
            CivilizationAbilityName="LOC_" + base + "_NAME",
            CivilizationAbilityDescription="LOC_" + base + "_DESCRIPTION",
            CivilizationAbilityIcon="ICON_" + civ,
        )
        for j, item in enumerate(
            [guild, [temple, circle, "UNIT_CRUSADER_DARKNESS", "BUILDING_KAZUMA_MANSION"][i]]
        ):
            row(
                "PlayerItems",
                Domain="Players:Expansion2_Players",
                CivilizationType=civ,
                LeaderType=l,
                Type=item,
                Name="LOC_" + item + "_NAME",
                Description="LOC_" + item + "_DESCRIPTION",
                Icon="ICON_" + item,
                SortIndex=10 + j,
            )
        db.section = "Leaders"
    yields(water, {"FAITH": 15, "SCIENCE": -5}, True)
    fresh = group("FRESH", req("FRESH", "PLOT_IS_FRESH_WATER"))
    mod(water, "PLAYER_CITIES_ADJUST_POLICY_HOUSING", 2, fresh)
    mod(water, "PLAYER_CITIES_ADJUST_POLICY_AMENITY", 1, fresh)
    for d in ("AQUEDUCT", "BATH"):
        mod(water, "PLAYER_CITIES_ADJUST_DISTRICT_PRODUCTION", 50, DistrictType="DISTRICT_" + d)
    yields(fire, {"SCIENCE": -5}, True)
    yields(fire, {"CULTURE": 1})
    mod(fire, "PLAYER_CITIES_ADJUST_IDENTITY_PER_TURN", 3)
    army = group(
        "ARMY",
        *[
            req(v, "CITY_HAS_DISTRICT", DistrictType="DISTRICT_" + v)
            for v in ["ENCAMPMENT", "GOVERNMENT", "ADVENTURERS_GUILD"]
        ],
        anyof=True,
    )
    yields(steel, {"GOLD": 20}, True, army)
    for cls in ["MELEE", "HEAVY_CAVALRY", "RECON"]:
        r = req(cls, "UNIT_PROMOTION_CLASS_MATCHES", UnitPromotionClass="PROMOTION_CLASS_" + cls)
        if cls != "RECON":
            for inv, n in [(0, -6), (1, 15)]:
                k = cls + str(inv)
                mod(
                    steel,
                    "PLAYER_UNITS_ADJUST_COMBAT_STRENGTH",
                    n,
                    group(k, r, req(k, "PLAYER_IS_ATTACKING", inv)),
                )
        if cls != "HEAVY_CAVALRY":
            mod(trade, "PLAYER_UNITS_ADJUST_MOVEMENT", 1, group(cls, r))
    mod(
        steel,
        "PLAYER_UNITS_ADJUST_COMBAT_STRENGTH",
        10,
        group(
            "GUARD",
            req("GUARD", "UNIT_TYPE_MATCHES", UnitType="UNIT_CRUSADER_DARKNESS"),
            req("DEF", "PLAYER_IS_ATTACKING", 1),
        ),
    )
    mod(
        steel,
        "PLAYER_UNITS_ADJUST_COMBAT_STRENGTH",
        5,
        group(
            "AURA",
            req(
                "AURA",
                "PLOT_ADJACENT_FRIENDLY_UNIT_TYPE_MATCHES",
                UnitType="UNIT_CRUSADER_DARKNESS",
            ),
            "KS_REQ_DEF",
        ),
    )
    mod(trade, "PLAYER_CAPITAL_CITY_ADJUST_CITY_YIELD_MODIFIER", 15, YieldType="YIELD_PRODUCTION")
    mod(trade, "PLAYER_CITIES_ADJUST_PLOT_PURCHASE_COST", -20)
    for cls in [
        "GENERAL",
        "ADMIRAL",
        "ENGINEER",
        "MERCHANT",
        "PROPHET",
        "SCIENTIST",
        "WRITER",
        "ARTIST",
        "MUSICIAN",
    ]:
        mod(
            trade,
            "PLAYER_ADJUST_GREAT_PERSON_POINTS_PERCENT",
            -10,
            GreatPersonClassType="GREAT_PERSON_CLASS_" + cls,
        )
    for y in ("SCIENCE", "GOLD"):
        mod(trade, "PLAYER_ADJUST_TRADE_ROUTE_YIELD_FOR_INTERNATIONAL", 3, YieldType="YIELD_" + y)
    yields(
        trade, {"GOLD": 10, "CULTURE": 10}, True, group("PEACE", req("PEACE", "PLAYER_IS_AT_PEACE"))
    )
    yields(trade, {"GOLD": 20}, True)
    for d, y in [("COMMERCIAL_HUB", "GOLD"), ("THEATER", "CULTURE")]:
        mod(
            trade,
            "PLAYER_DISTRICTS_ADJUST_YIELD_CHANGE",
            2,
            group("KZ_" + d, req("KZ_" + d, "DISTRICT_TYPE_MATCHES", DistrictType="DISTRICT_" + d)),
            YieldType="YIELD_" + y,
        )
    for family in ["BUILDINGS", "UNITS"]:
        typ = "KS_CHEAPER_" + family
        kind("MODIFIER_" + typ, "MODIFIER")
        row(
            "DynamicModifiers",
            ModifierType="MODIFIER_" + typ,
            CollectionType="COLLECTION_PLAYER_CITIES",
            EffectType="EFFECT_ADJUST_ALL_" + family + "_PURCHASE_COST",
        )
        mod(trade, typ, 20, **({"IncludeCivilian": 1} if family == "UNITS" else {}))
    # Hidden classes still need an AI pseudo-yield, just like the stock Comandante General.
    # Copy the Prophet definition but keep Cecily out of the recruitment timeline.
    row(
        "ExcludedGreatPersonClasses",
        GreatPersonClassType="GREAT_PERSON_CLASS_PROPHET",
        TraitType=water,
    )
    kind("GREAT_PERSON_CLASS_KS_CECILY", "GREAT_PERSON_CLASS")
    sql("""INSERT INTO GreatPersonClasses
        (GreatPersonClassType,Name,UnitType,DistrictType,MaxPlayerInstances,PseudoYieldType,IconString,ActionIcon,AvailableInTimeline)
        SELECT 'GREAT_PERSON_CLASS_KS_CECILY',Name,UnitType,DistrictType,1,PseudoYieldType,IconString,ActionIcon,0
        FROM GreatPersonClasses WHERE GreatPersonClassType='GREAT_PERSON_CLASS_PROPHET'""")
    kind("GREAT_PERSON_INDIVIDUAL_CECILY", "GREAT_PERSON_INDIVIDUAL")
    row(
        "GreatPersonIndividuals",
        GreatPersonIndividualType="GREAT_PERSON_INDIVIDUAL_CECILY",
        Name=loc("GREAT_PERSON_INDIVIDUAL_CECILY_NAME", "赛西莉", "Cecily"),
        GreatPersonClassType="GREAT_PERSON_CLASS_KS_CECILY",
        EraType="ERA_ANCIENT",
        Gender="F",
        ActionCharges=0,
    )
    mana = "RESOURCE_KS_MANA"
    kind(mana, "RESOURCE")
    row(
        "Resources",
        ResourceType=mana,
        Name=loc(mana + "_NAME", "爆裂魔力", "Explosion Mana"),
        ResourceClassType="RESOURCECLASS_STRATEGIC",
        LakeEligible=0,
    )
    row("Resource_Consumption", ResourceType=mana, Accumulate=1, StockpileCap=1)
    icon(mana, "RESOURCES", 14)
    E.SubElement(db.defs, "Row", Name=mana, Atlas="ICON_ATLAS_FONT_ICON_BASELINE_6", Index="69")
    kind(circle, "BUILDING")
    icon(circle, "BUILDINGS", 0)
    row(
        "Buildings",
        BuildingType=circle,
        **entry(
            circle,
            "爆裂魔法阵",
            "Explosion Magic Circle",
            "惠惠特色市中心建筑。选中拥有此建筑的城市后可点击界面按钮施放“爆裂魔法”。每回合恢复 1 点爆裂魔力（上限 1，每日一发），发射消耗 1 点魔力；基础射程 12 格，持有惠惠的眼罩时 +6 格。射程内无需视野，射程外仅可选豆之助看得见的地块。本城完成爆裂咏唱后，下次施法射程 +6 格，爆炸半径由 2 格扩大至 3 格。[NEWLINE][NEWLINE]爆炸范围内对所有单位造成伤害，包括己方、友方和中立单位（中心 100 点、1 环 80 点、2 环 50 点、3 环 30 点），摧毁范围内所有城市的城防并使其 [ICON_Citizen] 人口减半（至少保留 1），同时掠夺范围内改良设施，不产生核辐射。施放后发射城市进入 2 回合疲惫状态（-35% [ICON_Production] 生产力、[ICON_Science] 科技值与 [ICON_Culture] 文化值，-6 城市内防，期间无法施放）。首次施放将定向获得专属遗物“惠惠的眼罩”。",
            "A City Center building unique to Megumin. Select a city with this building to cast Explosion Magic via the interface button. Restores 1 Mana per turn (max 1; cast once per turn). Base range 12 tiles, +6 with Megumin's Eyepatch. Target any tile in range or one Chomusuke can see beyond range. Explosion Chant grants +6 range and increases the blast radius from 2 to 3 tiles for this city's next cast.[NEWLINE][NEWLINE]The blast damages all units, including your own, allied and neutral units (100 center, 80 ring 1, 50 ring 2, 30 ring 3), zeroes all affected city defenses, halves [ICON_Citizen] Population (min 1), and pillages improvements without creating fallout. The casting city becomes exhausted for 2 turns (-35% [ICON_Production] Production, [ICON_Science] Science, and [ICON_Culture] Culture; -6 inner defense; cannot cast). First cast grants Megumin's Eyepatch.",
        ),
        PrereqTech="TECH_MASONRY",
        Cost=80,
        PrereqDistrict="DISTRICT_CITY_CENTER",
        PurchaseYield="YIELD_GOLD",
        TraitType=item_trait(circle, fire),
    )
    mansion = "BUILDING_KAZUMA_MANSION"
    kind(mansion, "BUILDING")
    icon(mansion, "BUILDINGS", 11)
    row(
        "Buildings",
        BuildingType=mansion,
        **entry(
            mansion,
            "和真的豪宅",
            "Kazuma's Mansion",
            "佐藤和真特色商业中心建筑，替代市场。提供 +5 [ICON_Gold] 金币、+3 [ICON_Culture] 文化值、+2 [ICON_Housing] 住房、+2 [ICON_Amenities] 宜居度、+2 [ICON_GreatMerchant] 大商人点数与 +1 [ICON_TradeRoute] 贸易路线容量；在 [ICON_Capital] 首都建成后，全帝国所有贸易路线额外 +2 [ICON_Gold] 金币。",
            "Kazuma's unique Commercial Hub building that replaces the Market. Provides +5 [ICON_Gold] Gold, +3 [ICON_Culture] Culture, +2 [ICON_Housing] Housing, +2 [ICON_Amenities] Amenities, +2 [ICON_GreatMerchant] Great Merchant points, and +1 [ICON_TradeRoute] Trade Route capacity; when built in the [ICON_Capital] Capital, grants +2 [ICON_Gold] Gold to all your Trade Routes.",
        ),
        PrereqTech="TECH_CURRENCY",
        Cost=120,
        PrereqDistrict="DISTRICT_COMMERCIAL_HUB",
        PurchaseYield="YIELD_GOLD",
        Housing=2,
        Entertainment=2,
        AdvisorType="ADVISOR_GENERIC",
        TraitType=item_trait(mansion, trade),
    )
    row("BuildingReplaces", CivUniqueBuildingType=mansion, ReplacesBuildingType="BUILDING_MARKET")
    row("Building_YieldChanges", BuildingType=mansion, YieldType="YIELD_GOLD", YieldChange=5)
    row("Building_YieldChanges", BuildingType=mansion, YieldType="YIELD_CULTURE", YieldChange=3)
    row(
        "Building_GreatPersonPoints",
        BuildingType=mansion,
        GreatPersonClassType="GREAT_PERSON_CLASS_MERCHANT",
        PointsPerTurn=2,
    )
    row("BuildingModifiers", BuildingType=mansion, ModifierId="MARKET_TRADE_ROUTE_CAPACITY")
    mod(
        trade,
        "PLAYER_ADJUST_TRADE_ROUTE_YIELD",
        2,
        group(
            "HAS_KAZUMA_MANSION",
            req(
                "HAS_KAZUMA_MANSION", "PLAYER_HAS_BUILDING", BuildingType="BUILDING_KS_MANSION_CAP"
            ),
        ),
        YieldType="YIELD_GOLD",
    )
    cafe = "IMPROVEMENT_SUCCUBUS_CAFE"
    kind(cafe, "IMPROVEMENT")
    icon(cafe, "BUILDINGS", 11)
    row(
        "Improvements",
        ImprovementType=cafe,
        **entry(
            cafe,
            "梦魔咖啡厅",
            "Succubus Cafe",
            "佐藤和真特色改良设施（竞技与娱乐解锁，可建于草原、平原或沙漠，不可相邻）。提供 +3 [ICON_Gold] 金币、+2 [ICON_Culture] 文化值与 +2 [ICON_Amenities] 宜居度；相邻冒险者公会或酒馆额外 +2 [ICON_Gold] 金币与 +1 [ICON_Amenities] 宜居度，相邻商业中心额外 +2 [ICON_Gold] 金币；研究“飞行”后文化值转化为 [ICON_Tourism] 旅游业绩。",
            "Kazuma's unique improvement (unlocked at Games and Recreation; buildable on Grassland, Plains, or Desert; cannot be adjacent to another). Provides +3 [ICON_Gold] Gold, +2 [ICON_Culture] Culture, and +2 [ICON_Amenities] Amenities; +2 [ICON_Gold] Gold and +1 [ICON_Amenities] Amenity if adjacent to an Adventurers Guild or Tavern, +2 [ICON_Gold] Gold if adjacent to a Commercial Hub. Provides [ICON_Tourism] Tourism from Culture after Flight.",
        ),
        Icon="ICON_IMPROVEMENT_SUCCUBUS_CAFE",
        PrereqCivic="CIVIC_GAMES_RECREATION",
        PlunderType="PLUNDER_GOLD",
        PlunderAmount=50,
        Buildable=1,
        SameAdjacentValid=0,
        TraitType=item_trait(cafe, trade),
    )
    row("Improvement_ValidBuildUnits", ImprovementType=cafe, UnitType="UNIT_BUILDER")
    for terr in ("GRASS", "PLAINS", "DESERT"):
        row("Improvement_ValidTerrains", ImprovementType=cafe, TerrainType="TERRAIN_" + terr)
        row(
            "Improvement_ValidTerrains",
            ImprovementType=cafe,
            TerrainType="TERRAIN_" + terr + "_HILLS",
        )
    row("Improvement_YieldChanges", ImprovementType=cafe, YieldType="YIELD_GOLD", YieldChange=3)
    row("Improvement_YieldChanges", ImprovementType=cafe, YieldType="YIELD_CULTURE", YieldChange=2)
    for j, (dist, n, zh_a, en_a) in enumerate(
        [
            (
                guild,
                2,
                "+{1_num} [ICON_Gold] 金币来自相邻冒险者公会。",
                "+{1_num} [ICON_Gold] Gold from adjacent Adventurers Guild.",
            ),
            (
                "DISTRICT_AXEL_TAVERN",
                2,
                "+{1_num} [ICON_Gold] 金币来自相邻酒馆。",
                "+{1_num} [ICON_Gold] Gold from adjacent Tavern.",
            ),
            (
                "DISTRICT_COMMERCIAL_HUB",
                2,
                "+{1_num} [ICON_Gold] 金币来自相邻商业中心。",
                "+{1_num} [ICON_Gold] Gold from adjacent Commercial Hub.",
            ),
        ]
    ):
        aid = "KS_CAFE_ADJ_" + str(j)
        row(
            "Adjacency_YieldChanges",
            ID=aid,
            Description=loc(aid, zh_a, en_a),
            YieldType="YIELD_GOLD",
            YieldChange=n,
            TilesRequired=1,
            AdjacentDistrict=dist,
        )
        row("Improvement_Adjacencies", ImprovementType=cafe, YieldChangeId=aid)
    row(
        "Improvement_Tourism",
        ImprovementType=cafe,
        TourismSource="TOURISMSOURCE_CULTURE",
        PrereqTech="TECH_FLIGHT",
        ScalingFactor=100,
    )
    row(
        "Modifiers",
        ModifierId="KS_CAFE_AMENITY_BASE",
        ModifierType="MODIFIER_SINGLE_CITY_ADJUST_IMPROVEMENT_AMENITY",
    )
    row("ModifierArguments", ModifierId="KS_CAFE_AMENITY_BASE", Name="Amount", Value=2)
    row("ImprovementModifiers", ImprovementType=cafe, ModifierId="KS_CAFE_AMENITY_BASE")
    cafe_adj_req = group(
        "CAFE_ADJ_SOCIAL",
        req("CAFE_ADJ_GUILD", "PLOT_ADJACENT_DISTRICT_TYPE_MATCHES", DistrictType=guild),
        req(
            "CAFE_ADJ_TAVERN",
            "PLOT_ADJACENT_DISTRICT_TYPE_MATCHES",
            DistrictType="DISTRICT_AXEL_TAVERN",
        ),
        anyof=True,
    )
    row(
        "Modifiers",
        ModifierId="KS_CAFE_AMENITY_BONUS",
        ModifierType="MODIFIER_SINGLE_CITY_ADJUST_IMPROVEMENT_AMENITY",
        SubjectRequirementSetId=cafe_adj_req,
    )
    row("ModifierArguments", ModifierId="KS_CAFE_AMENITY_BONUS", Name="Amount", Value=1)
    row("ImprovementModifiers", ImprovementType=cafe, ModifierId="KS_CAFE_AMENITY_BONUS")
    for t, src, cn, en, owner, cost, moves, sight, strength, ranged, idx, portrait in [
        (
            "UNIT_CRUSADER_DARKNESS",
            "MAN_AT_ARMS",
            "达斯提尼斯十字骑士",
            "Dustiness Crusader",
            steel,
            160,
            2,
            2,
            35,
            0,
            100,
            1,
        ),
        ("UNIT_CHOMUSUKE", "SCOUT", "豆之助", "Chomusuke", fire, 1, 4, 3, 20, 0, 19, 17),
    ]:
        kind(t, "UNIT")
        icon(t, "UNITS", idx)
        icon(t + "_PORTRAIT", "UNIT_PORTRAITS_3" if idx == 100 else "UNIT_PORTRAITS", portrait)
        entry(
            t,
            cn,
            en,
            *{
                100: (
                    "达克尼斯中世纪特色近战单位，替代披甲战士。基础 [ICON_Strength] 战斗力 35，防御时额外 +10 [ICON_Strength] 战斗力（配合领袖能力防御总计 +25），并使相邻 1 单元格内的所有己方单位防御时 +5 [ICON_Strength] 战斗力。",
                    "Darkness's unique Medieval era melee unit that replaces the Man-At-Arms. Has 35 base [ICON_Strength] Combat Strength, gains an extra +10 [ICON_Strength] Combat Strength when defending (+25 total with leader ability), and grants +5 [ICON_Strength] Combat Strength on defense to adjacent friendly units.",
                ),
                19: (
                    "惠惠唯一特色单位（不可训练/购买，建立 [ICON_Capital] 首都时免费生成，基础 [ICON_Strength] 战斗力 20，0 维护费）。各阶均可为爆裂魔法引导目标，自身视野内的地块不受城市射程限制。[NEWLINE][NEWLINE]不死身回城：生命值归零时以 1 点生命值传送回 [ICON_Capital] 首都并进入虚弱休眠（1–3 阶 3 回合，4 阶 2 回合；期间移动力锁 0，每回合回复 30 点生命值）。[NEWLINE]魔力吞噬：豆之助每亲自击杀一个敌方单位（含防守反杀），永久获得 +3 [ICON_Strength] 近战战斗力（无上限）和 +1 [ICON_Movement] 移动力（最多额外 +15）。爆裂魔法击杀不计入成长。[NEWLINE][NEWLINE]随玩家市政时代自动进化：1 阶（远古/古典）基础战力 20，无视树林雨林惩罚，驻守己方市中心时该城 +1 [ICON_Amenities] 宜居度、+2 [ICON_Culture] 文化值，水边烤鱼为最近己城 +1 [ICON_Food] 食物；2 阶（中世纪/文艺复兴）+15 [ICON_Strength] 战斗力、+1 [ICON_Movement] 移动力、+1 视野，无视丘陵/河流/悬崖/控制区；3 阶（工业/现代）再 +20 [ICON_Strength] 战斗力、+1 [ICON_Movement] 移动力，受伤不减战力，隐身；4 阶（原子能/信息）再 +25 [ICON_Strength] 战斗力（基础达 80，另计击杀加成），相邻敌军 -5 [ICON_Strength] 战斗力、相邻敌城每回合 -4 忠诚度，休眠苏醒提供 +60 [ICON_Faith] 信仰值与 +60 [ICON_Culture] 文化值，存活非休眠时发射爆裂魔法有 25% 概率不消耗魔力。",
                    "Megumin's unique unit (cannot be trained/purchased; spawns for free upon founding your [ICON_Capital] Capital, 20 base [ICON_Strength] Combat Strength, 0 maintenance). At any stage, Chomusuke can spot targets beyond city range within its own sight.[NEWLINE][NEWLINE]Undying Retreat: Upon defeat, teleports with 1 HP to the [ICON_Capital] Capital and enters dormancy (3 turns at Stages 1–3, 2 turns at Stage 4; 0 Movement, heals 30 HP/turn).[NEWLINE]Mana Devour: Each enemy unit Chomusuke kills in combat, including on defense, permanently grants +3 [ICON_Strength] Combat Strength (uncapped) and +1 [ICON_Movement] Movement (up to +15). Explosion kills do not count.[NEWLINE][NEWLINE]Evolves across 4 Civic eras: Stage 1 (20 str) ignores Woods/Rainforest, grants +1 [ICON_Amenities] Amenity & +2 [ICON_Culture] Culture in friendly City Centers, and +1 [ICON_Food] Food near rivers/lakes/fishing boats; Stage 2 +15 [ICON_Strength] Combat Strength, +1 [ICON_Movement] Movement, +1 Sight, and ignores Hills, Rivers, Cliffs, and ZOC; Stage 3 +20 [ICON_Strength] Combat Strength, +1 [ICON_Movement] Movement, no wounded combat penalty and Stealth; Stage 4 +25 [ICON_Strength] Combat Strength (80 before kill bonuses), -5 [ICON_Strength] Combat Strength to adjacent enemies, -4 Loyalty/turn to adjacent enemy cities, +60 [ICON_Faith] Faith & +60 [ICON_Culture] Culture on waking, and 25% chance when casting Explosion while awake to not consume Mana.",
                ),
            }[idx],
        )
        cols = "Domain,FormationClass,PromotionClass,PrereqTech,Maintenance,StrategicResource,ZoneOfControl,AdvisorType,Range"
        sql(
            f"INSERT INTO Units (UnitType,Name,Description,TraitType,Cost,BaseMoves,BaseSightRange,Combat,RangedCombat,CanTrain,PurchaseYield,{cols}) SELECT '{t}','LOC_{t}_NAME','LOC_{t}_DESCRIPTION','{item_trait(t, owner)}',{cost},{moves},{sight},{strength},{ranged},{int(idx != 19)},{'NULL' if idx == 19 else 'PurchaseYield'},{cols} FROM Units WHERE UnitType='UNIT_{src}'"
        )
        for table, col in [("TypeTags", "Tag"), ("UnitAiInfos", "AiType")]:
            field = "Type" if table == "TypeTags" else "UnitType"
            sql(
                f"INSERT INTO {table} ({field},{col}) SELECT '{t}',{col} FROM {table} WHERE {field}='UNIT_{src}'"
            )
        if idx != 19:
            row("UnitReplaces", CivUniqueUnitType=t, ReplacesUnitType="UNIT_" + src)
            sql(
                f"INSERT INTO UnitUpgrades (Unit,UpgradeUnit) SELECT '{t}',UpgradeUnit FROM UnitUpgrades WHERE Unit='UNIT_{src}'"
            )
    db.section = "Leaders"
    # The stock unit panel reads GetCombat(). Use the same owner modifier as
    # the Nihang so permanent growth is part of melee strength outside combat.
    cat_class = "CLASS_KS_CHOMUSUKE"
    row("Tags", Tag=cat_class, Vocabulary="ABILITY_CLASS")
    row("TypeTags", Type="UNIT_CHOMUSUKE", Tag=cat_class)
    strength = "MODIFIER_UNIT_ADJUST_BASE_COMBAT_STRENGTH"
    growth = [1 << i for i in range(31)]
    for mid, mtype, amt in [
        *((f"KS_CHOMUSUKE_STR_{n}", strength, n) for n in growth),
        ("KS_CAT2_STR", strength, 15),
        ("KS_CAT3_STR", strength, 20),
        ("KS_CAT3_MOVE", "MODIFIER_PLAYER_UNIT_ADJUST_MOVEMENT", 1),
        *(
            (f"KS_CAT_HUNT_MOVE_{n}", "MODIFIER_PLAYER_UNIT_ADJUST_MOVEMENT", n)
            for n in (1, 2, 4, 8)
        ),
        ("KS_CAT4_STR", strength, 25),
    ]:
        row("Modifiers", ModifierId=mid, ModifierType=mtype)
        row("ModifierArguments", ModifierId=mid, Name="Amount", Value=amt)
    for key, refs in {
        "CHOMUSUKE1": ["RANGER_IGNORE_FOREST_MOVEMENT_PENALTY"],
        "CHOMUSUKE2": [
            "ALPINE_IGNORE_HILLS_MOVEMENT_PENALTY",
            "COMMANDO_BONUS_IGNORE_CLIFF_WALLS",
            "COMMANDO_BONUS_MOVEMENT",
            "IGNOREZOC_IGNORE_ZOC",
            "MOD_IGNORE_CROSSING_RIVERS_COST",
            "SPYGLASS_BONUS_SIGHT",
            "KS_CAT2_STR",
        ],
        "CHOMUSUKE3": [
            "CAMOUFLAGE_STEALTH",
            "SAMURAI_NO_REDUCTION_DAMAGE",
            "KS_CAT3_MOVE",
            "KS_CAT3_STR",
        ],
        "CHOMUSUKE4": ["KS_CAT4_STR"],
        **{f"CHOMUSUKE_STR_{n}": [f"KS_CHOMUSUKE_STR_{n}"] for n in growth},
        **{f"CHOMUSUKE_HUNT_{n}": [f"KS_CAT_HUNT_MOVE_{n}"] for n in (1, 2, 4, 8)},
        "SPY": ["SPY_CAT_BURGLAR", "SPY_CON_ARTIST"],
    }.items():
        ability = "ABILITY_KS_" + key
        kind(ability, "ABILITY")
        row(
            "UnitAbilities",
            UnitAbilityType=ability,
            Name="LOC_" + (fire if key.startswith("CHOMUSUKE") else trade) + "_NAME",
            Description="LOC_" + (fire if key.startswith("CHOMUSUKE") else trade) + "_DESCRIPTION",
            Inactive=1,
        )
        if key.startswith("CHOMUSUKE"):
            row("TypeTags", Type=ability, Tag=cat_class)
        for ref in refs:
            row("UnitAbilityModifiers", UnitAbilityType=ability, ModifierId=ref)
        if key == "SPY":
            mod(
                trade,
                "PLAYER_UNITS_GRANT_ABILITY",
                condition=group(key, req(key, "UNIT_TYPE_MATCHES", UnitType="UNIT_SPY")),
                AbilityType=ability,
            )
