from .builder import loc


def register():
    loc(
        "KS_DIG_FOUND",
        "考古额外发现的「{1_Name}」已入藏。",
        "Archaeology bonus collected: {1_Name}.",
    )
    loc(
        "KS_DIG_PENDING",
        "考古额外发现「{1_Name}」。收藏槽已满，有空位后将自动入藏。",
        "Archaeology bonus: {1_Name}. It will be collected when a relic slot opens.",
    )
    loc("KS_STEAL_GOLD", "+20 [ICON_Gold] 偷窃成功！", "+20 [ICON_Gold] Steal!")
    loc("KS_GOODY_GOLD", "+50 [ICON_Gold] 绝世幸运！", "+50 [ICON_Gold] Lucky Find!")
    loc("KS_THIEF_GOODY", "+25 [ICON_Gold] 盗贼搜刮！", "+25 [ICON_Gold] Thief Bonus!")
    loc(
        "KS_LUCK_GOLD",
        "超绝幸运！+{1_Num} [ICON_Gold] 金币",
        "Luck Stat! +{1_Num} [ICON_Gold] Gold",
    )
    loc("KS_LUCK_BOOST", "超绝幸运！获得随机灵感！", "Luck Stat! Random Boost!")
    loc(
        "KS_CAST",
        "爆裂魔法  魔力 {1_Num}/1  ·  冷却 {2_Num}",
        "Explosion  Mana {1_Num}/1  ·  CD {2_Num}",
    )
    loc(
        "KS_AIM",
        "点击后选择射程内的可见单元格施放爆裂魔法（基础射程 12，3 阶及以上豆之助附近为 24，眼罩 +6，爆裂咏唱超载再 +6 最高 36）。左键确认发射，右键或 ESC 取消。",
        "Click to target a visible tile within range (base 12, 24 near Stage 3+ Chomusuke, +6 with Eyepatch, +6 with Chant Overcharge up to 36). Left-click to fire; right-click or ESC to cancel.",
    )
    loc(
        "KS_CAST_BUILD",
        "请先在本城市中心建造爆裂魔法阵。",
        "Build an Explosion Magic Circle in this City Center first.",
    )
    loc(
        "KS_CAST_REPAIR",
        "请先修复本城的爆裂魔法阵。",
        "Repair this city's Explosion Magic Circle first.",
    )
    loc("KS_CANCEL", "选取目标中 · 右键取消", "Selecting target · RMB to cancel")
    loc("KS_MANA_BAR", "爆裂魔力 {1_Num}/1", "Explosion Mana {1_Num}/1")
    loc(
        "KS_MANA_BAR_CD",
        "爆裂魔力 {1_Num}/1 · 冷却 {2_Num}",
        "Explosion Mana {1_Num}/1 · CD {2_Num}",
    )
    loc(
        "KS_MANA_TIP_READY",
        "每日一发爆裂魔力（每回合恢复至 1）。点击此处快速选中拥有「爆裂魔法阵」的城市，再点击屏幕下方红色「爆裂魔法」按钮施放。",
        "Daily Explosion Mana (restores to 1 each turn). Click to select a city with an Explosion Magic Circle, then click the red Explosion button at the bottom.",
    )
    loc(
        "KS_MANA_TIP_BUILD",
        "每日一发爆裂魔力（每回合恢复至 1）。尚未建成「爆裂魔法阵」：请先在任意城市的市中心建造「爆裂魔法阵」，选中该城后即可施放爆裂魔法。",
        "Daily Explosion Mana (restores to 1 each turn). Build an Explosion Magic Circle in any City Center first, then select that city to cast Explosion Magic.",
    )
