# 音乐资源

本目录使用 [manifest.json](manifest.json) 记录 16 首曲目的用途、来源和文件名。MP3 文件仅在本地维护，常规模组构建无需音频。运行音频转换命令时，请按清单将有权使用的文件放入以下目录。

```text
assets/music/
  manifest.json
  main/       文明主背景音乐（6 首）
  leaders/    四位领袖专属 BGM（4 首）
  events/     特殊事件音乐（6 首）
```

音频来源如下：

- 第一季 13 首：B 站视频《【OST】为美好的世界献上祝福 原声大碟【320K】》（[BV15s411X738](https://www.bilibili.com/video/BV15s411X738/)），最高可用 AAC 音轨约 128–192 kbps。
- 第三季 3 首：B 站视频《『为美好的世界献上祝福！』第三季 动画原声带 超高音质 2024》（[BV1vS411w7yV](https://www.bilibili.com/video/BV1vS411w7yV/)），最高可用 AAC 音轨约 211–225 kbps。

第三季曲目与视频分P的对应关系：

| 清单文件 | 曲名 | 分P |
| --- | --- | --- |
| `events/iris_belzerg_oukoku_daiichi_oujo.mp3` | ベルゼルグ王国・第一王女 | P21 |
| `events/chris_ginpatsu_doroboudan.mp3` | 銀髪盗賊団 | P33 |
| `events/vanir_kamen_wo_matotta_zekkouchou_otoko.mp3` | 仮面をまとった絶好調男 | P34 |

所有文件均转为 320 kbps MP3；B 站提供的是 AAC 音轨，MP3 码率不代表原始音质提升。

## 官方原声带信息

- [第一季 OST Vol.1、Vol.2 — 日本哥伦比亚官网](https://columbia.jp/konosuba/1st/release.html)
- [第三季 OST — 終わりない旅路に祝福を！](https://columbia.jp/prod-info/COCX-42279/)
- [第三季动画官方音乐页面](https://konosuba.com/3rd/music/)

本项目尚未实现游戏内音乐播放；此清单用于后续接入与资源管理。
