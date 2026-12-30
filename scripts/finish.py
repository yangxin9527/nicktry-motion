#!/usr/bin/env python3
"""将短绿幕 MP4 转成透明动效。依赖 Python 3.8+ 和 FFmpeg（含 ffprobe）。"""
import argparse
import json
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path
from statistics import median


def run(*args):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8", "replace").strip() or "解码失败")
    return result.stdout


def ffmpeg(*args):
    return run("ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n", *args)


def video(path):
    info = json.loads(run("ffprobe", "-v", "error", "-protocol_whitelist", "file",
                          "-show_entries", "stream=codec_type,codec_name,avg_frame_rate,nb_frames",
                          "-of", "json", str(path)))
    tracks = info["streams"]
    for track in tracks:
        if track["codec_type"] == "video":
            return track, len(tracks)
    raise ValueError("文件中找不到视频轨道。")


def corners(size):
    # 检查紧贴四角的约 2% × 2% 区域，避开底部人物及画面内的来源标识。
    side = max(1, size // 48)
    for x in (0, size - side):
        for y in (0, size - side):
            yield [(y + j) * size + x + i for j in range(side) for i in range(side)]


def screen_color(src):
    rgb = ffmpeg("-protocol_whitelist", "file", "-i", str(src), "-map", "0:v:0",
                 "-vf", "fps=2,scale=48:48:flags=area,format=rgb24",
                 "-an", "-frames:v", "24", "-f", "rawvideo", "-")
    if not rgb:
        raise ValueError("未采到画面，请提供几秒钟的绿幕视频。")
    offsets = [base + 3 * p for base in range(0, len(rgb), 48 * 48 * 3)
               for corner in corners(48) for p in corner]
    r, g, b = [round(median(rgb[i + c] for i in offsets)) for c in range(3)]
    if g < 90 or g < max(r, b) + 50:
        raise ValueError("四角没有检测到明显的绿色背景。请使用光照均匀的绿幕。")
    # 浅绿幕的色度更接近衣服、肤色等前景，按绿色分量的优势缩窄抠像和过渡区间。
    strength = (g - (r + b) / 2) / 255
    return f"0x{r:02x}{g:02x}{b:02x}", strength


def check_alpha(webm):
    # 强制 libvpx 解码。仅检查 alpha_mode 标签无法发现全透明或全不透明的文件。
    data = ffmpeg("-c:v", "libvpx-vp9", "-i", str(webm), "-vf",
                  "alphaextract,scale=96:96:flags=area,format=gray",
                  "-f", "rawvideo", "-")
    size = 96 * 96
    frames = len(data) // size
    if not frames or len(data) % size:
        raise ValueError("透明通道解码失败。")
    peak = visible = 0
    patches = list(corners(96))
    for start in range(0, len(data), size):
        frame = data[start:start + size]
        for patch in patches:
            peak = max(peak, sum(frame[i] for i in patch) / len(patch))
        if sum(v >= 240 for v in frame) >= size * 0.005:
            visible += 1
    if peak > 16:
        raise ValueError(f"角落透明度检查失败（最高平均 alpha {peak:.1f}/255），请让人物避开四角并检查绿幕。")
    if visible < frames * 0.9:
        raise ValueError("过多帧缺少完整主体。请检查绿幕、人物颜色或有意留空的时段。")
    return frames, visible, peak


COMPONENT = """// transparent.webm 放在 public/，本文件放在 src/。
// 在同目录的合成里 import {Motion} from './Motion';
// 在背景之后加入 <Motion from={0} style={{width: 320, right: 40, bottom: 0}} />。
import React from 'react';
import {OffthreadVideo, Sequence, staticFile, useVideoConfig} from 'remotion';

export const Motion = ({from = 0, src = staticFile('transparent.webm'), style}) => {
  const {fps} = useVideoConfig();
  return (
    <Sequence from={from} durationInFrames={Math.ceil(SECONDS * fps / DEN)} layout="none">
      <OffthreadVideo src={src} transparent muted
        style={{position: 'absolute', width: '100%', height: 'auto', ...style}} />
    </Sequence>
  );
};
"""


def finish(src, out):
    src = src.resolve(strict=True)
    if not src.is_file() or src.suffix.lower() != ".mp4":
        raise ValueError("请指定本地 MP4 文件。")
    if out.exists() or out.is_symlink():
        raise ValueError("输出目录已存在。为保护已有文件，请指定新目录。")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise ValueError(f"找不到 {tool}，请安装带 libvpx-vp9 和 libx264 的 FFmpeg 套件。")
    stream, _ = video(src)
    fps = Fraction(stream["avg_frame_rate"])
    if not 1 <= fps <= 240:
        raise ValueError("无法识别输入帧率。")
    key, strength = screen_color(src)
    out.mkdir(parents=True, exist_ok=False)
    webm, preview = out / "transparent.webm", out / "preview.mp4"
    # 只压低同时超过红、蓝的绿色溢出，保留肤色、蓝色衣服和黄色饰物。
    filters = (f"setpts=PTS-STARTPTS,fps={fps},format=yuv444p,"
               f"chromakey={key}:{0.115 * strength:.5f}:{0.12 * strength:.5f},"
               "format=gbrap,geq=g='min(g(X,Y),max(r(X,Y),b(X,Y)))':a='alpha(X,Y)':i=nearest,"
               "pad=ceil(iw/2)*2:ceil(ih/2)*2:color=black@0,format=yuva420p")
    ffmpeg("-protocol_whitelist", "file", "-i", str(src), "-map", "0:v:0",
           "-vf", filters, "-an", "-map_metadata", "-1", "-c:v", "libvpx-vp9",
           "-auto-alt-ref", "0", "-row-mt", "1", "-cpu-used", "4", "-crf", "19",
           "-b:v", "0", "-pix_fmt", "yuva420p", str(webm))
    frames, visible, peak = check_alpha(webm)
    webm_track, webm_tracks = video(webm)
    if webm_tracks != 1 or webm_track["codec_name"] != "vp9":
        raise ValueError("透明素材应只有一条 VP9 视频轨道。")
    # 预览直接合成已编码的 WebM，背景与前景共享时长和尺寸。
    graph = ("[0:v]split[base][fg];[base]format=yuv420p,"
             "drawbox=color=0xF7F5EF:t=fill[bg];"
             "[bg][fg]overlay=shortest=1:repeatlast=0[out]")
    ffmpeg("-c:v", "libvpx-vp9", "-i", str(webm), "-filter_complex", graph,
           "-map", "[out]", "-an", "-map_metadata", "-1", "-c:v", "libx264",
           "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(fps),
           "-movflags", "+faststart", str(preview))
    track, count = video(preview)
    if count != 1 or track["codec_name"] != "h264" or int(track["nb_frames"]) != frames:
        raise ValueError("预览轨道或帧数异常，请检查输出。")
    seconds = frames / fps
    jsx = COMPONENT.replace("SECONDS", str(seconds.numerator)).replace("DEN", str(seconds.denominator))
    with (out / "Motion.jsx").open("x", encoding="utf-8") as file:
        file.write(jsx)
    print(f"通过 · {float(seconds):.3f} 秒 · {fps} fps · 主体可见 {visible}/{frames} 帧 · "
          f"四角最高平均 alpha {peak:.1f}/255 · 绿幕 {key}")
    print(f"{out} → transparent.webm、preview.mp4、Motion.jsx")
    print("将 transparent.webm 放入 public/，Motion.jsx 放入 src/。在 src/ 下的合成组件中使用")
    print("import {Motion} from './Motion';")
    print("<Motion from={0} style={{width: 320, right: 40, bottom: 0}} />")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src", metavar="INPUT.mp4", type=Path)
    parser.add_argument("out", metavar="OUTDIR", type=Path, help="尚不存在的输出目录")
    args = parser.parse_args()
    try:
        finish(args.src, args.out)
    except (OSError, KeyError, ValueError, ZeroDivisionError) as error:
        parser.exit(1, f"未完成 · {error}\n")
