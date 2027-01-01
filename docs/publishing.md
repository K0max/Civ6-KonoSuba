# 发布到 Steam 创意工坊

[项目首页](../README.md) · [开发与部署](../CONTRIBUTING.md) · [实机验收](testing.md) · [发布配置](../workshop.json) · [页面正文](workshop.md)

本指南适用于从仓库源码发布阿克塞尔文明 Mod 的维护者。以下命令在 Windows PowerShell 中运行，工作目录为仓库根目录。

**只有带 `--submit` 的发布命令会写入 Steam。** Git 提交、推送、CI 打包和本地 `deploy` 都不会更新创意工坊。首次发布用 `--create`，更新时默认使用仓库根目录 [workshop.json](../workshop.json) 中的 `item_id`。如果之前用官方上传器发布过，请直接使用原条目的 ID。

## 1. 准备发布环境

- 安装系统 Python 3.12+、[uv](https://docs.astral.sh/uv/) 和 PowerShell。推荐使用 64 位 PowerShell 7。
- 在 Steam 库的「工具」中安装 Sid Meier’s Civilization VI Development Tools（SDK），登录将要发布或拥有条目的 Steam 账号。脚本使用 SDK 的 `ModUploader` 目录下的 Steamworks.NET 和原生 DLL。
- 核对 [pyproject.toml](../pyproject.toml) 的包版本、[render.py](../src/konosuba/render.py) 的模组整数版本及本次发布内容。更新已有模组时保留 UUID。
- 首次创建必须提供封面。若替换仓库中的封面，请使用小于 1 MiB 的 PNG 或 JPEG。核对封面、截图与模组素材的分发授权。

SDK 安装在其他 Steam 库时，可在当前 PowerShell 会话中指定根目录。请按实际路径修改，路径最后一级应是 SDK 文件夹。

```powershell
$env:CIV6_SDK = "D:\SteamLibrary\steamapps\common\Sid Meier's Civilization VI SDK"
```

## 2. 验证构建与登录

先运行离线检查，再连接 Steam 做只读检查。建议发布前保存本次改动并确认工作区内容，因为上传工具读取的是当前磁盘上的源码，未提交的改动也会参与构建。

```powershell
uv sync --locked
uv run --locked python -m unittest discover -s tests
uv run --locked konosuba publish
python src/konosuba/workshop.py --titles-only --check-steam
```

离线预览会打印五种语言的标题，生成并验证模组文件，结束后清理临时目录。只读检查成功时会看到 `Civilization VI SDK and Steam login OK.` 和 `OK`。这只能确认本机环境可用，实际上传权限与结果以提交时 Steam 返回的信息为准。

发布前还应按[实机测试清单](testing.md)验收本次改动。需要本机数据库校验时运行 `uv run --locked konosuba verify`。

## 3. 首次创建私密条目

仓库已提供 [创意工坊封面](../assets/workshop/cover.jpg)（1024 × 1024 JPEG），并单独保留了[原图](../assets/workshop/cover-source.jpg)。以下命令只检查封面、模组构建和 Steam 登录，不会创建条目。

```powershell
python src/konosuba/workshop.py --create --check-steam
```

确认预检通过且账号正确后，运行以下命令创建条目并上传。

```powershell
python src/konosuba/workshop.py --create --submit
```

1. 看到 `Created Workshop item ...` 时，立即保存其中的数字 ID。脚本会打印它，不会自动写入仓库。即使后续上传失败，也应先检查这个条目。
2. 如果 Steam 要求接受[创意工坊协议](https://steamcommunity.com/sharedfiles/workshoplegalagreement)，按提示完成后，用原 ID 和封面继续更新。重复运行 `--create` 可能产生多个条目。
3. 等待五种语言分别显示 `Completed`，检查最后一行是否为 `OK`。首次完整更新会将条目设为私密。
4. 在 Steam 中核对可见性、标题、正文、封面和分类，按需补充截图和依赖说明。订阅测试时先把手动安装的副本移出 Mods 目录，避免重复加载。验收完成后再到 Steam 页面调整公开范围。

## 4. 更新已有条目

[本模组的工坊条目](https://steamcommunity.com/sharedfiles/filedetails/?id=3867820157) 已写入配置。维护其他模组时，请先修改 `item_id`，或用 `--item-id ID` 临时指定目标。发布前核对预检输出中的 ID。

```powershell
python src/konosuba/workshop.py --metadata-only --check-steam
```

确认页面确实是本模组。脚本会检查所属游戏和账号，无法区分同一账号发布的多个《文明 VI》模组。**已有公开条目更新后仍为公开状态。**

根据改动选择以下一种操作。

| 目的 | 命令 |
| --- | --- |
| 只同步五种语言的标题，保留正文、文件和封面 | `python src/konosuba/workshop.py --titles-only --submit` |
| 更新五种标题、中文正文和分类，保留文件与封面 | `python src/konosuba/workshop.py --metadata-only --submit` |
| 更新模组文件、全部标题和正文，保留封面 | `python src/konosuba/workshop.py --submit` |
| 完整更新并替换封面，或首次创建中断后补传封面 | `python src/konosuba/workshop.py --preview --submit` |

目标优先级由高到低为 `--item-id`、环境变量 `CIV6_WORKSHOP_ID`、配置中的 `item_id`。`--create` 忽略已有 ID，首次创建后请把新 ID 以字符串形式写入配置。首次创建和 `--metadata-only` 会用 `tags` 覆盖现有分类。常规文件更新和 `--titles-only` 保留现有分类。首次创建自动读取 `preview`，后续更新加 `--preview` 才会替换封面，也可用 `--preview PATH` 指定其他图片。

## 5. 发布机制

### 哪些文件会送到 Steam

| 输入 | 发布时如何使用 |
| --- | --- |
| [workshop.json](../workshop.json) | `item_id` 指定条目，`game_app_id` 和 `sdk_app_id` 指定游戏和 SDK。`tags` 指定分类，`titles` 按 Steam 语言代码配置标题，必须包含 english，每个标题最多 128 个 UTF-8 字节。`description` 和 `preview` 路径相对于仓库根目录 |
| [workshop.md](workshop.md) | 使用一份中文 BBCode 正文，去除首尾空白后最多 7999 个 UTF-8 字节。完整更新会覆盖这五种语言原有的正文翻译 |
| 当前源码与构建素材 | 重新生成并校验临时模组目录，向 Steam 提交包含 `konosuba.modinfo` 的目录。不会直接上传仓库或复用 `dist/` 中的 ZIP |
| `--preview` 指向的图片 | 作为条目封面单独提交。该参数指定图片，是否实际上传由 `--submit` 决定 |

### 一次命令为什么有五次提交

[workshop.py](../src/konosuba/workshop.py) 解析参数、校验文案与封面、准备文件，再由 [workshop.ps1](../src/konosuba/workshop.ps1) 通过 Steamworks.NET 与当前 Steam 客户端通信。项目提供两个命令入口。系统 Python 入口把构建交给 uv，适用于 uv 环境无法初始化 Steam 的情况。

| 标识 | 用途 |
| --- | --- |
| SDK AppID `404350` | 确认当前连接的是《文明 VI》SDK |
| 游戏 AppID `289070` | 指定创意工坊条目所属的游戏 |
| 模组 UUID | 游戏在 `.modinfo` 中识别本模组的标识 |
| `PublishedFileId` | Steam 为创意工坊条目分配的数字 ID，后续更新复用 |

首次发布通过 `CreateItem` 取得条目 ID。之后每次调用 `StartItemUpdate` 开始一次更新，使用 `SetItemUpdateLanguage` 指定语言，再设置标题、可选正文等字段。脚本调用 `SubmitItemUpdate` 后等待异步结果，成功才继续下一种语言。详见 Valve 的[创意工坊实现指南](https://partner.steamgames.com/doc/features/workshop/implementation)和 [ISteamUGC 接口](https://partner.steamgames.com/doc/api/ISteamUGC#SetItemUpdateLanguage)。

英文始终先提交，其余语言按配置顺序提交。当前顺序为 `english → schinese → tchinese → japanese → koreana`。五次提交指向同一条目。完整更新只在英文步骤发送共享模组文件和可选封面。页面标题的语言数量与游戏内翻译相互独立。

## 6. 故障与恢复

| 现象 | 处理方式 |
| --- | --- |
| 找不到 DLL 或 SDK AppID 不符 | 检查 `CIV6_SDK` 和 SDK 安装完整性，确认目录内有 `ModUploader/steam_appid.txt` |
| Steam 初始化失败 | 检查桌面客户端已登录，使用系统 Python 运行本页的只读检查。确认 PowerShell 可以运行项目脚本 |
| 条目归属检查失败 | 确认当前账号、游戏及页面 ID。不要填入游戏 AppID、UUID 或合集 ID |
| 某个语言步骤失败或超时 | 先查看条目和最后一条 `Completed` 记录。已成功步骤不会自动回滚。确认文件和正文已正确上传后，若只缺标题可用 `--titles-only` 重试，否则用原 ID 完整更新 |
| 需要恢复上一个发布版本 | 从已验证的旧提交准备干净工作区，对同一个 ID 再做完整更新。封面若也要恢复，需显式传入旧图片 |

发布记录建议保留提交哈希、包版本、条目 ID、封面版本和实机验收结果，以便下次更新或回退。
