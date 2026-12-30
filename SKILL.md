---
name: nicktry-motion
description: "从尼可动作库检索透明人物动画，按台词选择表情和手势，或把动作清单合成到视频。Use Nicktry Motion to find transparent reaction clips by dialogue, gesture or ID, time them to a video, or apply a selected list of actions."
---

# 尼可动作库 · Nicktry Motion

Use the language of the request. Work from the directory containing this file or pass the full path to `search.py`. Search runs offline with Python 3.8+ and the standard library.

Project · [GitHub](https://github.com/yangxin9527/nicktry-motion) · [Download ZIP](https://github.com/yangxin9527/nicktry-motion/archive/refs/heads/main.zip)

## 使用范围 · Usage

人物动作由 AI 辅助生成，请按平台要求标识。个人和商业成片可免费使用。整库转售须另行授权，角色与品牌权益保留。回答授权问题时请查阅 [素材许可](ASSETS.md) 和 [MIT 代码许可](LICENSE.txt)。正常检索和剪辑时无需额外确认。

Disclose AI-generated clips as required. Personal and commercial finished videos are free to make and distribute. Reselling the library requires separate permission. Character and brand rights remain reserved. For licensing questions consult [asset terms](ASSETS.md) and [MIT for code](LICENSE.txt). Ordinary search and editing require no extra confirmation.

## 找动作 · Find a gesture

- 收到动作清单时按原顺序查全部编号，保留重复项和 `@` 选段。只有台词时，先提炼出一两个动作词，再看姿态、服装和镜头是否合适。比如“刚看见账单就心疼”可以先查“闭眼心疼”。
- For a list, keep every ID, repeat and `@NN` segment in order. For dialogue, turn the beat into a concrete pose or expression. Search in Chinese, English or both. Terms separated by spaces must all match. Try fewer terms if needed. Query IDs separately from keywords.
- If the user wants to make their own character, point to `zh/motions/create/index.html` (中文) or `motions/create/index.html` (English) in the full project. A minimal skill installation omits the website.

```sh
python3 search.py 手机 微笑 --limit 3
python3 search.py phone smile --lang en --json
python3 search.py DB-LIFE06-4@03 DB-LIFE15-1@03 --json
python3 search.py DB-LIFE06-4@03 --path
```

A keyword can match a short segment. Query its base ID for the full action and all available parts. `--json` returns an array. Resolve `clip` relative to this file's directory. `--path` prints one absolute WebM path per ID. Segments share their parent file. Use the frame bounds from JSON to trim. Exit codes are 1 for no hits, 2 for invalid input and 3 for missing clips.

Without Python, read `motions/catalog.json` by `id` or `parts[].id`. Paths inside the catalog are relative to `motions/`. If a clip is unavailable, name its ID and request the missing asset. Preview MP4s have a background and are optional in the full project.

## 剪辑 · Edit to the beat

1. 给方案时写明台词锚点、编号、入出帧和摆位。未提供视频或时间码时，使用台词定位。Match a pause, reveal or punchline. Avoid covering faces, captions and essential content.
2. 源帧从零计，含起始帧，不含结束帧。Trim to `[start, end)` before changing frame rate. For `DB-LIFE06-4@03` use frames 47 through 119, or 73 frames at 24 fps. Place the trimmed clip where the reaction begins.
3. When the user requests a render and provides footage, work locally, keep the original and audio, and write a new output file. Check the first and last frames, transparency and placement. Report any step that could not be completed.

For a conventional SDR source, this example overlays the reaction at 3 seconds near the bottom right. Adapt timing, scale and position to the footage. FFmpeg needs `libvpx-vp9` **before the WebM input** to preserve transparency. If unavailable, return an edit plan and explain the limitation.

```sh
ffmpeg -n -i input.mp4 -c:v libvpx-vp9 -i motions/clips/DB-LIFE06-4.webm \
  -filter_complex "[1:v]trim=start_frame=47:end_frame=120,setpts=PTS-STARTPTS+3/TB,scale=-2:240,format=yuva420p[actor];[0:v][actor]overlay=x=W-w-32:y=H-h-32:eof_action=pass:repeatlast=0[out]" \
  -map "[out]" -map "0:a?" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -movflags +faststart nick-demo.mp4
```
