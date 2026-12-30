"""Build bilingual Markdown galleries from the local motion catalog (Python 3.8+)."""
from html import escape
import json
from pathlib import Path
import re


def _filename(slug, zh):
    return slug + (".zh-CN.md" if zh else ".md")


def _nav(slug, zh):
    links = []
    if slug != "index":
        label = "全部分类" if zh else "All categories"
        links.append(f"[← {label}]({_filename('index', zh)})")
    home = "尼可动作库" if zh else "Nicktry Motion"
    links.append(f"[{home}](../{_filename('README', zh)})")
    language = "English" if zh else "中文"
    links.append(f"[{language}]({_filename(slug, not zh)})")
    return " · ".join(links)


def _thumbnail(motion, target, alt, width):
    return (f'[<img src="../motions/{motion["poster"]}" '
            f'width="{width}" alt="{escape(alt)}">]({target})')


def _page(title, nav, intro, headers, rows):
    return "\n".join([f"# {title}", "", nav, "", intro, "",
                      headers, "| --- | --- |", *rows, "", nav, ""])


def _index(groups, total, zh):
    title = "动作预览" if zh else "Motion gallery"
    intro = (f"共 {len(groups)} 类，{total} 个动作。点击图片或分类名浏览该类全部动作。"
             if zh else
             f"{total} motions in {len(groups)} categories. Choose a picture or category name to browse its motions.")
    headers = "| 封面 | 分类与示例 |" if zh else "| Cover | Category and examples |"
    rows = []
    for slug, category, motions in groups:
        label = category["zh" if zh else "en"]
        target = _filename(slug, zh)
        cover = _thumbnail(motions[0], target, label, 136)
        examples = ("、" if zh else " · ").join(
            item["title" if zh else "titleEn"] for item in motions[:2])
        rows.append(f"| {cover} | **[{label}]({target})** ({len(motions)})<br>{examples} |")
    return _page(title, _nav("index", zh), intro, headers, rows)


def _category(slug, category, motions, zh):
    label = category["zh" if zh else "en"]
    title = f"{label} · {len(motions)}" + (" 个动作" if zh else " motions")
    intro = ("看中哪个动作，就把它的编号发给 AI。自己剪视频，选透明 WebM。"
             if zh else
             "Give your AI editor the ID of a motion you like. For manual editing, use the transparent WebM.")
    headers = "| 预览 | 动作与编号 |" if zh else "| Preview | Motion and ID |"
    webm = "透明 WebM" if zh else "Transparent WebM"
    rows = []
    for motion in motions:
        name = motion["title" if zh else "titleEn"]
        # GitHub can show a raw download for MP4 blobs. Loop the action in the table itself.
        thumb = f'<img src="loops/{motion["id"]}.webp" width="192" alt="{escape(name)}">'
        rows.append(f'| {thumb} | **{name}**<br>`{motion["id"]}`<br>'
                    f'[MP4](../motions/{motion["video"]}) · [{webm}](../motions/{motion["clip"]}) |')
    return _page(title, _nav(slug, zh), intro, headers, rows)


def build_gallery(root):
    """Validate the source data before writing the index and category pages."""
    source = Path(root) / "motions"
    manifest = json.loads((source / "manifest.json").read_text(encoding="utf-8"))
    catalog = json.loads((source / "catalog.json").read_text(encoding="utf-8"))
    groups = {}
    slugs = {"index"}
    for category in manifest["categories"]:
        slug = Path(category["path"]).stem
        key = (category["en"], category["zh"])
        if not re.fullmatch(r"[a-z0-9-]+", slug) or slug in slugs or key in groups:
            raise ValueError(f"Invalid or duplicate category: {slug}")
        slugs.add(slug)
        groups[key] = (slug, category, [])

    seen = set()
    for item in catalog:
        mid = item["id"]
        if not re.fullmatch(r"[A-Za-z0-9-]+", mid) or mid in seen:
            raise ValueError(f"Invalid or duplicate motion ID: {mid}")
        seen.add(mid)
        if not (Path(root) / "gallery" / "loops" / (mid + ".webp")).is_file():
            raise ValueError(f"Missing animated preview for {mid}")
        for key, folder, ext in (("poster", "posters", "webp"), ("video", "previews", "mp4"),
                                 ("clip", "clips", "webm")):
            path = item[key]
            if path != f"{folder}/{mid}.{ext}" or not (source / path).is_file():
                raise ValueError(f"Invalid or missing {key} for {mid}")
        groups[(item["categoryEn"], item["category"])][2].append(item)
    if len(seen) != manifest["motions"]:
        raise ValueError("Catalog and manifest motion counts differ")
    for slug, category, motions in groups.values():
        if not motions or len(motions) != category["count"]:
            raise ValueError(f"Category count mismatch: {slug}")

    output = Path(root) / "gallery"
    output.mkdir(exist_ok=True)
    for zh in (False, True):
        pages = {"index": _index(groups.values(), len(seen), zh)}
        for slug, category, motions in groups.values():
            pages[slug] = _category(slug, category, motions, zh)
        for slug, body in pages.items():
            path = output / _filename(slug, zh)
            if not path.exists() or path.read_text(encoding="utf-8") != body:
                path.write_text(body, encoding="utf-8")


if __name__ == "__main__":
    build_gallery(Path(__file__).resolve().parents[1])
