---
name: nicktry-motion
description: "尼可动作库（Nicktry Motion）。当用户说“用尼可动作库给视频加点动效”、想让小人跟着台词做表情或指定某秒鼓掌、挥手等动作时，检索并剪入透明动作。Find, time and overlay animated reactions from Nicktry Motion, or browse the library. For questions, answer without editing."
---

# 尼可动作库 · Nicktry Motion

Respond in the user's language. Run the helpers relative to this file's directory, passing absolute input and output paths. Work locally. Never upload the user's footage or generate a new character for a library edit.

## 先看用户想做什么 · Intent

- **“用尼可动作库给这段视频加点动效。”** 这就是剪辑请求。已有一条明确的原片就直接完成一版，给用户可播放的文件。别要求对方自己报编号、时间码或位置。若没给视频，只问原片在哪。多条候选且无法区分时只问是哪条。
- **“第 4 秒加个高兴的小人。”** 明确指定时间、动作、位置时按请求执行。这里从 00:04.000 入画。若时间在片尾之后，请指出冲突，别随意挪动。只指定台词时，先听原声或读自带字幕，找到这句话。
- **“有多少个动作？”“我想先看看。”** 只回答或选材，不剪视频。库里有 442 个完整动作，另有 440 个可检索的选段。只问用法时给一句能直接试的例子。安装时按仓库根目录的 INSTALL.md 操作。

## Pick the moment and the gesture

1. With footage and a broad request like “Use Nicktry Motion to add a few reactions”, **make the edit**. Listen for a punchline, greeting, change in tone or pause. Inspect frames for faces, hands, text and free space. Use a few distinct beats, not a continuous layer. For a short talking-head clip, one or two well-timed reactions are often enough. If audio analysis is unavailable, time to a visible cue and describe it accurately.
2. Search one gesture at a time. Translate phrases into an expression or motion and compare matches. “高兴的小人” → “开心鼓掌”, “你好” → “挥手招呼”, “一看账单” → “闭眼心疼”. A smile can be better than clapping for a quiet moment. Avoid repeated clips unless requested. For exact IDs or a list, retain order, repeated IDs and any `@NN` suffix. Keep a short segment when the parent contains a second, unrelated action.
3. Choose the side that stays clear throughout the action. Anchor waist-up characters at the bottom. If faces or captions move through that corner, change size or placement. Honor a requested corner when feasible. Use a more precise custom overlay when the four presets do not fit.

```sh
python3 search.py 高兴的小人 --limit 3 --json
python3 search.py wave --lang en --limit 3 --json
python3 search.py JM-BONUS06-1@01 JM-BONUS10-1@01 --json
```

Terms separated by spaces must all match. If there is no match, shorten the phrase. IDs are exact and cannot be mixed with keywords. JSON paths are relative to this directory. Search works offline with Python 3.8+ and the standard library. Without Python, read `motions/catalog.json` and resolve its clip paths from `motions/`.

## Composite and verify

For standard SDR footage with even dimensions, known duration and MP4-compatible audio, use Python and FFmpeg with ffprobe, libvpx-vp9 and libx264. Pick actual times and IDs from the user's video. Each cue is `seconds,ID,corner[,height]`, where height is the fraction of the frame (default 0.32) and the corner is br, bl, tr or tl. Examples are independent of the user's footage.

```sh
python3 overlay.py input.mp4 preview.mp4 --cue '4,JM-BONUS06-1@01,br,0.38'
```

Repeat `--cue` for additional moments. Never overwrite the source or an existing result. The helper preserves audio without re-encoding. For a custom editor, trim the source first to zero-based frames `[start, end)` at its own fps. Decode transparent WebM with `-c:v libvpx-vp9` before that input. Disable last-frame hold. MP4 thumbnails are opaque. For unsupported media, use an available local editor that preserves timing, color and sound or report the concrete blocker.

Before delivery, inspect the shot just before entry, at the peak and after exit. Check alpha, timing, readability, audio and duration. Correct overlap or a stuck frame before delivering. Return the new preview and a short description of the edit. Only give commands or asset IDs when useful.

## 许可 · Terms

个人视频和商业成片均可免费使用。整库转售需要另行授权。平台要求的 AI 生成标识须保留。See [asset terms](ASSETS.md) and the [MIT code license](LICENSE.txt).
