# 从源码到阿克塞尔模组

[项目首页](../README.md) · [构建与部署](../CONTRIBUTING.md) · [设计规格](00_MASTER_SPEC.md) · [实机测试](testing.md)

## 先看构建产物

按[项目首页](../README.md)的步骤构建后，解压 `dist/konosuba-<版本号>.zip`，打开 `konosuba/konosuba.modinfo`。这份清单决定游戏在什么阶段加载哪些文件。

- **构建时**，Python 读取内容定义和素材，生成 SQL、XML 与资源文件，复制需要在游戏中运行的 Lua 脚本。游戏运行时不需要 Python。
- **进入对局前**，`FrontEndActions` 加载领袖选择所需的配置、文本和图标。领袖没有出现在创建游戏界面时，先查 `KS_Config.sql` 和前端加载动作。
- **进入对局后**，`InGameActions` 加载游戏规则、玩法脚本和界面。项目能在生产列表中出现却没有完成奖励时，先查玩法事件，再核对存档属性。

## 源码如何变成游戏内容

| 环节 | 入口 | 职责 |
| --- | --- | --- |
| 注册内容 | [content/__init__.py](../src/konosuba/content/__init__.py) · [builder.py](../src/konosuba/content/builder.py) | 按顺序执行各模块的 `register()`，收集数据库语句、图标、颜色和中英文文本 |
| 生成资源 | [art.py](../src/konosuba/art.py) · [district_art.py](../src/konosuba/district_art.py) | 生成纹理和图集，为特色区域关联原版地图及战略视图资源 |
| 组装模组 | [render.py](../src/konosuba/render.py) | 输出 SQL、XML 和 `.modinfo`，分别声明前端与对局内加载的文件 |
| 执行玩法 | [KS_Core.lua](../src/konosuba/gameplay/KS_Core.lua) · [KS_Rules.lua](../src/konosuba/gameplay/KS_Rules.lua) | 注册事件、分发项目奖励、读写存档属性，复用射程和伤害等规则 |
| 界面交互 | [KS_Target.xml](../src/konosuba/ui/KS_Target.xml) · [KS_Target.lua](../src/konosuba/ui/KS_Target.lua) | 显示按钮与瞄准范围，通过玩家操作把请求交给玩法脚本 |
| 验证与打包 | [validate.py](../src/konosuba/validate.py) · [database.py](../src/konosuba/database.py) · [cli.py](../src/konosuba/cli.py) | 检查文件清单与脚本，在本机数据库副本中验证 SQL，按清单生成 ZIP |

修改源文件后重新构建。直接编辑 `dist/` 下的输出会在下次构建时丢失。

## 追踪「爆裂咏唱」的实现

在编辑器中搜索 `MEGUMIN_CHANT`，沿下面的顺序阅读项目定义、事件处理和测试。

1. 在 [projects.py](../src/konosuba/content/projects.py) 搜索 `MEGUMIN_CHANT`。该条目设置名称、领袖、造价和区域。注册循环拼出 `PROJECT_MEGUMIN_CHANT`，并为惠惠的项目设置前置建筑。
2. 在 [KS_Core.lua](../src/konosuba/gameplay/KS_Core.lua) 找到 `CityProjectCompleted`。处理函数排除取消的项目，确认领袖和城市，再重置冷却并在项目所在城市写入 `MEGUMIN_OVERCHARGE`。
3. [KS_Rules.lua](../src/konosuba/gameplay/KS_Rules.lua) 根据本城超载状态计算射程和爆炸半径。[KS_Target.lua](../src/konosuba/ui/KS_Target.lua) 用它高亮目标，[KS_Blast.lua](../src/konosuba/gameplay/KS_Blast.lua) 在结算前再次验证目标，成功后消耗超载。
4. 在 [test_konosuba.lua](../tests/test_konosuba.lua) 搜索同一项目 ID，查看如何模拟项目完成、射程与半径变化和施法后的状态。

第一次提交可以只改项目造价。同步更新[领袖设计](01_LEADERS.md)，重新构建并检查 `KS_Projects.sql` 中的 `Cost`。若要改变超载射程，再同步调整共享规则、双语说明和测试断言。

## 定位其他常见改动

| 要修改的行为 | 从哪里开始 | 接着检查什么 |
| --- | --- | --- |
| 历史时刻横幅只有文字 | [moments.py](../src/konosuba/content/moments.py) 中的对象 ID、插图类别与原版备用图 | 核对 `KS_Moments.sql` 和 `KS_Governors.sql` 的 `MomentIllustrations` 记录。自定义插图应为 456 × 332 的 DDS，并列入对局内 `ImportFiles`。 |
| 特色区域能建造但地图上没有模型 | [civilization.py](../src/konosuba/content/civilization.py) 中的 `DistrictReplaces` | [district_art.py](../src/konosuba/district_art.py) 生成的地图及战略视图引用、清单中的 `UpdateArt` |
| 单位在预期时代无法训练 | [civilization.py](../src/konosuba/content/civilization.py) 中的 `UnitReplaces` 和 `UnitUpgrades` | 来源单位的解锁科技和领袖开局科技，参见[数据库校验](../src/konosuba/database.py) |
| 总督调任后加成未移除 | [governors.py](../src/konosuba/content/governors.py) 中的晋升与修正器 | [KS_Council.lua](../src/konosuba/gameplay/KS_Council.lua) 中按回合更新的状态 |
| 施法按钮没有出现 | [KS_Target.xml](../src/konosuba/ui/KS_Target.xml) 与 [KS_Target.lua](../src/konosuba/ui/KS_Target.lua) | 界面上下文的可见性、当前领袖和城市选择，参见[界面模拟测试](../tests/test_target.lua) |

## 加载页和结算页

原版 `LoadScreen.lua` 在 `LoadScreenContentReady` 时合并领袖和文明的特色条目。`Civ6Common.lua` 会遍历 `GameInfo.Units`，每个匹配文明特性的单位 ID 都会生成一项。同名、共用图标和已过时的生产条目仍会列出。

加载页通过 `Civ6Common → ToolTipHelper → TechAndCivicUnlockables` 加载以 `TechAndCivicUnlockables_` 开头的脚本。[加载页扩展](../src/konosuba/ui/TechAndCivicUnlockables_KonoSuba.lua) 在此时注册监听，等原版特性查询函数定义完毕后才安装过滤器。它仅在含有 `FeaturesStack` 的页面运行，保留每个职业的首条记录，不改生产和科技数据。检查 `Lua.log` 中的 `LoadScreen trait filter installed` 和 `LoadScreen CIVILIZATION_AXEL unit entries: 7 -> 2`，可以区分脚本未执行和过滤结果错误。

原版 `EndGameMenu.lua` 在初始化前加载 `EndGameMenu_*`。它读取和加载页相同的 `LoadingInfo.ForegroundImage`，但按纹理原始尺寸从画面中心向右 92 个界面单位开始绘制。[结算页扩展](../src/konosuba/ui/EndGameMenu_KonoSuba.lua) 只替换本模组四位领袖的结算图。低于 1024 的界面高度使用 512 × 720 的专用图，其余使用 512 × 1024 的选人图。排查高分辨率问题时以 `Lua.log` 的 `EndGameMenu portrait` 记录为准，界面缩放会改变逻辑尺寸。

## 验证改动

先运行 `uv run --locked konosuba check` 和自动化测试。有本机游戏缓存时，再运行 `uv run --locked konosuba verify`。数据库校验能检查记录和关联关系，地图渲染、输入响应及游戏事件顺序仍需[实机验证](testing.md)。具体命令与部署路径见[贡献指南](../CONTRIBUTING.md)。
