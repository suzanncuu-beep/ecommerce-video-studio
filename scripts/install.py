"""Install a verified local checkout for one Codex user. No network or package manager."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SLUG = "ecommerce-video-studio"
SOURCE = Path(__file__).resolve().parent.parent
MANIFEST = "files.json"


def check_files(root):
    path = root / MANIFEST
    if path.is_symlink():
        raise ValueError("清单不能是链接")
    files = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(files, dict) or not {"SKILL.md", "index.html", "assets/espresso/A.mp4",
                                          "assets/espresso/B.mp4", "scripts/demo.py"} <= files.keys():
        raise ValueError("清单不完整，请重新下载整个项目。")
    for key, expected in files.items():
        parts = key.split("/")
        if not all(s and s not in {".", ".."} and "\\" not in s and ":" not in s for s in parts):
            raise ValueError("无效的清单路径")
        p = root
        for part in parts:
            p = p / part
            if p.is_symlink() or not p.resolve().is_relative_to(root.resolve()):
                raise ValueError("文件超出目录 " + key)
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != expected:
            raise ValueError("缺失或已改动 " + key + "。请使用完整的原版 ZIP。")
    return files


def capability():
    print("离线选片页已就绪，可用浏览器导入 MP4、连看和导出。")
    missing = [name for name in ("ffmpeg", "ffprobe") if not shutil.which(name)]
    if missing:
        print("如需批量剪辑，请先准备 " + "、".join(missing) + "。详见 references/start.md。")
        return
    try:
        def info(*args):
            return subprocess.check_output(args, stderr=subprocess.STDOUT, timeout=12).decode("utf8", "replace")
        info("ffprobe", "-version")
        features = info("ffmpeg", "-hide_banner", "-encoders").split() + info("ffmpeg", "-hide_banner", "-filters").split()
        missing = [value for value in ("libx264", "aac", "ass") if value not in features]
        print("缺少剪辑组件 " + ", ".join(missing) if missing else "FFmpeg、ffprobe 和基础编码组件可用。")
    except (OSError, subprocess.SubprocessError):
        print("未能正常运行 FFmpeg 或 ffprobe。仍可直接打开选片页。")


def install(parent, files):
    dest = parent / SLUG
    if dest.is_symlink():
        raise ValueError("目标是目录链接，已保留。请检查现有安装。")
    if dest.exists():
        if (dest / MANIFEST).is_file() and check_files(dest) == files:
            print("同一版本已安装，保留原目录。")
            return dest
        raise ValueError("已有其他版本，未覆盖 " + str(dest) + "。先备份，再决定是否替换。")
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent, prefix=".evs-") as tmp:
        stage = Path(tmp) / "package"
        if stage.resolve().is_relative_to(SOURCE):
            raise ValueError("请选择下载目录以外的安装路径。")
        for rel in [*files, MANIFEST]:
            target = stage / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / rel, target)
        if check_files(stage) != files or os.path.lexists(dest):
            raise ValueError("安装目录已变化，未覆盖。")
        stage.rename(dest)
    print("已安装 " + str(dest))
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="仅检查当前安装包与环境")
    ap.add_argument("--dest", type=Path, help="指定技能父目录")
    args = ap.parse_args()
    files = check_files(SOURCE)
    print(f"校验通过，共 {len(files)} 个文件。")
    here = SOURCE
    if not args.check:
        if args.dest is not None:
            parent = args.dest.expanduser().resolve()
        else:
            shared = Path.home() / ".agents" / "skills"
            custom = os.environ.get("CODEX_HOME")
            codex = (Path(custom).expanduser() if custom else Path.home() / ".codex") / "skills"
            parent = codex if custom else shared
            other = (shared if custom else codex) / SLUG
            if os.path.lexists(other) and other.resolve() != (parent / SLUG).resolve():
                raise ValueError("已发现同名技能，已停止以免重复安装 " + str(other))
        here = install(parent, files)
    capability()
    print("浏览器打开 " + (here / "index.html").as_uri())
    if not args.check:
        print("新对话中输入 $ecommerce-video-studio。若列表未刷新，重启 Codex。")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError) as err:
        sys.exit("安装检查未完成，" + str(err))
