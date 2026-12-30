<div align="center">

# 尼可动作库 · Nicktry Motion

**给口播加点小动作。挑几个表情，让 AI 跟着台词剪。**

[在线选动作](https://nicktry.com/zh/motions/library/) · [制作角色](https://nicktry.com/zh/motions/create/) · [首页](https://nicktry.com/zh/motions/) · [动作索引](https://nicktry.com/zh/motions/directory/) · [使用许可](https://nicktry.com/zh/motions/terms/) · [English](README.en.md) · [安装 Skill](#安装-skill) · [做自己的角色](#做自己的角色) · [AI 检索](#ai-检索)

[![这条口播，一遍就过。等一下，没按录制？第 38 遍，开拍！](motions/demo/story.gif)](motions/demo/story.mp4)

**442 个透明动作**　·　**440 个选段**　·　**17 类场景**

[个人和商业成片免费使用](ASSETS.md) · [代码采用 MIT 许可](LICENSE.txt)

</div>

从视频来的朋友，记住这个搜索词就行——**`nicktry-motion`**。

[下载项目 ZIP](https://github.com/yangxin9527/nicktry-motion/archive/refs/heads/main.zip) 并解压。打开 `zh/motions/index.html`，可以直接选用现成动效，也可以跟着示例制作自己的数字角色。所有动作和网页都能离线使用。

## 直接选动作

打开 `zh/motions/library/index.html`。搜「眯眼笑」和「闭眼心疼」，分别点加号。打开清单调整顺序，再点「复制整段提示词」。

让能访问文件的 AI 剪辑工具打开解压目录和你的口播视频。也可以直接试这段话。

```text
用 nicktry-motion 给我的口播加两个反应。
“刚收到工资”时用 DB-LIFE15-1@03 眯眼笑。
“直到我看到账单”时用 DB-LIFE06-4@03 闭眼心疼。
避开人脸和字幕，保留原声。先列出时间点，能剪辑时另存一份预览。
```

## 安装 Skill

只想手选动作，可以跳过安装。想让 AI 每次都能自己查，给 Codex 或 Claude Code 打开项目目录，发下面这句话。

```text
如果没有本地副本，请将下面的仓库下载到新目录。
https://github.com/yangxin9527/nicktry-motion
先检查这个 nicktry-motion 项目的 install.py，然后用当前工具对应的命令安装 Skill。
如果已有同名目录请保留原件并停下。装好后查“闭眼心疼”，给我选段编号和帧范围。
```

也可在含 `install.py` 的目录执行对应的一条命令。需要 Python 3.8+，仅使用标准库。

| 工具 | 安装命令 | 安装位置 |
| --- | --- | --- |
| Codex | `python3 install.py --target codex` | `~/.agents/skills/nicktry-motion/` |
| Claude Code | `python3 install.py --target claude` | `~/.claude/skills/nicktry-motion/` |

这一步会把 [Skill 使用说明](SKILL.md)、检索器、双语目录和约 146 MiB 的透明 WebM 复制到当前用户的技能目录。有同名目录时会停止。安装后新开会话，试试“用尼可动作库给这段视频加点动效”。能否直接出片取决于 AI 工具有没有原片访问权和剪辑能力。

## 做自己的角色

[![同一个手势从纯绿背景到透明预览再到成片](motions/demo/create.jpg)](motions/demo/create.mp4)

1. **做一个动作。** 用有权使用的角色图生成一段机位固定、纯绿背景的短视频。一次只做一个动作，手和道具完整入画。
2. **抠掉背景。** 打开 `zh/motions/create/index.html`，复制提示词和 FFmpeg 命令。也可直接下载[练习绿幕](motions/demo/green.mp4)试一遍。
3. **配给台词。** 把输出的透明文件和原片交给 AI，告诉它角色在哪里出现、做什么、何时离开。[查看合成示例](SKILL.md)。

演示里的绿幕由原透明角色回填绿色后重新抠像，棋盘格只用于展示透明度。

## AI 检索

```sh
python3 search.py 闭眼心疼 --json
python3 search.py phone smile --lang en --limit 3
python3 search.py DB-LIFE15-1@03 DB-LIFE06-4@03 --path
```

| 台词 | 动作 | 源帧范围 | 透明源文件 |
| --- | --- | --- | --- |
| “收到工资了！” | 眯眼笑 · `DB-LIFE15-1@03` | [43, 96) | [WebM](motions/clips/DB-LIFE15-1.webm) |
| “一看账单……” | 闭眼心疼 · `DB-LIFE06-4@03` | [47, 120) | [WebM](motions/clips/DB-LIFE06-4.webm) |

- [分类入口](motions/manifest.json)提供 17 个按需读取的 JSON 文件。[完整索引](motions/catalog.json)含中英文标题、关键词、服装、景别、帧数、文件路径和选段。网页端的纯文字目录在 `zh/motions/directory/index.html`。
- 每个动作 5 秒，24 fps。选段共用父动作的文件，范围从 0 计，包含起点，不含终点。FFmpeg 读取透明文件时，在对应的 `-i` 前加 `-c:v libvpx-vp9`。MP4 预览自带底色。
- 维护双语站点时，以 `motions/catalog.json` 和 `site.json` 为准。运行 `python3 tools/build.py` 更新静态网页、分类文件、站点地图和两份 README，文档模板位于 `tools/`。

## 关于和许可

[尼可 · Nick Try](https://nicktry.com/zh/) 制作。人物动作由豆包（328 个）与即梦 AI（114 个）辅助生成，经抠像和筛选。发布时请按平台要求标明 AI 生成内容。

- **用动作剪视频**　个人作品、广告、客户成片均可免费使用，项目不要求在成片里署名。整库转售须另行授权。尼可角色与品牌权益保留。详见[素材许可](ASSETS.md)。
- **使用代码**　检索、安装、页面程序及技术说明采用 [MIT 许可](LICENSE.txt)。分发代码或其实质部分时请保留许可与版权声明。素材另有许可，界面图标保留 [Lucide 许可](motions/lucide-license.txt)。
