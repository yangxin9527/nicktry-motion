#!/usr/bin/env python3
"""Prepare a photo or character for image-to-video. No network or generation calls."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path


def choreography(action):
    if len(action) > 15 or any(t in action for t in ("然后", "接着", "最后", "再", "不要", "不许")):
        return "按描述自然衔接，不额外加戏。"
    if any(k in action.lower() for k in ("鼓掌", "拍手", "clap", "applau")):
        return ("笑容绽开，眼睛弯起来。双手从分开到掌心相碰，再明显分开，在胸前欢快地连续拍三至四次。"
                "肩膀随节奏轻弹，手掌不穿插，不合十停住，不遮脸。最后双手分开，笑着点一下头。")
    if any(k in action for k in ("挥手", "招手", "你好")):
        return "手抬到脸旁，张开手掌左右挥动两次，放回原位。"
    return "完整做出指定动作，动作有起伏，留一拍自然收住。"


def prepare(src, action, folder, character, style):
    if src.is_symlink() or not src.is_file() or not src.stat().st_size:
        raise ValueError("请选择一张本地图片。")
    action, style = (" ".join(s.split()) for s in (action, style))
    if not action or len(action) > 360 or not style or len(style) > 160:
        raise ValueError("请用简短的文字描述动作和造型。")
    with src.open('rb') as f:
        header = f.read(12)
    if not (header.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff"))
            or (header[:4] == b"RIFF" and header[8:12] == b"WEBP")):
        raise ValueError("参考图需要是 JPG、PNG 或 WebP。")
    if not shutil.which("ffmpeg"):
        raise ValueError("未找到 FFmpeg，无法在本地准备图片。")
    # Use the first frame, correct orientation and avoid forwarding embedded location data.
    image = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror",
        "-protocol_whitelist", "file", "-i", str(src.resolve()), "-map", "0:v:0",
        "-frames:v", "1", "-vf", "scale=1536:1536:force_original_aspect_ratio=decrease:flags=lanczos",
        "-map_metadata", "-1", "-c:v", "png", "-f", "image2pipe", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if image.returncode or not image.stdout.startswith(b"\x89PNG"):
        raise ValueError("无法解码图片，请检查原文件。")
    setup = ("横屏16:9，单人正面全身，人物居中占画面高度约80%，头顶、鞋底和双手四周留空。"
             "背景为均匀纯亮绿 #00FF00，人物和配饰无绿色。无地面、渐变、阴影、道具、文字或装饰。")
    pose = ("手肘自然弯曲，双手抬在胸前，掌心相向，手掌之间留一个手掌的距离，露出完整手指，微笑看镜头。"
            if any(k in action.lower() for k in ("鼓掌", "拍手", "clap", "applau")) else
            "自然放松，双手清楚可见，为下一步表演预留空间。")
    still = (f"只画一张。以所附照片中的本人为唯一参考，画成{style}。保留本人的脸型、眉眼、发型、肤色、服装和标志性配饰，"
             f"去掉原照片的环境，线条流畅，轮廓清晰。{pose}{setup}")
    motion = (f"以所附角色图为唯一人物参考，按图中造型完成一个5秒连续镜头。动作要求为{json.dumps(action,ensure_ascii=False)}。"
              f"{choreography(action)}全程保持同一个人的脸、发型、衣服、画风和身体比例。固定镜头，无推拉、转场或特效。"
              f"{setup}全程保持绿幕，不添加音乐、对白、音效或字幕。")
    folder.mkdir(parents=True, exist_ok=False, mode=0o700)
    (folder/"reference.png").write_bytes(image.stdout)
    if not character:
        (folder/"image.txt").write_text(still+"\n", encoding="utf-8")
    (folder/"video.txt").write_text(motion+"\n", encoding="utf-8")
    print("本地参考图和提示词已准备好，未上传或生成。")


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("picture", type=Path)
    p.add_argument("action")
    p.add_argument("directory", type=Path)
    p.add_argument("--character", action="store_true", help="已有定稿角色图，跳过画图")
    p.add_argument("--style", default="原创二维Q版漫画角色，三头身，精致的手绘赛璐璐上色")
    a = p.parse_args()
    try:
        prepare(a.picture, a.action, a.directory, a.character, a.style)
    except (OSError, ValueError) as e:
        p.exit(1, f"未完成 · {e}\n")
