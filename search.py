#!/usr/bin/env python3
"""Search Nicktry Motion offline with Python 3.8+."""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MOTIONS = ROOT / "motions"
CATALOG = MOTIONS / "catalog.json"

# Prefer a specific, short reaction to an incidental keyword match.
# These are labels in the bilingual catalog. Exact IDs and longer queries stay literal.
REACTIONS = {
    "高兴 开心 快乐 喜悦 happy cheerful delighted": ("开心鼓掌", "眯眼笑", "举拳跳起欢呼"),
    "鼓掌 拍手 拍掌 clap applause clapping": ("开心鼓掌", "笑着鼓掌"),
    "很高兴 高兴得直鼓掌 高兴鼓掌 高兴地鼓掌 开心地鼓掌": ("开心鼓掌", "笑着鼓掌"),
    "兴奋 欢呼 庆祝 excited cheer celebrate": ("举拳跳起欢呼", "开心拍掌"),
    "难过 伤心 悲伤 失落 沮丧 sad upset disappointed": ("垂头泄气", "委屈决堤"),
    "哭 大哭 流泪 crying cry": ("委屈决堤",),
    "生气 愤怒 angry furious": ("瞪眼咬牙",),
    "疑惑 困惑 懵 confused puzzled": ("歪头疑惑", "歪头瞪眼"),
    "震惊 惊讶 吃惊 surprised shocked": ("惊讶抱头", "张嘴惊讶"),
    "心疼 肉疼 wince": ("闭眼心疼",),
    "搞笑 好笑 偷笑 funny laugh giggle": ("转头偷笑", "忍笑转头"),
    "无奈 摊手 shrug": ("摊手无奈",),
    "打招呼 挥手 招手 hello hi wave waving": ("挥手招呼",),
    "点赞 赞 赞同": ("举手点赞", "双手点赞", "歪头点赞"),
}
PREFERRED = {alias: labels for names, labels in REACTIONS.items() for alias in names.split()}


def normalize(words):
    phrase = " ".join(words).strip("。！!?.？")
    # Remove only generic wrappers. Keep qualifiers such as an outfit or a prop.
    phrase = re.sub(r"^(?:一个|来个|加个|给我加个|来一个|加一个)", "", phrase)
    phrase = re.sub(r"(?:的)?(?:小人|表情|反应|动效|特效)$", "", phrase)
    phrase = re.sub(r"^(?:a |an )", "", phrase)
    phrase = re.sub(r" (?:character|reaction|sticker|animation)$", "", phrase)
    return phrase.split() or words


def localized(entry, field, lang):
    if lang == "en" and entry.get(field + "En"):
        return entry[field + "En"]
    return entry[field]


def selection(action, part, lang):
    key = action["id"]
    if not re.fullmatch(r"[A-Z0-9-]+", key) or action["clip"] != f"clips/{key}.webm":
        raise ValueError("Invalid clip ID or path / 素材编号或路径无效")
    start, end = (part["start"], part["end"]) if part else (0, action["frames"])
    if not 0 <= start < end <= action["frames"] or action["fps"] <= 0:
        raise ValueError(f"Invalid source frames / 帧范围无效 {key}")
    clip = MOTIONS / action["clip"]
    preview = MOTIONS / "previews" / (key + ".mp4")
    title = localized(action, "title", lang)
    return {
        "id": part["id"] if part else key,
        "label": localized(part, "label", lang) if part else title,
        "title": title,
        "category": localized(action, "category", lang),
        "outfit": localized(action, "outfit", lang),
        "shot": localized(action, "shot", lang),
        "fps": action["fps"],
        "start": start, "end": end,
        "duration": round((end - start) / action["fps"], 6),
        "clip": clip.relative_to(ROOT).as_posix(),
        "available": clip.is_file() and not clip.is_symlink(),
        "preview": preview.relative_to(ROOT).as_posix(),
        "previewAvailable": preview.is_file(),
        "parts": [] if part else [
            dict(p, label=localized(p, "label", lang)) for p in action.get("parts", [])
        ],
    }


def variants(record, field):
    """Both languages stay searchable regardless of the selected display language."""
    for key in (field, field + "En"):
        value = record.get(key, "")
        if isinstance(value, list):
            value = " ".join(value)
        if value:
            yield value.casefold()


def lookup(actions, words, limit, lang):
    if any(w.startswith(("db-", "jm-")) or "@" in w for w in words):
        index = {}
        for action in actions:
            index[action["id"].casefold()] = (action, None)
            for part in action.get("parts", []):
                index[part["id"].casefold()] = (action, part)
        missing = [w.upper() for w in words if w not in index]
        if missing:
            msg = "Unknown IDs or mixed query" if lang == "en" else "编号不存在，或混用了编号和关键词"
            raise ValueError(msg + " · " + ", ".join(missing))
        return [selection(*index[w], lang) for w in words]

    words = normalize(words)
    hits = []
    query = " ".join(words)
    preferred = PREFERRED.get(query, ())
    for action in actions:
        candidates = [(None, list(variants(action, "title")))]
        candidates.extend((p, list(variants(p, "label"))) for p in action.get("parts", []))
        text = " ".join(label for _, labels in candidates for label in labels)
        text += " " + " ".join(term for field in ("keywords", "category", "outfit", "shot")
                               for term in variants(action, field))
        matches = all(w in text for w in words)
        if not matches and not preferred:
            continue

        # An exact named gesture beats a tag. Ties keep the entire action.
        def score(candidate):
            labels = candidate[1]
            boost = [100 - preferred.index(label) for label in labels if label in preferred]
            if boost:
                return max(boost)
            if not matches:
                return -1
            return max((20 * (query == label) + sum(3 for w in words if w in label)
                        for label in labels), default=0)

        best = max(candidates, key=score)
        rank = score(best)
        if rank >= 0:
            hits.append((rank, action, best[0]))
    hits.sort(key=lambda result: -result[0])
    return [selection(action, part, lang) for _, action, part in hits[:limit]]


def main():
    parser = argparse.ArgumentParser(description="尼可动作库 · Nicktry Motion · Offline search")
    parser.add_argument("query", nargs="+", help="动作编号或关键词 / IDs or keywords")
    parser.add_argument("--lang", choices=("zh", "en"), default="zh",
                        help="输出语言 / Output language (default zh)")
    parser.add_argument("--limit", type=int, default=8, help="关键词结果上限 / Keyword result limit")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json", action="store_true", help="JSON 数组，相对路径 / JSON with relative paths")
    mode.add_argument("--path", "--paths", action="store_true", help="仅输出透明素材绝对路径 / Clip paths only")
    args = parser.parse_args()
    en = args.lang == "en"
    words = re.findall(r"[^\s,，、;；]+", " ".join(args.query).casefold())
    if not words or args.limit < 1:
        parser.error("Enter a query and use a positive limit." if en else "请输入查询内容，条数应为正整数。")
    try:
        actions = json.loads(CATALOG.read_text(encoding="utf-8"))
        rows = lookup(actions, words, args.limit, args.lang)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))

    missing = [row["id"] for row in rows if not row["available"]]
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    elif args.path:
        if not missing:
            for row in rows:
                print(ROOT / row["clip"])
    else:
        unit = "s" if en else "秒"
        for row in rows:
            name = row["title"] + " / " + row["label"] if "@" in row["id"] else row["title"]
            print(f"{row['id']}  {name}  ·  {row['outfit']} {row['shot']}  ·  "
                  f"[{row['start']}, {row['end']}) @ {row['fps']} fps  ·  {row['duration']:.3f} {unit}")
            print(" ", ROOT / row["clip"])
            for part in row["parts"]:
                print(f"  {part['id']}  {part['label']}  [{part['start']}, {part['end']})")
    if not rows:
        print("No match. Try fewer keywords." if en else "没有匹配的动作。请减少关键词再试。", file=sys.stderr)
        return 1
    if missing:
        msg = "Missing transparent clips" if en else "缺少透明素材"
        print(msg + " · " + ", ".join(missing), file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
