# Install Nicktry Motion · 安装尼可动作库

For an installation request, use the current client and its user-level skill directory. The user needs no command-line steps. Use a fresh checkout of [the repository](https://github.com/yangxin9527/nicktry-motion) or its [ZIP](https://github.com/yangxin9527/nicktry-motion/archive/refs/heads/main.zip). Review the installer and helpers. Run **one** command from the folder containing `install.py` with Python 3.8+.

按用户正在使用的工具选一条命令。安装脚本只复制本机文件，无需管理员权限或额外 Python 包。只做安装时不需要向用户索要视频。

| Client | Command | Skill directory |
| --- | --- | --- |
| Codex | `python3 install.py --target codex` | `~/.agents/skills/nicktry-motion/` |
| Claude Code | `python3 install.py --target claude` | `~/.claude/skills/nicktry-motion/` |

The installer verifies the 442 transparent files, the catalog, notices, scripts and a real search before reporting success. Running it again checks and reuses an identical installation. Add `--check` to verify only. For an isolated test use `--dest PATH` instead of `--target`, where PATH is the skills parent directory. An incomplete, linked or different installation is left alone. Explain the conflict and preserve local edits.

安装完成以校验成功为准。用户要求只回 OK 时，成功就只回复 `OK`。失败说清卡在哪里，不要回 OK。已有不同版本时保留原件。不要为了启用技能在其他项目写入配置。

On success, honor the requested short reply, such as `OK`. If the client has not refreshed its skills, open a new session and check its skill list. An explicit mention is `$nicktry-motion` in Codex or `/nicktry-motion` in Claude Code. Verify implicit requests separately.

检索只需要 Python。合成视频还需要可用的本地剪辑工具。内置 `overlay.py` 使用 FFmpeg 和 ffprobe，解码和编码分别需要 libvpx-vp9、libx264。需要剪辑时再按 [Skill](SKILL.md) 操作。
