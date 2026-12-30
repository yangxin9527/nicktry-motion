#!/usr/bin/env python3
"""Install or verify Nicktry Motion offline. Python 3.8+, standard library."""
import argparse
import filecmp
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

NAME = "nicktry-motion"
SOURCE = Path(__file__).resolve().parent
HOMES = {"codex": ".agents", "claude": ".claude"}
FOLDERS = ("agents", "motions", "motions/clips")


def require_file(root, relative):
    path = root / relative
    if path.is_symlink() or not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"Missing, empty or linked file / 文件缺失、为空或为链接 · {relative}")
    return path


def inventory(root):
    """Check only the allowlisted files. The website and previews stay in the repo."""
    for folder in FOLDERS:
        path = root / folder
        if path.is_symlink() or not path.is_dir():
            raise ValueError(f"Missing or linked folder / 目录缺失或为链接 · {folder}")
    names = ["search.py", "overlay.py", "LICENSE.txt", "ASSETS.md",
             "agents/openai.yaml", "motions/catalog.json"]
    catalog = require_file(root, "motions/catalog.json")
    rows = json.loads(catalog.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or len(rows) != 442:
        raise ValueError("Expected 442 motions / 动作目录不完整")
    seen = set()
    for row in rows:
        key = row["id"]
        if (not re.fullmatch(r"[A-Z0-9-]+", key) or key in seen
                or row["clip"] != f"clips/{key}.webm"):
            raise ValueError(f"Invalid or duplicate clip / 素材路径无效或编号重复 · {key}")
        seen.add(key)
        names.append("motions/" + row["clip"])
    return [require_file(root, name) for name in names]


def verify(dest, files):
    for path in files:
        rel = path.relative_to(SOURCE)
        copy = require_file(dest, rel)
        if not filecmp.cmp(path, copy, shallow=False):
            raise ValueError(f"Different file / 文件版本不同 · {rel}")
    # Run with a clean Python import path and do not write bytecode into the skill.
    data = subprocess.check_output(
        [sys.executable, "-I", "-B", str(dest / "search.py"), "开心鼓掌",
         "--json", "--limit", "1"], cwd=dest, stderr=subprocess.PIPE)
    rows = json.loads(data.decode("utf-8"))
    if not rows or rows[0]["id"] != "JM-BONUS06-1@01" or not rows[0]["available"]:
        raise ValueError("Search check failed / 动作检索未通过")


def install(parent, check=False):
    dest = parent / NAME
    if parent.is_symlink() or dest.is_symlink():
        raise ValueError("Refusing a linked destination / 安装位置不能是软链接")
    files = inventory(SOURCE)
    entry = require_file(SOURCE, "SKILL.md")
    if dest.exists():
        try:
            inventory(dest)
            verify(dest, files + [entry])
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            raise ValueError(f"Existing skill left intact / 已保留不同版本或不完整的旧目录 · {dest} · {exc}") from exc
        return dest, "Verified / 已验证"
    if check:
        raise ValueError(f"Skill not installed / 尚未安装 · {dest}")
    dest.mkdir(parents=True, exist_ok=False)
    for folder in FOLDERS:
        (dest / folder).mkdir()
    for src in files:
        with src.open("rb") as reader, (dest / src.relative_to(SOURCE)).open("xb") as writer:
            shutil.copyfileobj(reader, writer)
    verify(dest, files)
    # The client discovers SKILL.md. Expose it only after the clips and lookup work.
    with entry.open("rb") as reader, (dest / entry.name).open("xb") as writer:
        shutil.copyfileobj(reader, writer)
    if not filecmp.cmp(entry, dest / entry.name, shallow=False):
        raise ValueError("SKILL.md verification failed / 技能入口校验失败")
    return dest, "Installed / 已安装"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--target", choices=sorted(HOMES), help="Client / 当前工具")
    target.add_argument("--dest", type=Path, help="Custom skills parent / 自定义技能父目录")
    parser.add_argument("--check", action="store_true", help="Verify only / 只检查，不写入")
    args = parser.parse_args()
    parent = args.dest.expanduser() if args.dest else Path.home() / HOMES[args.target] / "skills"
    try:
        dest, status = install(parent.absolute(), args.check)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"{status} · 442 clips · {dest}")
    if not all(shutil.which(t) for t in ("ffmpeg", "ffprobe")):
        print("Search works. Video editing needs FFmpeg and ffprobe. / 可以检索，剪辑还需要 FFmpeg 和 ffprobe。",
              file=sys.stderr)


if __name__ == "__main__":
    main()
