"""Build a local A/B review batch from the bundled espresso product footage."""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys
from batch import write


def demo(folder):
    if folder.exists():
        sys.exit("输出目录已存在，请换一个新目录。")
    scripts = Path(__file__).resolve().parent
    root = scripts.parent
    missing = [name for name in ("ffmpeg", "ffprobe") if not shutil.which(name)]
    if missing:
        print("缺少 " + "、".join(missing) + "，未生成批次。浏览器可直接打开以下离线示例。")
        print((root / "index.html").as_uri())
        return

    def run(name, *args):
        subprocess.run([sys.executable, "-B", "-X", "utf8", scripts / name, *args], check=True)

    run("batch.py", "init", folder, "--product", "无底咖啡手柄", "--count", "2")
    manifest = folder / "video-batch.json"
    data = json.loads(manifest.read_text("utf-8"))
    data.update(size=[720, 1280], min_sec=13.5, max_sec=13.5)
    for key, label in (("A", "出液开场"), ("B", "压粉开场")):
        stem = key + "_" + label
        for ext in (".mp4", ".srt"):
            shutil.copyfile(root / "assets" / "espresso" / (key + ext), folder / "成片" / (stem + ext))
        data["notes"][stem] = {
            "group": "无底手柄", "voice": "咖啡机拟音", "join": 3,
            "review": label + "。只换前三秒的画面，字幕、声音和正文保持一致。"
        }
    shutil.copyfile(root / "assets" / "espresso" / "CREDITS.md", folder / "素材来源.md")
    write(manifest, data)
    run("batch.py", "check", folder, "--full")
    run("preview.py", folder)
    run("batch.py", "gallery", folder)
    print((folder / "00_成片选片.html").as_uri())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="尚不存在的批次目录")
    demo(parser.parse_args().folder.resolve())
