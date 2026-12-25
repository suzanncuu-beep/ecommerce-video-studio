# 批次与交付

只想挑片，可以直接打开仓库根目录的 `index.html`，导入本地 MP4。以下步骤用来生成可转交的批次文件。

在技能根目录运行脚本，把工作批次放在独立目录。若已有批次，直接续用清单，不再初始化。

## 1 · 建立批次

```sh
python -X utf8 scripts/batch.py init ../my-batch --product "折叠收纳盒" --count 2
```

在新建的 `成片` 目录放 MP4，可按卖点分目录。每条视频配一份同名 SRT，放在视频旁或批次下的 `字幕` 目录。不同分组也要用不同文件名，以 01、02 等编号控制顺序。只做一条时修改数量，或在初始化时省略 `--count`。

`video-batch.json` 默认校验 30–60 秒、1080×1920、30 fps、H.264 和 AAC。短样片请先按真实规格修改 `min_sec`、`max_sec`、`size` 和 `fps`。在 `notes` 中用不含扩展名的文件名作键。

```json
{
  "01_收纳_抽屉": {
    "group": "抽屉整理",
    "voice": "现场讲解",
    "join": 3,
    "review": "对照抽屉第一次和第二次拉开时的状态"
  }
}
```

`join` 供页面跳转试听，`joins` 可列出多个接缝秒数。`opening_shot` 可写成 `{"source":"clip-a","start":0,"end":3}`，用于提示原片时间重叠。`avoid` 仅检查字幕中的字面禁用项。

## 2 · 检查与选片

```sh
python -X utf8 scripts/batch.py check ../my-batch --full
python -X utf8 scripts/preview.py ../my-batch --groups
python -X utf8 scripts/batch.py gallery ../my-batch
```

- 仅有 MP4 时可在 `check` 行末加 `--allow-missing-srt`。未提供 SRT 的条目标记未核字幕，不检查字幕时序或展示下载链接。设置了禁用词时必须提供字幕。已有字幕的文件依然检查，重名仍报错。
- 检查重复、时长、编码和字幕时序。`--full` 完整解码并标出疑似黑屏、静帧和峰值问题。通过检查后仍需复听、复看，静态测试图会触发静帧提示。
- 连看需要每条至少 3 秒有效音画。`--groups` 另按卖点生成汇编，`--numbers` 可给审片副本加序号。每条开场输出 90 帧。指定了接缝时还会生成试听文件和索引。
- 打开 `00_成片选片.html`，筛选版本、连看前三秒并导出已选 CSV。改动视频、字幕或分组后重跑以上三步。保持相对目录结构，浏览器可能限制本地存储或多路播放。
- 需要对照时，把两条有权使用的参考视频放在批次的 `参考原片` 目录。在清单 `comparisons` 中填写两个对象，分别含 `file`（相对路径）、`sha256`（小写）、`label`、`title`、`sub`、`note`。再运行 gallery，打开 `01_原片对照.html` 切换要听的音轨。

## 3 · 可选的回执核对

初始化时可加 `--category "收纳/成片"`，或编辑清单的 `category` 和 `tags`。用 UTF-8 CSV，表头为 `成片文件名,素材ID,分类,标签,云端状态`。素材 ID 使用数字，多个标签用顿号分隔。

```sh
python -X utf8 scripts/batch.py match ../my-batch --csv ../my-batch/records.csv
```

仅比对本地 CSV 与清单，不能确认线上状态。已有回执的批次如需改片，另建修订版。选片页含片名、字幕摘要及填写的备注。分享前检查内容，按用途单独打包，勿把项目目录提交到公开仓库。
