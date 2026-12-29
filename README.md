# Civ6-KonoSuba

本仓库用于开发和维护《文明 VI：风云变幻》的阿克塞尔文明 Mod。模组取材于《为美好的世界献上祝福！》，包含阿库娅、惠惠、达克尼斯和佐藤和真四位领袖，以及专属区域、单位、总督、遗物和城市项目。

仓库包含模组源码、美术素材、音乐清单、设计规格、构建工具和自动化测试。Python 负责生成游戏数据和打包，Lua 负责对局逻辑与界面交互。

[实现流程](docs/development.md) · [贡献指南](CONTRIBUTING.md) · [设计规格](docs/00_MASTER_SPEC.md) · [实机测试](docs/testing.md) · [Steam 发布](docs/publishing.md)

## 快速构建

准备 Python 3.12+ 和 [uv](https://docs.astral.sh/uv/)。在克隆后的仓库根目录执行以下命令。

```sh
uv sync --locked
uv run --locked konosuba check
uv run --locked python -m unittest discover -s tests
uv run --locked konosuba build
```

构建产物位于 `dist/konosuba-<版本号>.zip`。源码构建和离线测试无需安装游戏。要在本机验证数据库或部署到 Mods 目录，请参阅[贡献指南](CONTRIBUTING.md)。

## 源码导航

| 目录 | 内容 |
| --- | --- |
| [src/konosuba/content/](src/konosuba/content/) | 文明、领袖、总督、项目、遗物与双语文本定义 |
| [src/konosuba/gameplay/](src/konosuba/gameplay/) | 回合与战斗事件、技能结算、存档状态 |
| [src/konosuba/ui/](src/konosuba/ui/) | 爆裂魔法交互与外交界面 |
| [src/konosuba/](src/konosuba/) | 资源生成、模组清单、数据库验证、打包与部署 |
| [assets/](assets/) | 美术素材与资源清单，音乐文件仅保留在本地 |
| [tests/](tests/) | Python 测试与 Lua 离线模拟 |
| [docs/](docs/) | 设计规格、实现流程、实机测试与发布资料 |

首次阅读源码时，可从[「爆裂咏唱」的实现流程](docs/development.md)了解一个城市项目如何注册、加载、结算和测试。

## 验证与发布

[GitHub Actions](.github/workflows/ci.yml) 在 Windows 和 Linux 上执行代码检查、自动化测试和 ZIP 打包。界面、地图渲染和游戏事件需要按[实机测试清单](docs/testing.md)验证。

| 目标 | 命令 | 结果 |
| --- | --- | --- |
| 本地部署 | `uv run --locked konosuba deploy` | 验证并更新本机 Mods 目录 |
| 离线发布预览 | `uv run --locked konosuba publish` | 检查[标题](docs/workshop-titles.json)、[正文](docs/workshop.md)和模组文件，不连接 Steam |
| Steam 只读预检 | `python src/konosuba/workshop.py --titles-only --check-steam` | 在 Windows 上检查 SDK 与 Steam 登录，不上传 |

**首次发布前请阅读 [Steam 创意工坊发布指南](docs/publishing.md)**，了解如何创建私密条目、保存条目 ID、同步五种语言的标题，以及在上传中断后恢复。Git 提交、CI 和本地部署均不会触发 Steam 发布。

## 许可与声明

原创代码采用 [MIT 许可证](LICENSE)。本项目为非营利同人社区模组，与 Firaxis Games、2K 或原作版权方无隶属关系。代码许可证不涵盖第三方美术与音频，分发或上传创意工坊前请核对素材授权。
