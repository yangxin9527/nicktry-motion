#!/usr/bin/env python3
"""Overlay selected Nicktry Motion clips on a local SDR video. Python 3.8+."""
import argparse
import json
import math
from pathlib import Path
import subprocess

from search import CATALOG, ROOT, lookup


def parse_cue(value):
    fields = [part.strip() for part in value.split(",")]
    if len(fields) not in (3, 4):
        raise argparse.ArgumentTypeError("格式 / Expected SECONDS,ID,br|bl|tr|tl[,HEIGHT]")
    try:
        seconds = float(fields[0])
        height = float(fields[3]) if len(fields) == 4 else 0.32
    except ValueError:
        raise argparse.ArgumentTypeError("时间和高度应为数字 / Expected numeric seconds and height")
    key, corner = fields[1].casefold(), fields[2].lower()
    if not math.isfinite(seconds) or seconds < 0 or not 0.1 <= height <= 1:
        raise argparse.ArgumentTypeError("时间须非负，高度范围 0.1–1 / Use seconds >= 0 and height 0.1–1")
    if not key.startswith(("db-", "jm-")) or corner not in ("bl", "br", "tl", "tr"):
        raise argparse.ArgumentTypeError("请使用动作编号和角落 / Use a clip ID and br, bl, tr or tl")
    return seconds, key, corner, height


def probe(source):
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "V:0", "-show_entries",
        "stream=width,height,duration,color_transfer:stream_side_data=rotation:format=duration",
        "-of", "json", str(source)
    ]))
    if not info.get("streams"):
        raise ValueError("找不到视频轨 / No video stream")
    video = info["streams"][0]
    if video.get("color_transfer") in ("smpte2084", "arib-std-b67"):
        raise ValueError("请先转成 SDR / Convert HDR to SDR first")
    width, height = video["width"], video["height"]
    if any(side.get("rotation", 0) % 180 for side in video.get("side_data_list", [])):
        width, height = height, width  # FFmpeg autorotates phone footage.
    duration = video.get("duration") or info["format"].get("duration")
    if not duration or width % 2 or height % 2:
        raise ValueError("需要可读时长和偶数宽高 / Use a video of known duration and even dimensions")
    return width, height, float(duration)


def render(source, output, cues):
    if not source.is_file():
        raise ValueError(f"找不到原片 / Missing input · {source}")
    if output.suffix.lower() != ".mp4" or not output.parent.is_dir():
        raise ValueError("请在已有目录另存 MP4 / Choose an MP4 in an existing folder")
    if output.exists() or output.is_symlink():
        raise ValueError(f"目标已存在，未覆盖 / Output already exists · {output}")

    actions = json.loads(CATALOG.read_text(encoding="utf-8"))
    rows = lookup(actions, [cue[1] for cue in cues], len(cues), "zh")
    width, height, duration = probe(source)
    margin = int(min(width, height) * 0.03) // 2 * 2
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n", "-i", str(source)]
    filters = []
    base = "[0:V:0]"
    for i, (cue, row) in enumerate(zip(cues, rows), 1):
        seconds, key, corner, fraction = cue
        if not row["available"]:
            raise ValueError(f"缺少透明素材 / Missing clip · {key}")
        if seconds >= duration:
            raise ValueError(f"出场时间超出原片 / Cue outside video · {seconds}s")
        command.extend(["-c:v", "libvpx-vp9", "-i", str(ROOT / row["clip"])])
        first, end, fps = row["start"], row["end"], row["fps"]
        # Round down to the actor time base. Rounding 9.86666… up would
        # incorrectly include frame 296 of a 30 fps source.
        stop = math.floor((seconds + (end - first) / fps) * 1_000_000) / 1_000_000
        size = max(2, round(height * fraction / 2) * 2)
        x = str(margin) if corner[1] == "l" else f"W-w-{margin}"
        y = "H-h" if corner[0] == "b" else "0"
        # Trim source frames first. A guard frame covers the final frame interval
        # at higher output rates. The gate excludes the exact end timestamp.
        filters.append(
            f"[{i}:v]trim=start_frame={first}:end_frame={end},"
            f"scale={width - 2 * margin}:{size}:force_original_aspect_ratio=decrease:"
            f"force_divisible_by=2,setsar=1,format=yuva420p,tpad=stop=1:stop_mode=clone,"
            f"settb=AVTB,setpts=({seconds:.9f}+N/{fps})/TB[actor{i}]"
        )
        filters.append(
            f"{base}[actor{i}]overlay=x={x}:y={y}:eof_action=pass:repeatlast=0:"
            f"enable='gte(t,{seconds:.9f})*lt(t,{stop:.6f})'[v{i}]"
        )
        base = f"[v{i}]"
    command.extend(["-filter_complex", ";".join(filters), "-map", base, "-map", "0:a?",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", "-movflags", "+faststart", str(output)])
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(description="尼可动作库本地合成 · Nicktry Motion SDR overlay")
    parser.add_argument("input", type=Path, help="原片 / Source video")
    parser.add_argument("output", type=Path, help="新文件 / New MP4")
    parser.add_argument("--cue", action="append", required=True, type=parse_cue,
                        metavar="SECONDS,ID,CORNER[,HEIGHT]",
                        help="可重复 / Repeatable · br, bl, tr, tl · 0.1–1 (default 0.32)")
    args = parser.parse_args()
    try:
        render(args.input.expanduser().absolute(), args.output.expanduser().absolute(), args.cue)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    except subprocess.CalledProcessError as exc:
        parser.error(f"{exc.cmd[0]} 处理失败 / failed (exit {exc.returncode})")
    print(f"已另存 / Saved · {args.output}")


if __name__ == "__main__":
    main()
