# AI 电商视频工作室

**同一款商品，哪种开头让你想再看三秒？** 先看两组对照，再用工作室选片。每组只换前三秒的画面，整条声音和后面的镜头都相同。

[**12 秒连看四个开头**](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/four-openings.mp4)　·　[**下载离线体验包 · 34.8 MB**](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/studio-demo-kit.zip)　·　[让 AI 安装](INSTALL.md)

| 玫瑰洗发水 · 15 秒 | 青玉卸妆膏 · 8 秒 |
| :--- | :--- |
| [![洗发水两版开头，左边是玻璃球，右边是玫瑰花心](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/rose-shampoo.webp)](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/rose-shampoo.mp4) | [![卸妆膏两版开头，左边是揭膜开盖，右边是挖膏特写](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/jade-balm.webp)](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/jade-balm.mp4) |
| A 凝露滑过玻璃球　B 凝露落进花心 | A 撕开封膜、拧开金盖　B 一勺挖起膏体 |
| [看洗发水成片](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/rose-shampoo.mp4) | [看卸妆膏成片](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/jade-balm.mp4) |

**先试用，无需安装。** 把[体验包](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/studio-demo-kit.zip)完整解压，用浏览器打开 **00_成片选片.html**。点「连看全部前三秒」，每款选出喜欢的一版，再点「导出已选片单」保存 CSV。包内有四条完整竖屏样片、分组连看视频和字幕。

两款商品均为虚构设计。即梦生成画面与随片声音，工作室负责剪辑检查、开头汇编和离线选片。示例用来比较创意，不代表产品实测或投放效果。

## 毛球修剪器 · 原声换品对照

**保留原声和剪辑节奏，把视频里的毛球修剪器换成另一款。** 左边是原机型，右边是虚构的绒汐 S1。看开盒、修剪袖口和按键切档时，机身和屏幕怎么跟着手势变化。

[![同一段口播下的换品对比，左边是紫色原机型，右边是青绿色绒汐 S1](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/nuvori-preview.webp)](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/nuvori-s1.mp4)

[**下载完整原声对比 · 52.5 秒 · 9.7 MB**](https://raw.githubusercontent.com/suzanncuu-beep/ecommerce-video-studio/main/showcase/nuvori-s1.mp4)　·　[让 AI 安装](INSTALL.md)　·　[下载工作室 ZIP](https://github.com/suzanncuu-beep/ecommerce-video-studio/archive/refs/heads/main.zip)

这条视频用即梦生成部分镜头，结合本地跟踪合成完成换品。本片仅作技术演示，不代表产品实测或人物代言。工作室提供拆片、剪辑、检查和选片工具，生成新画面需另接模型。

## 把这句话发给 Codex

```text
帮我安装并试用 https://github.com/suzanncuu-beep/ecommerce-video-studio
按仓库的 INSTALL.md 安装到我的个人技能目录。保留已有版本，检查剪辑环境，打开咖啡示例让我连看两个开头。只在本地处理。
```

AI 需要能访问 GitHub、运行本地命令并写入技能目录。只发链接时，AI 可能会先介绍项目。明确说“安装并试用”更可靠。纯聊天工具无法代装，可以直接用 ZIP。

## 用 Skills CLI 装到当前项目

已按上面的方法安装过，就跳过这一步。电脑有 Node.js 和 npx 时，在要使用的项目目录运行下面一行，确认来源和安装范围后再继续。

```sh
npx skills add suzanncuu-beep/ecommerce-video-studio --skill ecommerce-video-studio --agent codex --copy
```

在同一项目新开 Codex 对话，输入 `$ecommerce-video-studio`，让它打开咖啡示例。想在多个项目里使用，可以选[个人安装](INSTALL.md)。

## 先花六秒选一次

**同一条带货视频，哪个开头更想让你往下看？**

![无底咖啡手柄实拍，左边先看出液，右边先看压粉](assets/openings.gif)

[看 A 版](assets/espresso/A.mp4)　·　[看 B 版](assets/espresso/B.mp4)

1. 完整解压，打开根目录的 **index.html**。不用登录，也不用装 Python 或 FFmpeg。
2. 点 **连看两个开头**。A 先看咖啡出液，B 先看压粉。点任一视频可看完 13.5 秒。
3. 选中喜欢的版本，导出 CSV。点 **换成我的 MP4**，一次可选多条，不用准备字幕。这是浏览器预览，不会修改视频。关闭页面前记得导出。

示例只换开头画面。两个版本的音轨和字幕相同，从第 91 帧起共用正文。它能帮你筛选下一批要测的版本。哪条能带来更多订单，仍要看实际投放。

实拍影像取自 Scott Schiller 的 [Macro Espresso Process](https://commons.wikimedia.org/wiki/File:Macro_Espresso_Process.webm) · [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)。动图、样片和封面均经过改编。[查看镜头来源与剪辑说明](assets/espresso/CREDITS.md)

## 换成你的商品

在已安装技能的 AI 中指定可用目录，试着这样说。

> 用 $ecommerce-video-studio 先看我指定的商品素材。挑一个能拍清楚的卖点，A 先展示使用结果，B 先展示操作过程。前三秒只换画面，后面的内容和整条声音都保持一致。缺镜头先告诉我。先交两条 MP4、同名字幕、前三秒连看和选片页，不上传。

| 你现在有什么 | 可以做什么 | 需要准备 |
| --- | --- | --- |
| 一批已有的 MP4 | 浏览器连看、选片、导出 CSV | 直接打开 index.html，无需字幕 |
| 参考片和商品资料 | [挑卖点、列出证明动作](references/research.md) | 支持读取素材的智能体 |
| 授权镜头、声音和字体 | [合成竖屏成片](references/production.md) · [参数示例](examples/edit.json) | Python 3.10+、FFmpeg、ffprobe |
| 几十条待验收的成片 | [批次检查、开头汇编、离线交接](references/delivery.md) | 同上，缺 SRT 可选跳过字幕检查 |

[完整试跑与依赖说明](references/start.md) · [Skill 入口](SKILL.md) · [反馈问题](https://github.com/suzanncuu-beep/ecommerce-video-studio/issues)

本地页面和随附脚本不上传素材，不连接广告账户，不自动投放。外部 AI 客户端和模型有各自的数据处理方式，请按授权范围使用。反馈时只附工具版本、复现步骤和测试文件，请勿提交客户资料、原始业务素材或凭据。
