# 安装 AI 电商视频工作室

## 只想试一试

[下载完整 ZIP](https://github.com/suzanncuu-beep/ecommerce-video-studio/archive/refs/heads/main.zip)，解压后用浏览器打开 **index.html**。保留旁边的 assets 文件夹。可以看两条实拍样片、导入本地 MP4、选片并导出 CSV。不要直接在压缩包里打开页面。浏览器需支持 H.264 / AAC。

## 给能操作本机的 AI

用户明确请求安装时，按下列步骤操作。仅要求介绍、查看链接或试看片时，不写入技能目录。

1. 下载上述仓库 ZIP 到新的临时目录并完整解压。也可用 `git clone --depth 1 https://github.com/suzanncuu-beep/ecommerce-video-studio.git` 克隆到新目录。确认仓库所有者、README 和安装脚本后，进入与 `SKILL.md` 同级的目录。根目录就是技能，勿再找同名子目录。
2. 检查用户是否已有同名技能。已有版本时先核对，保留本机改动，不叠加安装或覆盖。配置了 `CODEX_HOME` 时，安装脚本使用 `$CODEX_HOME/skills/ecommerce-video-studio`。其余情况默认放到 `~/.agents/skills/ecommerce-video-studio`。其他客户端仅在确认兼容且清楚其目录时操作。
3. 有 Python 3.10+ 时运行下面两行。Windows 可把 `python` 换成 `py -3`，macOS 或 Linux 可用 `python3`。脚本仅依赖标准库。第一条核对本地文件和环境，第二条复制经过校验的文件。清单用于发现缺失或损坏，无法替代对下载来源的确认。

```sh
python -B -X utf8 scripts/install.py --check
python -B -X utf8 scripts/install.py
```

4. 没有 Python 时，可以直接把完整解压目录复制到上述未占用的目标位置，目录名去掉 `-main`。校验 `SKILL.md`、`agents/openai.yaml`、`scripts`、`assets/espresso/A.mp4`、`assets/espresso/B.mp4`、`index.html` 是否齐全，说明尚未完成脚本校验。也可以使用 Codex 自带的 `$skill-installer`，仓库为 `suzanncuu-beep/ecommerce-video-studio`，路径为 `.`，技能名显式指定为 `ecommerce-video-studio`。几种方法只选一种。
5. 在安装目录核对 `SKILL.md` 中的名称，打开本地 `index.html`，验证两个视频可用。无浏览器时提供可点击路径，说明未验证播放。若用户要求生成批次且工具齐备，按[首次使用](references/start.md)运行样例。不要读取用户其他目录里的视频。
6. 告诉用户实际安装路径、能用的功能和缺失项。新会话中输入 `$ecommerce-video-studio` 试用。未刷新时重启 Codex。没有写入权限或没有本地执行能力时，直接给 ZIP 试用入口，不声称已经安装。

## 已安装或只做项目级安装

- 同版再次安装会核对后复用。不同版本停止，先备份原目录和用户资料，再由使用者选择是否更换。
- 指定技能父目录可用 `python -B -X utf8 /path/to/ecommerce-video-studio/scripts/install.py --dest .agents/skills`。请从解压目录外运行，使用脚本的完整路径，目标放在实际工作项目中。无需管理员权限。
- 手工复制时避开 `.git` 和个人素材。管理安装范围时参考 [Codex 技能目录](https://developers.openai.com/codex/skills/)。
