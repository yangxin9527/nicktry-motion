# Install Nicktry Motion · 安装尼可动作库

For an installation request, use the current client and its user-level skill directory. The user needs no command-line steps. Use a fresh checkout of [the repository](https://github.com/yangxin9527/nicktry-motion) or its [ZIP](https://github.com/yangxin9527/nicktry-motion/archive/refs/heads/main.zip). Review the installer and helpers. Run **one** command from the folder containing `install.py` with Python 3.8+.

按用户正在使用的工具选一条命令。安装脚本只复制本机文件，无需管理员权限或额外 Python 包。只做安装时不需要向用户索要视频。

| Client | Command | Skill directory |
| --- | --- | --- |
| Codex | `python3 install.py --target codex` | `~/.agents/skills/nicktry-motion/` |
| Claude Code | `python3 install.py --target claude` | `~/.claude/skills/nicktry-motion/` |

The installer verifies the 442 transparent files, catalog, notices, [photo workflow](references/create.md), helpers and a real search. Repeating the command reuses a matching installation. Add `--check` to verify only. For an isolated test, replace `--target CLIENT` with `--dest PATH`, where PATH is the skills parent directory.

安装完成以校验成功为准。用户要求只回 OK 时，成功就只回复 `OK`。失败说清卡在哪里，不要回 OK。已有不同版本时保留原件。不要为了启用技能在其他项目写入配置。

## Existing users · 已安装旧版

Only when the user explicitly requests an upgrade, add `--upgrade` to their client’s command. This accepts an unchanged installation from the previous release (`deaf21c` or `51545de`). It verifies the new skill first and keeps the entire original directory outside the active skills folder. Retain the backup path printed on success. If verification fails, leave local files alone and report the cause. Never force a reinstall.

用户明确要求更新时，按对应客户端运行，例如 `python3 install.py --target codex --upgrade`。旧版会完整保留在技能目录外，输出包含备份位置。不同来源、文件不全、含软链接或有本地改动时停止，不自行挪动或删除文件。安装、校验和升级全程离线，不会上传照片、调用生成模型或消耗额度。

## After installation · 安装后

On success, honor the requested short reply, such as `OK`. If the client has not refreshed its skills, open a new session and check its skill list. An explicit mention is `$nicktry-motion` in Codex or `/nicktry-motion` in Claude Code. Verify implicit requests separately.

检索只需要 Python。本机照片处理、抠像和视频合成使用 FFmpeg 与 ffprobe，需支持 libvpx-vp9 和 libx264。用户想用自己的照片做动作时，按[自制角色流程](references/create.md)确认图片和视频生成工具。生成服务的账号和额度由用户选择的服务提供。
