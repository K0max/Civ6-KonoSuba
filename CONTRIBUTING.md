# 构建与参与开发

[项目首页](README.md) · [实现流程](docs/development.md) · [设计规格](docs/00_MASTER_SPEC.md) · [实机测试](docs/testing.md) · [Steam 发布](docs/publishing.md)

## 从源码构建

使用 Python 3.12 或更高版本和 [uv](https://docs.astral.sh/uv/)。在包含 `pyproject.toml` 的仓库根目录运行以下命令。离线测试与打包无需安装游戏。

```sh
uv sync --locked
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked python -m unittest discover -s tests
uv run --locked konosuba build
```

安装包生成在 `dist/konosuba-<版本号>.zip`。需要使用原版图标、不含自定义立绘的轻量包时，运行 `uv run --locked konosuba build --no-media`。本地部署方法见下方「验证和部署」。

## 修改入口

先在下表找到相关设计和源码。改动数值时，同步更新对应设计稿和中英文文案。玩家操作发生变化时，再更新[创意工坊发布文案](docs/workshop.md)和[实机测试清单](docs/testing.md)。

| 修改内容 | 设计依据 | 代码入口 |
| --- | --- | --- |
| 文明、城市名、共享区域与单位 | [文明设计](docs/00_MASTER_SPEC.md) | [civilization.py](src/konosuba/content/civilization.py) |
| 领袖、议程、专属单位、建筑与项目 | [领袖设计](docs/01_LEADERS.md) | [leaders.py](src/konosuba/content/leaders.py)、[projects.py](src/konosuba/content/projects.py) |
| 总督及晋升 | [总督设计](docs/02_GOVERNORS.md) | [governors.py](src/konosuba/content/governors.py) |
| 遗物、考古、宗教与存档状态 | [遗物与实现](docs/03_RELICS_AND_IMPLEMENTATION.md) | [relics.py](src/konosuba/content/relics.py)、[KS_Core.lua](src/konosuba/gameplay/KS_Core.lua) |
| 战斗、回合事件与领袖技能 | [领袖设计](docs/01_LEADERS.md) | [gameplay/](src/konosuba/gameplay/) |
| 爆裂魔法面板、外交立绘与提示 | [实现流程](docs/development.md) | [ui/](src/konosuba/ui/)、[messages.py](src/konosuba/content/messages.py) |
| 图集、立绘与区域模型引用 | [图片清单](assets/images/manifest.json) | [art.py](src/konosuba/art.py)、[district_art.py](src/konosuba/district_art.py) |

[render.py](src/konosuba/render.py) 负责生成 SQL、XML 和模组清单。编辑源文件即可，构建会覆盖生成文件。新增脚本需在清单中注册。保留已有内部 ID 和存档属性名，如有变更请注明旧存档影响。

## 验证和部署

| 命令 | 用途 |
| --- | --- |
| `uv run konosuba check` | 检查清单、双语文本、图集和 Lua 语法 |
| `uv run konosuba verify` | 在本机游戏数据库副本中检查 SQL、外键、数量和替代关系 |
| `uv run konosuba deploy` | 退出游戏后，验证、备份旧版并部署到 Mods |
| `uv run konosuba status` | 查看模组登记、启用和脚本加载状态 |
| `uv run konosuba logs` | 筛选模组、数据库与 Lua 日志 |
| `uv run konosuba audio` | 准备 Wwise 输入，需要 PATH 中可用的 ffmpeg，详见[音乐说明](assets/music/README.md) |

首次验证若缺少干净的游戏缓存，先禁用本模组，按「风云变幻」规则进入一局游戏后退出。Windows 上若 uv 的 Python 无法写入文档目录，可使用系统 Python 3.12+ 运行 `python src/konosuba/local.py`，它会重新验证、构建并部署。

路径识别失败时，可按需设置环境变量。

| 变量 | 指向目录 |
| --- | --- |
| `CIV6_GAME` | 游戏安装根目录，含 `DLC/Expansion2/Data` |
| `CIV6_DATA` | 游戏本地数据目录，含 `Cache` 与 `Logs` |
| `CIV6_MODS` | 存放各模组文件夹的 `Mods` 目录 |

## 测试与提交

- 玩法事件添加到 [Lua 模拟测试](tests/test_konosuba.lua)，界面状态使用 [test_target.lua](tests/test_target.lua)，构建、部署与回滚使用 [test_build.py](tests/test_build.py)。覆盖正常情况和边界情况。
- 依赖变更用 `uv add` 或 `uv add --dev`，同时提交 `pyproject.toml` 和 `uv.lock`。
- 本地开发记录、游戏数据库、日志、存档、构建产物与备份由 [.gitignore](.gitignore) 排除。公开文档应能在全新克隆中独立阅读。
- 提交合并请求时说明玩法变化、测试命令、实机验证范围和未验证事项。涉及界面时附修改前后的截图。

## 发布交接

合并前确认设计、双语文案与[实机测试清单](docs/testing.md)和实现一致。涉及发布页的改动，请同步核对[多语言标题](docs/workshop-titles.json)和[中文正文](docs/workshop.md)。正文仅保留可直接发布的 Steam BBCode。

[CI](.github/workflows/ci.yml) 在 Windows 和 Linux 上测试并打包，不会上传到 Steam。维护者按 [Steam 创意工坊发布指南](docs/publishing.md)完成预检、私密首发或已有条目更新。
