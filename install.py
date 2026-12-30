#!/usr/bin/env python3
"""Install a self-contained, offline Nicktry Motion skill. Python 3.8+."""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

NAME = "nicktry-motion"
SOURCE = Path(__file__).resolve().parent
HOMES = {"codex": ".agents", "claude": ".claude"}


def require_file(relative):
    path = SOURCE / relative
    if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Missing, empty or linked file / 文件缺失、为空或为链接 · {relative}")
    return path


def package_files():
    """Validate everything before creating a destination. Never walk the user's tree."""
    for folder in ("motions", "motions/clips"):
        path = SOURCE / folder
        if path.is_symlink() or not path.is_dir():
            raise ValueError(f"Missing or linked folder / 目录缺失或为链接 · {folder}")
    catalog = require_file("motions/catalog.json")
    manifest = json.loads(catalog.read_text(encoding="utf-8"))
    if not isinstance(manifest, list) or not manifest:
        raise ValueError("Invalid catalog / 动作索引无效")
    files = [require_file("search.py"), require_file("LICENSE.txt"),
             require_file("ASSETS.md"), catalog]
    seen = set()
    for row in manifest:
        key = row["id"]
        if (not re.fullmatch(r"[A-Z0-9-]+", key) or key in seen
                or row["clip"] != f"clips/{key}.webm"):
            raise ValueError(f"Invalid or duplicate clip / 素材路径无效或编号重复 · {key}")
        seen.add(key)
        files.append(require_file("motions/" + row["clip"]))
    # The agent discovers a skill by SKILL.md, so write it last.
    files.append(require_file("SKILL.md"))
    return files, len(seen)


def install(parent):
    dest = parent / NAME
    if parent.is_symlink():
        raise ValueError("Select the actual skills directory / 请指定技能父目录的真实路径")
    if dest.is_symlink() or dest.exists():
        raise FileExistsError(f"Already exists, left unchanged / 同名项目已存在，已保留原件 · {dest}")
    files, count = package_files()
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "motions" / "clips").mkdir(parents=True)
    for src in files:
        dst = dest / src.relative_to(SOURCE)
        with src.open("rb") as reader, dst.open("xb") as writer:
            shutil.copyfileobj(reader, writer)
    return dest, count


def main():
    parser = argparse.ArgumentParser(description="安装尼可动作库 · Install Nicktry Motion offline")
    parser.add_argument("--target", choices=sorted(HOMES), help="默认技能目录 / Default skills folder")
    parser.add_argument("--dest", type=Path, help="自定义技能父目录 / Override the parent skills folder")
    args = parser.parse_args()
    if args.dest is None and not args.target:
        parser.error("Choose --target codex, --target claude or --dest DIR")
    parent = args.dest.expanduser() if args.dest is not None else Path.home() / HOMES[args.target] / "skills"
    try:
        dest, count = install(parent.absolute())
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    print(f"已安装 {count} 个透明动作 / Installed {count} transparent clips · {dest}")
    print("打开新会话，试试「用尼可动作库找一个看手机微笑的表情」。")
    print('Start a new session and ask “Use Nicktry Motion to find a smile while checking a phone.”')
    return 0


if __name__ == "__main__":
    sys.exit(main())
