# 遗物、宗教与实现约定

[项目首页](../README.md) · [实现流程](development.md) · [文明设计](00_MASTER_SPEC.md) · [实机测试](testing.md)

## 1. 专属遗物池（内部建筑 + 真实旅游业绩 Modifier 模拟收藏）
所有遗物不加入原版随机池，采用**「内部建筑 + 真实旅游业绩 Modifier」模拟收藏**（不接入原生巨作拖拽与交易界面，确保 100% 稳定生效）。

| 遗物 ID | 名称 | 基础产出（`GreatWork_YieldChanges`） | 旅游业绩 | 附加特效（Lua 检测持有） | 触发条件 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `RELIC_AXIS_SOAP` | 阿克西斯教的肥皂与入教书 | `+6` 信仰 | `+4` | 放置该遗物的城市传教压力 `+15%` | 阿库娅首次完成 `PROJECT_AXIS_PROSELYTIZE` |
| `RELIC_CHUNCHUNMARU` | 圣剑「啾啾丸」 | `+3` 文化、`+2` 信仰 | `+6` | 放置该遗物的城市 `+2` 金币、`+1` 宜居度 | 首座冒险者公会建成时免费赠送，每位玩家限一次 |
| `RELIC_MEGUMIN_EYEPATCH` | 惠惠的眼罩 | `+5` 文化 | `+10` | **惠惠爆裂魔法射程 `+6` 格**（基础 `12`→`18`，豆之助延伸 `24`→`30`，叠加咏唱超载最高 `36`） | 惠惠首次发射爆裂魔法 |
| `RELIC_CHRIS_PANTIES` | 克里斯的胖次 | `+4` 金币 | `+12` | 每回合外交支持 `-1`（外交吐槽） | 和真间谍首次成功偷窃巨作/虹吸资金 |
| `RELIC_WIZ_JUNK` | 维兹魔道具店的神奇废品 | `+3` 科技、`+2` 文化 | `+4` | 放置该遗物的城市建筑维护费 `-20%`（Lua 每回合返还金币） | 维兹点出终极晋升 |
| `RELIC_VANIR_MASK` | 巴尼尔的假面 | `+3` 信仰、`+4` 金币 | `+8` | 外交能见度 `+1` | 巴尼尔点出终极晋升 |

### 1.1 考古额外奖励

- 阿克塞尔四位领袖共用。新文物入馆时监听 `Events.GreatWorkCreated`，按文物实例编号记录 `KS_DIG_WORK_<编号>`，一次发掘只判定一次，保留原版文物。普通巨作、原版宗教遗物和文物移动不参与。
- 每次有 30% 概率从尚未持有且未预留的六件专属遗物中等概率抽取一件。候选为空时不消耗随机数。
- 每位玩家每件遗物只有一个 `KS_PENDING_<遗物ID>`。定向奖励记为 `true`，考古奖励记为 `dig`。两者重合时合并为定向奖励，不重复、不补抽。
- 入藏使用冒险者公会或阿克西斯教团总部的空槽。槽满时保留预留记录，回合开始时先处理定向奖励，再处理考古奖励。

## 2. 自定义宗教与伟人规范

### 2.1 自定义宗教（`KS_Civ.sql`）
必须在 `Types`、`Religions`、`FavoredReligions` 表中注册，并**直接复用原版宗教图标与配色**（阿克西斯教复用佛教 `RELIGION_BUDDHISM`，厄里斯教复用天主教 `RELIGION_CATHOLICISM`）：
- **`RELIGION_AXIS_CHURCH`（阿克西斯教）**
  - 代表色：阿库娅亮蓝（主色 `#29B6F6` / 辅色 `#E1F5FE`）
  - 最爱领袖：`LEADER_AQUA`
  - 推荐默认信条：高传教压力 + 信仰购兵/娱乐方向（如“职业道德”、“圣殿”风格）
- **`RELIGION_ERIS_CHURCH`（厄里斯教）**
  - 代表色：圣洁银白/淡金（主色 `#ECEFF1` / 辅色 `#FFD54F`）
  - 最爱领袖：`LEADER_DARKNESS`
  - 联动：`GOVERNOR_CHRIS` 右 L1「垫子什么的才没有！」在主流宗教为厄里斯教时翻倍信仰与传教压力。

### 2.2 专属伟人：赛西莉 (`GREAT_PERSON_INDIVIDUAL_CECILY`)
- **注册表**：`Types`、`GreatPersonIndividuals`（`GreatPersonClassType = GREAT_PERSON_CLASS_PROPHET` 或独立不入全局池的专属类，通过 Lua 在阿库娅开局第 1 回合直接生成于首都）。
- **立绘**：`assets/images/great_people/cecily.png`
- **行为**：激活后直接创立 `RELIGION_AXIS_CHURCH`（阿克西斯教），无视原版大预言家剩余数量限制。

## 3. 状态键清单 (`Player:SetProperty` / `City:SetProperty`)

### 3.1 Player 级
- `AQUA_DEBT_BALANCE` (`integer`)：阿库娅累计真实赤字（>= 0），国库为负时自动垫回 `0` 并计入此键；每回合正收入的 `50%` 优先抵扣。
- `KS_MANA` (`integer`)：爆裂魔力计数，上限 **`1`**，每回合 **`+1`**（发射消耗 `1` 点，次回合自动补满；同步显示于屏幕顶部中央常驻魔力条与底部红色爆裂魔法发射按钮，不注册战略资源表）。
- `MEGUMIN_EXPLOSION_CD` (`integer`)：爆裂魔法剩余冷却回合数（`0` 时 `KS_MANA = 1`）。
- `MEGUMIN_HAS_FIRED` (`boolean`)：是否已首次发射爆裂魔法。
- `MEGUMIN_OVERCHARGE` (`boolean`)：完成 `PROJECT_MEGUMIN_CHANT` 后为 `true`，下一次爆裂魔法射程额外 **`+6` 格**（发射后重置为 `false`）。
- `CHOMUSUKE_SLEEP_TURNS` (`integer`)：豆之助假死回首都后虚弱休眠剩余回合数（`1~3` 阶 `3` 回合，`4` 阶 `2` 回合，期间移动力锁定为 `0`、每回合回血 `30`）。
- `CHOMUSUKE_STAGE` (`integer`)：豆之助当前进化阶段（`1~4`，仅取玩家自身**市政树时代**）。
- `CHOMUSUKE_BONUS_STR` (`integer`)：豆之助魔力吞噬累计永久近战战斗力加成（`0~30`，其中蛮族阵亡上限 `+10` `CHOMUSUKE_BARB_STR`，文明/城邦阵亡上限 `+20` `CHOMUSUKE_CIV_STR`）。
- `AXEL_OWNED_RELICS` (`string`)：已发放专属遗物 ID 的逗号分隔列表，防止重复抽取。

### 3.2 City 级
- `CITY_EXHAUSTED_TURNS` (`integer`)：惠惠发射城市剩余趴地回合数。
- `CITY_PURIFICATION_DEBUFF` (`integer`)：阿库娅净化奢侈品后的金币减益剩余回合数。
- `CITY_BANQUET_BUFF` (`integer`)：阿库娅花鸟风月宜居度增益剩余回合数。

## 4. 玩法脚本与界面约定
- **破产垫资兜底（`KS_Aqua.lua`）**：优先监听 `Events.PlayerTurnActivated`（辅以 `Events.TurnBegin`）若阿库娅国库 `< 0`，将亏空转入 `AQUA_DEBT_BALANCE` 并垫平国库至 `0`（接受现有兜底时机）；正收入的 `50%` 自动抵扣债务；当 `AQUA_DEBT_BALANCE > 0` 时，挂载全城宜居度 `-2` 与全军战力 `-3` 的 Modifier。
- **豆之助去 DLC 依赖（`KS_Blast.lua`）**：**不继承秘密结社模式吸血鬼模板**，采用独立 `UNIT_CHOMUSUKE` + 纯 Lua 拦截假死并在首都重新生成（防重复），保留 `CHOMUSUKE_BONUS_STR` 与 `CHOMUSUKE_STAGE`，以 `1` HP 复活并进入 `3/2` 回合休眠。
- **惠惠魔力与开局赠科技**：通过 `KS_MANA`（上限 `1`、每回合 `+1`）驱动每日一发爆裂魔法；惠惠开局通过 Lua `SetTech(idx, true)` 无视前置免费解锁 10 项科技（`TECH_ASTROLOGY`、`TECH_WRITING`、`TECH_MASONRY`、`TECH_MILITARY_ENGINEERING`、`TECH_SIEGE_TACTICS`、`TECH_GUNPOWDER`、`TECH_BALLISTICS`、`TECH_CHEMISTRY`、`TECH_NUCLEAR_FISSION`、`TECH_ROCKETRY`）。豆之助进化判定仅取**市政树时代**。
- **达克尼斯外交**：被**任何文明**宣战时好感 `+15`；与任意已遇见的主要文明处于交战状态时，每回合对其好感额外 `+2`（上限 `+20`）。
- **和真能力调整**：移除 `EFFECT_ADJUST_CITY_CAN_PURCHASE_DISTRICTS` 区域金币购买权限，替换为帝国所有城市金币产出 `+20%` 的标准 `Modifier`。
- **动态数值结算（`KS_Council.lua` / `KS_Battles.lua`）**：
  - `Events.GoodyHutReward` 监听和真踩蘑菇额外 `+50` 金币与盗贼额外 `+25` 金币，通过 `F.float(...)` 经由 `ExposedMembers.KS_Float` 桥接至 UI 层安全触发飘字提醒。
  - `Events.TurnBegin` 计算巴尼尔负宜居度与厌战转金币/文化、芸芸按盟友数阶梯加成、露娜 6 格内公会赏金翻倍与厌战补偿。
- **随机与本地化**：所有随机逻辑统一使用 `Game.GetRandNum()`；`KS_Text.xml` 同时提供 `zh_Hans_CN` 与 `en_US` 文本。
- **独立 UI 挂载（`KS_Target.xml` / `KS_Target.lua`）**：通过 `AddUserInterfaces` 加载独立全屏上下文 `KonoSubaTarget`，不修改原版 `CityPanel.lua`；顶部中央常驻显示「爆裂魔力 1/1」按钮（点击快速选中拥有爆裂魔法阵的城市），选中己方城市时在屏幕中下方显示红色 `ButtonRed`「爆裂魔法」按钮，法阵未建或遭劫掠时禁用并提示原因；点击高亮 **`12 / 24 / 30 / 36`** 格射程地块，左键确认调用 `UI.RequestPlayerOperation(..., PlayerOperations.EXECUTE_SCRIPT, { OnStart = "MeguminCastExplosion", CityID = ..., TargetX = ..., TargetY = ... })`。

## 5. 实际产物与源码目录
- **Generated Database (`SQL/XML`)**：`KS_Civ.sql`、`KS_Config.sql`、`KS_Leaders.sql`、`KS_Governors.sql`、`KS_Projects.sql`、`KS_Relics.sql`、`KS_Text.xml`
- **Gameplay Lua**：`KS_Core.lua`、`KS_Rules.lua`、`KS_Aqua.lua`、`KS_Blast.lua`、`KS_Battles.lua`、`KS_Council.lua`
- **UI Lua/XML**：`KS_Target.lua`、`KS_Target.xml`、`KS_Diplomacy.lua`、`KS_Diplomacy.xml`
- **Assets**：`assets/images/{leaders,governors,great_people,units}/`
