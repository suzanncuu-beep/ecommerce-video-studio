"""Build a small offline A/B test from video test patterns. No downloads or external media."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from batch import write


def demo(folder):
    if folder.exists():
        sys.exit("输出目录已存在。请换一个新目录，保留上次结果。")
    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            sys.exit("请先准备 " + tool)
    scripts = Path(__file__).resolve().parent

    def run(name, *args):
        subprocess.run([sys.executable, "-B", "-X", "utf8", scripts / name, *args], check=True)

    run("batch.py", "init", folder, "--product", "前三秒对照 · 测试信号", "--count", "2")
    manifest = folder / "video-batch.json"
    data = json.loads(manifest.read_text("utf-8"))
    data.update(size=[360, 640], min_sec=6, max_sec=6)
    for idx, label, pattern in [
        (1, "色条先行", "smptebars"),
        (2, "渐变先行", "rgbtestsrc"),
    ]:
        stem = f"{idx:02d}_{label}"
        dest = folder / "成片" / (stem + ".mp4")
        # Non-musical, low-level pink noise exercises the audio decoder and silence checks.
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n",
            "-f", "lavfi", "-i", pattern + "=size=360x640:rate=30:duration=3",
            "-f", "lavfi", "-i", "testsrc2=size=360x640:rate=30:duration=3",
            "-f", "lavfi", "-i", "anoisesrc=color=pink:duration=6:amplitude=0.02:seed=83",
            "-filter_complex", "[0:v]format=yuv420p,setsar=1[a];[1:v]format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1:a=0[v]",
            "-map", "[v]", "-map", "2:a", "-map_metadata", "-1", "-c:v", "libx264",
            "-preset", "veryfast", "-crf", "23", "-g", "90", "-force_key_frames", "3",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", dest,
        ], check=True)
        dest.with_suffix(".srt").write_text(
            f"1\n00:00:00,000 --> 00:00:03,000\n{label}\n\n"
            "2\n00:00:03,000 --> 00:00:06,000\n共同测试画面\n", encoding="utf-8"
        )
        data["notes"][stem] = {
            "group": "开场对照", "voice": "低音量测试信号",
            "review": "开场为静态测试图，静帧提示属预期。第 3 秒切入相同的动态测试源。",
        }
    write(manifest, data)
    run("batch.py", "check", folder, "--full")
    run("preview.py", folder, "--groups")
    run("batch.py", "gallery", folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="选择尚不存在的输出目录")
    demo(parser.parse_args().folder.resolve())
