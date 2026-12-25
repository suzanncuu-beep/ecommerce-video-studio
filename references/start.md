# 第一次使用

## 先试选片

解压后双击项目根目录的 `index.html`。示例 A 是咖啡出液，B 是压粉，只有前三秒的画面不同。先点连看，再点选中、导出片单。选「换成我的 MP4」可一次导入多条，无须字幕，不改原片。浏览器的停止位置受解码和调度影响，逐帧交接请用下面的批次工具。

## 让 AI 试跑完整批次

在技能根目录运行，目标使用尚不存在的目录，重试时换一个新目录。

```sh
python -B -X utf8 scripts/install.py --check
python -B -X utf8 scripts/demo.py ../studio-demo
```

样例把两条预剪好的实拍和 SRT 放入批次，实际执行完整解码检查、生成 6 秒开头汇编和离线选片页。它不会生成新的商品画面。打开 `../studio-demo/00_成片选片.html` 查看。交接时保留批次目录结构和素材来源说明。

## 缺少运行环境

- 只用浏览器选片不需要安装命令行软件。完整批次使用 [Python 3.10 或更新版](https://www.python.org/downloads/) 和 [FFmpeg](https://ffmpeg.org/download.html)。Windows 可用 `py -3`，macOS / Linux 常用 `python3`。
- 在同一终端运行 `ffmpeg -version` 和 `ffprobe -version`。若找不到程序，把解压后的 bin 目录临时加入本次终端的 PATH，重跑检查。安装系统软件前按本机要求确认。
- 合成需要 libx264、AAC、ASS 滤镜和有权使用的字体。只有短镜头检测额外需要 NumPy 和 OpenCV。
- 没有独立字幕的素材，可在批次检查时附加 `--allow-missing-srt`。字幕存在时仍检查格式与时序。设置禁用词时不能跳过字幕。无声、规格不同或时长不符的素材可先直接用首页选片。

## 真实任务

提供有权使用的素材、商品事实、旁白和字体，另选一个工作目录，勿将素材保存进技能目录。让 AI 先盘点哪个动作能证明卖点，先给两个版本，不足时列补拍清单。[详细批次说明](delivery.md) · [安装与检测](../INSTALL.md)
