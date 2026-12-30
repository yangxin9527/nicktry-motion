<div align="center">

# Nicktry Motion

**Give a line of dialogue a reaction. Pick a gesture and hand the timing to your AI editor.**

[Pick a motion](https://nicktry.com/motions/library/) · [Create](https://nicktry.com/motions/create/) · [Home](https://nicktry.com/motions/) · [Motion index](https://nicktry.com/motions/directory/) · [Terms](https://nicktry.com/motions/terms/) · [中文](README.md) · [Install the skill](#install-the-skill) · [Make a character](#make-a-character) · [Find clips](#find-clips)

[![One perfect take. Except the camera was off. Take 38!](motions/demo/story-en.gif)](motions/demo/story-en.mp4)

**442 transparent motions** · **440 segments** · **17 categories**

[Free for personal and commercial videos](ASSETS.md) · [MIT for code](LICENSE.txt)

</div>

Saw the video? Search for **`nicktry-motion`**. [Download the project ZIP](https://github.com/yangxin9527/nicktry-motion/archive/refs/heads/main.zip) and extract it, then open `motions/index.html` in a browser. The site and searchable catalog work offline.

## Use ready-made clips

Open `motions/library/index.html`. Search for “squint and smile” and “wince with eyes closed”. Use the plus buttons, open your list, set the order and copy one prompt for the entire sequence.

Give a video-capable AI editor access to the project folder and your footage. Try this example.

```text
Use nicktry-motion to add two reactions to my clip.
On “I just got paid”, use DB-LIFE15-1@03, a squint and smile.
On “until I saw the bill”, use DB-LIFE06-4@03, a wince with eyes closed.
Keep faces and captions clear. Preserve the audio. Give me the timecodes
and save a separate preview if you have editing tools.
```

## Install the skill

Installation is optional for manual browsing. To let an agent search the library in other projects, open the extracted folder with Codex or Claude Code. You can also send this prompt.

```text
If there is no local copy, download the following project into a new folder.
https://github.com/yangxin9527/nicktry-motion
Review install.py, install the skill for this editor without overwriting an existing copy and look up “wince with eyes closed”. Return its ID and frame range.
```

Or run **one** command from the folder containing `install.py`. Python 3.8+ is required. The installer uses the standard library.

| Editor | Command | Destination |
| --- | --- | --- |
| Codex | `python3 install.py --target codex` | `~/.agents/skills/nicktry-motion/` |
| Claude Code | `python3 install.py --target claude` | `~/.claude/skills/nicktry-motion/` |

The installer copies the [skill](SKILL.md), search script, bilingual catalog and about 146 MiB of transparent WebM files to your user directory. It stops if the destination exists. Start a fresh session after installation. Rendering a video requires editing tools and access to your footage.

## Make a character

[![Green screen, alpha preview and final composition](motions/demo/create.jpg)](motions/demo/create.mp4)

1. Animate a character you have permission to use. Keep the camera still and the background a solid green. Try one gesture with both hands in frame.
2. Open `motions/create/index.html` for the animation prompt and an FFmpeg keying command. Start with the [practice footage](motions/demo/green.mp4) if you prefer.
3. Give the keyed WebM and your footage to your editor. Specify the line, the placement and when the gesture should end. See the [compositing example](SKILL.md).

The demo puts a green screen behind an existing transparent clip and keys it out again. The checkerboard illustrates transparency.

## Find clips

```sh
python3 search.py phone smile --lang en --limit 3
python3 search.py wince with eyes closed --lang en --json
python3 search.py DB-LIFE15-1@03 DB-LIFE06-4@03 --path
```

| Dialogue | Segment | Source frames | Transparent clip |
| --- | --- | --- | --- |
| “I just got paid.” | Squint and smile · `DB-LIFE15-1@03` | [43, 96) | [WebM](motions/clips/DB-LIFE15-1.webm) |
| “Until I saw the bill.” | Wince with eyes closed · `DB-LIFE06-4@03` | [47, 120) | [WebM](motions/clips/DB-LIFE06-4.webm) |

The [manifest](motions/manifest.json) points to 17 category files. The [full catalog](motions/catalog.json) includes English and Chinese names, search terms, spoken-video gestures, dimensions, wardrobe, file paths and segment boundaries. Browse the text index in `motions/directory/index.html`.

Clips are five seconds at 24 fps. Segments reuse the parent file with zero-based, end-exclusive frame ranges. In FFmpeg, place `-c:v libvpx-vp9` before the WebM input `-i` to decode alpha. The MP4 previews have an opaque background.

For development, edit `motions/catalog.json`, `site.json` and the templates in `tools/`. Run `python3 tools/build.py` to rebuild the bilingual HTML, JSON categories, sitemap and READMEs.

## Credits and terms

Made by [Nick Try](https://nicktry.com/). AI-generated using Doubao (328 clips) and Jimeng (114 clips), then keyed and curated. Follow platform rules for labeling AI-generated content.

- **Editing videos.** Personal posts, ads and client videos are free to publish without a project credit. Reselling the library requires separate permission. Character and brand rights remain reserved. Read the [asset license](ASSETS.md).
- **Using the code.** The search tools, installer, website code and technical documentation use the [MIT license](LICENSE.txt). Keep the copyright and license notices when distributing copies or substantial portions of the software. Media have separate terms. Icons retain the [Lucide license](motions/lucide-license.txt).
