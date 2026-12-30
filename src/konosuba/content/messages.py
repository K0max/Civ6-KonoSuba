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
        "警告：爆炸半径 3 格，己方、友方和中立目标也会受伤！[NEWLINE]点击后选择射程内的可见单元格施放爆裂魔法（基础射程 12，3 阶及以上豆之助附近为 24，眼罩 +6，爆裂咏唱超载再 +6 最高 36）。左键选定目标后需确认发射，再次点击法阵按钮或按 ESC 取消。",
        "Warning! The 3-tile blast also hits your own, allied and neutral targets.[NEWLINE]Click to target a visible tile within range (base 12, 24 near Stage 3+ Chomusuke, +6 with Eyepatch, +6 with Chant Overcharge up to 36). Left-click to choose a target, then confirm; click the spell button again or press ESC to cancel.",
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
    loc(
        "KS_CANCEL",
        "爆炸不分敌我 · 再次点击取消瞄准",
        "Friendly fire is on · Click again to cancel aiming",
    )
    loc(
        "KS_CONFIRM_TARGET",
        "向单元格（{1_X}，{2_Y}）发射爆裂魔法？[NEWLINE]半径 3 格内的单位、城市和改良设施都会受到波及，包括己方目标。",
        "Cast Explosion at ({1_X}, {2_Y})?[NEWLINE]All units, cities and improvements within 3 tiles will be hit, including your own.",
    )
    loc("KS_RETARGET", "重新选点", "Choose another target")
    loc("KS_FIRE", "确认发射", "Confirm launch")
    loc(
        "KS_WAR_WARNING",
        "发射将向以下对象发动突袭战争：{1_Names}。是否宣战并发射？",
        "This will start a surprise war against {1_Names}. Declare war and launch?",
    )
    loc("KS_WAR_FIRE", "宣战并发射", "Declare war and launch")
    loc(
        "KS_WAR_BLOCKED",
        "范围内有当前无法宣战的文明或城邦，请重新选择目标。",
        "You cannot declare war on every affected civilization or city-state. Choose another target.",
    )
    loc(
        "KS_WAR_CHANGED",
        "宣战条件已变化，爆裂魔法已取消。",
        "War conditions changed. Explosion canceled.",
    )
