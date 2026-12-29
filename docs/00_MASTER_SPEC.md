# 阿克塞尔文明设计与数值

[项目首页](../README.md) · [实现流程](development.md) · [领袖](01_LEADERS.md) · [总督](02_GOVERNORS.md) · [遗物与实现](03_RELICS_AND_IMPLEMENTATION.md) · [实机测试](testing.md)

> **设计定位**：娱乐向、风味还原优先的《为美好的世界献上祝福！》主题 Mod，允许适度超模，但所有数值与规则必须在四份设计文档中保持严格一致。

## 1. 全局命名与架构
- **文明 Type**：`CIVILIZATION_AXEL`
- **领袖 Type**：`LEADER_AQUA`、`LEADER_MEGUMIN`、`LEADER_DARKNESS`、`LEADER_KAZUMA`
- **总督 Type**：`GOVERNOR_WIZ`、`GOVERNOR_VANIR`、`GOVERNOR_IRIS`、`GOVERNOR_YUNYUN`、`GOVERNOR_CHRIS`、`GOVERNOR_LUNA`
- **伟人 Type**：`GREAT_PERSON_INDIVIDUAL_CECILY`（赛西莉，阿库娅开局赠送）
- **数据持久化**：所有动态状态统一通过 `Player:SetProperty(key, val)` 与 `City:SetProperty(key, val)` 存储。
- **游戏速度适配**：涉及“回合数”的冷却与持续时间，以标准速度（Standard）为基准值。

## 2. 文明共享能力与特色内容：阿克塞尔 (`CIVILIZATION_AXEL`)

### 2.1 文明能力：《美好的世界》(`TRAIT_CIVILIZATION_WONDERFUL_WORLD`)
- **奇观与基建热潮**：所有城市建造与修复建筑生产力 **`+100%`**（自然灾害建筑/改良免疫由总督维兹与克里斯提供，因引擎底层 `EFFECT_ADJUST_PREVENT_STRUCTURAL_DAMAGE` 仅支持总督级挂载）。
- **幸福度拉满**：所有城市基础宜居度 **`+3`**。

### 2.2 共享特色区域一：冒险者公会 (`DISTRICT_ADVENTURERS_GUILD`)
- **替代目标**：`DISTRICT_ENCAMPMENT`（军营）
- **解锁科技**：`TECH_BRONZE_WORKING`（青铜器）
- **基础造价**：`43` 生产力（原版 `54`，约 `-20%`）
- **基础产出与槽位**：
  - 宜居度 `+1`；金币 `+2`；继承军营防御与军事训练职能
  - 遗物收藏：采用「**内部建筑 + 真实旅游业绩 Modifier**」模拟收藏（不强制依赖原生巨作拖拽/交易界面）。
- **相邻加成**：每相邻 `2` 个区域 `+1` 金币；相邻 `CITY_CENTER` `+1` 金币。
- **讨伐赏金（Lua）**：在任意拥有该区域的城市市中心 `5` 格范围内清除蛮族营地时，奖励：`+50` 金币、`+15` 文化、`+15` 科技；击杀蛮族单位时，奖励：`+15` 金币，并使攻击者回复 `15` 点生命值。（若该城由总督 `GOVERNOR_LUNA` 就职且点出左 L1 晋升，赏金翻倍。）
- **招募优惠**：建成该区域的城市中，使用金币购买军事单位费用 **`-50%`**（不含平民单位）。
- **首座公会奖励**：每位玩家首次建成冒险者公会时免费获得圣剑「啾啾丸」。若无空闲遗物槽，待有空位后发放。

### 2.3 共享特色区域二：酒馆 (`DISTRICT_AXEL_TAVERN`)
- **替代目标**：`DISTRICT_ENTERTAINMENT_COMPLEX`（娱乐中心）
- **解锁市政**：`CIVIC_GAMES_RECREATION`（竞技与娱乐）
- **基础造价**：`43` 生产力（原版 `54`，约 `-20%`）
- **基础产出**：宜居度 **`+2`**（原版 `+1`）、金币 **`+2`**、食物 **`+2`**、文化 **`+1`**。
- **相邻加成**：每相邻 `1` 个 `CITY_CENTER`（市中心）或 `DISTRICT_ADVENTURERS_GUILD`（冒险者公会），额外 **`+2` 金币、`+1` 文化**。
- **风味联动**：作为阿库娅 `PROJECT_AXIS_BANQUET`（大宴会艺：花鸟风月）的前置区域；位于该区域旁边的和真 `IMPROVEMENT_SUCCUBUS_CAFE`（梦魔咖啡厅）同样触发相邻加成。

### 2.4 共享特色单位：红魔族法师 (`UNIT_CRIMSON_MAGE`)
- **替代目标**：`UNIT_MACHINE_GUN`（机关枪队，全阿克塞尔文明 4 位领袖共享）
- **解锁科技**：`TECH_ADVANCED_BALLISTICS`（高级弹道学，原子能时代）。从野战加农炮升级，惠惠开局获得的弹道学仅解锁野战加农炮。
- **立绘资源**：`assets/images/units/crimson_mage.png`
- **基础面板**：造价 `540` 生产力（与原版一致），维护费 `6` 金币，移动力 `2`，视野 `3`（原版 `2`），射程 `2`，远程战斗力 **`91`**（原版 `85`），近战战斗力 `65`（原版 `70`）。
- **专属特性**：
  - **中二名号·高昂咏唱**：主动攻击时远程战斗力 **`+5`**；每次击杀敌方单位额外为帝国提供 **`+15` 文化值**（摆完 Pose 装逼）。
  - **机动施法**：无视丘陵与森林移动力惩罚。
  - **魔力共鸣（惠惠联动）**：由惠惠（`LEADER_MEGUMIN`）操控并击杀敌方文明/城邦单位时，有 `20%` 概率（`Game.GetRandNum()`）使帝国 `MEGUMIN_EXPLOSION_CD` `-1` 回合（立即恢复爆裂魔力）。
  - **脆皮法师**：防御时战斗力 `-5`。

### 2.5 共享特色单位：盗贼 (`UNIT_AXEL_THIEF`)
- **替代目标**：`UNIT_SCOUT`（侦察兵，全阿克塞尔文明 4 位领袖共享）
- **解锁条件**：远古开局可造（与原版侦察兵一致）
- **立绘资源**：`assets/images/units/axel_thief.png`
- **基础面板**：造价 `30` 生产力（与原版一致），维护费 `0` 金币，移动力 **`4`**（原版 `3`），视野 **`3`**（原版 `2`），近战战斗力 **`14`**（原版 `10`）。
- **专属特性**：
  - **潜伏（Lurk）**：仅相邻敌方单位可见（隐身侦察，开局探图/踩蘑菇极爽）。
  - **偷窃（Steal）！**：攻击敌方单位时有 `40%` 概率（`Game.GetRandNum()`）顺手偷取 `20` 金币；踩踏部落村庄（蘑菇）额外再附带 `+25` 金币（若由和真操控，可与领袖能力叠加）。
  - **脱逃大师**：无视丘陵与森林移动力惩罚；掠夺改良设施仅消耗 `1` 点移动力。
- **专属晋升树（`PROMOTION_CLASS_AXEL_THIEF`，7 项，与天生特性零重叠）**：

| 左分支 | 层级 | 右分支 |
| :---: | :---: | :---: |
| **【L1】鹰眼**<br>视野穿透树林与雨林 | L1 | **【L1】阴影步**<br>攻击后可继续移动 |
| **【L2】疾行**<br>移动力 `+1` | ↓　L2　↓ | **【L2】脱身术**<br>无视 ZOC 与河流移动惩罚 |
| **【L3】远眺**<br>视野 `+1` | ↓　L3　↓ | **【L3】背刺要害**<br>所有情况下 `+20` 战斗力 |
| | ↘　L4　↙<br>**【终极】绝世神偷**<br>防远程 `+10`、中立领土额外回血、移动力再 `+1` | |

## 3. 城市名列表（`CityNames`，共 18 座）
第一城默认固定为 **阿克塞尔 (`Axel`)**，其余按原作地理重要性、城镇特色和剧情出场顺序排列：

| 顺序 | 中文名 | 英文名 | 设定备注 |
| :---: | :--- | :--- | :--- |
| 1 | 阿克塞尔 | Axel | 首都，新手城镇，冒险者公会大本营 |
| 2 | 阿尔坎雷蒂亚 | Alcanretia | 水与温泉之都，阿克西斯教团总部所在地 |
| 3 | 红魔族之里 | Crimson Demon Village | 惠惠与芸芸的故乡，全员中二高智商 |
| 4 | 贝尔泽尔格王都 | Belzerg Capital | 王国政治中心，爱丽丝所在地 |
| 5 | 阿克塞尔郊外 | Axel Outskirts | 惠惠早期每天去炸无头骑士城堡的地方 |
| 6 | 艾尔罗德 | Elroad | 与贝尔泽尔格相邻的赌城/商业都市 |
| 7 | 乌鲁克 | Uruk | 前线要塞/军事重镇（原作里常被提及的边境防线） |
| 8 | 贝尔泽尔格港 | Belzerg Port | 王国贸易港口 |
| 9 | 阿尔坎雷蒂亚温泉街 | Alcanretia Hot Springs | 著名旅游与传教圣地 |
| 10 | 无头骑士之城 | Beldia's Castle | 原作前期被惠惠炸到崩溃的废弃城堡 |
| 11 | 机动要塞毁灭者遗址 | Destroyer Ruins | 曾经被和真小队打爆的古代兵器坠落点 |
| 12 | 红魔族学院 | Crimson Magic Academy | 培养爆裂/上级魔法师的学园 |
| 13 | 达斯提尼斯领 | Dustiness Estate | 达克尼斯家族的贵族封地 |
| 14 | 阿克塞尔公会镇 | Axel Guild Town | 围绕冒险者公会发展的新兴市镇 |
| 15 | 阿克西斯温泉乡 | Axis Springville | 狂热教徒聚集的温泉分部 |
| 16 | 厄里斯教大教堂 | Eris Cathedral | 厄里斯教在王都的宗教中心 |
| 17 | 巴尼尔魔道具店街 | Vanir's District | 维兹与巴尼尔经营奇葩魔道具的商业街区 |
| 18 | 王城郊外 | Royal Outskirts | 和真与克里斯曾夜潜王城偷神器的外围区域 |

## 4. 美术资源目录规范
- `assets/images/leaders/`：4 位领袖立绘（`aqua.png`、`megumin.png`、`darkness.png`、`kazuma.png`）
- `assets/images/governors/`：6 位总督立绘（`wiz.png`、`vanir.png`、`iris.png`、`yunyun.png`、`chris.png`、`luna.png`）
- `assets/images/great_people/`：专属伟人立绘（当前含 `cecily.png`）
- `assets/images/units/`：专属单位立绘（`chomusuke.png`、`crimson_mage.png`、`crusader_darkness.png`、`axel_thief.png`）
