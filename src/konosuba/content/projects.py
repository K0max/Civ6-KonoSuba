from . import builder as db
from .builder import (
    cc,
    circle,
    entry,
    fire,
    icon,
    kind,
    mod,
    row,
    steel,
    temple,
    trade,
    water,
)


def register():
    db.section = "Projects"
    kind("MODIFIER_KS_ALLOW", "MODIFIER")
    row(
        "DynamicModifiers",
        ModifierType="MODIFIER_KS_ALLOW",
        CollectionType="COLLECTION_OWNER",
        EffectType="EFFECT_ADD_PLAYER_PROJECT_AVAILABILITY",
    )
    for key, cn, en, owner, cost, d, conversion, desc, eng in [
        (
            "AXIS_PROSELYTIZE",
            "强行入教推广",
            "Forced Conversion",
            water,
            50,
            temple,
            {"FAITH": 25},
            "阿克西斯教团总部专属项目。进行期间本城每回合产出相当于 25% [ICON_Production] 生产力的 [ICON_Faith] 信仰值。完成后立即获得 +100 [ICON_Gold] 金币（存在债务时优先全额抵扣）；若已创立阿克西斯教或本城信奉阿克西斯教，还会对市中心 8 单元格内的所有城市（无视国界）施加 400 点阿克西斯教宗教压力。首次完成时定向获得专属遗物“阿克西斯教的肥皂与入教书”。",
            "Axis Church Headquarters project. While active, provides [ICON_Faith] Faith equal to 25% of the city's [ICON_Production] Production. Upon completion, grants +100 [ICON_Gold] Gold (applied to debt first) and, if Axis Church is founded or majority in this city, applies 400 Axis Church religious pressure to all cities within 8 tiles (ignoring borders). First completion grants the Axis Church Soap and Enrollment Form relic.",
        ),
        (
            "AXIS_BANQUET",
            "大宴会艺：花鸟风月",
            "Nature's Beauty",
            water,
            40,
            "DISTRICT_AXEL_TAVERN",
            {"CULTURE": 15, "FAITH": 15},
            "酒馆专属项目。进行期间本城每回合产出相当于 15% [ICON_Production] 生产力的 [ICON_Culture] 文化值与 15% [ICON_Production] 生产力的 [ICON_Faith] 信仰值。完成后消耗 50 [ICON_Gold] 金币（国库不足时自动转入债务），在未来 5 回合内使本城 +3 [ICON_Amenities] 宜居度并消除帝国厌战情绪（随游戏速度缩放）。",
            "Tavern project. While active, provides [ICON_Culture] Culture and [ICON_Faith] Faith each equal to 15% of the city's [ICON_Production] Production. Upon completion, costs 50 [ICON_Gold] Gold (shortfalls are added to debt) and grants +3 [ICON_Amenities] Amenities in this city while suppressing war weariness for 5 turns (scaled by game speed).",
        ),
        (
            "AXIS_PURIFICATION",
            "神圣的净化！",
            "Sacred Purification!",
            water,
            55,
            cc,
            {},
            "阿库娅专属市中心项目。完成后清除市中心 5 单元格内的所有蛮族哨站，并对该范围内的所有蛮族单位造成 80 点伤害。同时清除本城领土及市中心 2 单元格内的核辐射。若本城领土内存在茶叶、葡萄酒或咖啡资源，本城未来 5 回合内 -10% [ICON_Gold] 金币产出（随游戏速度缩放）。",
            "Aqua's unique City Center project. Upon completion, clears Barbarian Outposts and deals 80 damage to all Barbarian units within 5 tiles of the City Center. Also clears nuclear fallout throughout this city's territory and within 2 tiles of the City Center. If Tea, Wine, or Coffee is within this city's territory, the city suffers -10% [ICON_Gold] Gold for 5 turns (scaled by game speed).",
        ),
        (
            "MEGUMIN_CHANT",
            "爆裂咏唱",
            "Explosion Chant",
            fire,
            60,
            cc,
            {},
            "需要本城建成爆裂魔法阵。立即恢复 1 点爆裂魔力。本城下一次爆裂魔法射程 +6 格，爆炸半径由 2 格扩大至 3 格。重复咏唱不叠加。",
            "Requires an Explosion Magic Circle. Restores 1 Mana. The next Explosion from this city gains +6 range and a blast radius of 3 tiles instead of 2. Does not stack.",
        ),
        (
            "DARKNESS_CHARITY",
            "达斯提尼斯家的慈善与宴会",
            "House Dustiness Charity Banquet",
            steel,
            40,
            cc,
            {},
            "达克尼斯专属市中心项目。完成时需国库持有至少 80 [ICON_Gold] 金币：扣除 80 [ICON_Gold] 金币，立即获得 +40 外交支持，并使本城未来 10 回合内每回合 +8 忠诚度（随游戏速度缩放）。",
            "Darkness's unique City Center project. Requires at least 80 [ICON_Gold] Gold in the treasury upon completion: spends 80 [ICON_Gold] Gold to immediately grant +40 Diplomatic Favor and +8 Loyalty per turn in this city for 10 turns (scaled by game speed).",
        ),
        (
            "KAZUMA_STEAL_TRAINING",
            "绝世神偷特训",
            "Master Thief Training",
            trade,
            65,
            cc,
            {},
            "佐藤和真专属市中心项目（需研究“外交部门”市政）。完成后永久 +1 间谍容量并立即在 [ICON_Capital] 首都生成 1 名间谍；未来 10 回合内帝国所有间谍任务耗时减少 25%（随游戏速度缩放，重复完成可刷新持续时间）。和真的间谍首次成功执行“偷窃巨作”或“虹吸资金”任务时，将定向获得专属遗物“克里斯的胖次”。",
            "Kazuma's unique City Center project (requires Diplomatic Service). Upon completion, permanently grants +1 Spy capacity, spawns a Spy in the [ICON_Capital] Capital, and reduces Spy operation time by 25% across the empire for 10 turns (scaled by game speed; repeating refreshes the duration). Kazuma's first successful Great Work Heist or Siphon Funds spy mission grants the unique relic Chris's Panties.",
        ),
    ]:
        t = "PROJECT_" + key
        kind(t, "PROJECT")
        icon(t, "PROJECTS", 15)
        row(
            "Projects",
            ProjectType=t,
            **entry(t, cn, en, desc, eng),
            ShortName="LOC_" + t + "_NAME",
            Cost=cost,
            PrereqDistrict=d,
            RequiredBuilding=circle if owner == fire else None,
            PrereqCivic="CIVIC_DIPLOMATIC_SERVICE" if key.endswith("TRAINING") else None,
            UnlocksFromEffect=1,
            CostProgressionModel="COST_PROGRESSION_GAME_PROGRESS"
            if d == temple
            else "NO_PROGRESSION_MODEL",
            CostProgressionParam1=150 if d == temple else 0,
        )
        mod(owner, "KS_ALLOW", ProjectType=t)
        for y, n in conversion.items():
            row(
                "Project_YieldConversions",
                ProjectType=t,
                YieldType="YIELD_" + y,
                PercentOfProductionRate=n,
            )
