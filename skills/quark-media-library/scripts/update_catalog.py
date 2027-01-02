"""Maintain a local collection and render its HTML poster wall."""

import argparse
import hashlib
from html import escape
import json
import os
import re
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit


HEADERS = ("中文名", "英文名", "首播年份", "已收藏", "核对备注", "海报")
YEAR = re.compile(r"(?:\d{4}(?:及\d{4})*|待核)")
POSTER = re.compile(r"\[海报\]\((https://[^\s()<>]+)\)")
DIRECTORY = re.compile(
    r"https://pan\.quark\.cn/open/v1/oauth/agent#/skill-sub-file-list\?fid=(?:[A-Za-z0-9_~|-]|%7[Cc])+"
)


def card_key(row):
    return f"{row[1]}|{row[2]}"


def validate_cards(cards, rows):
    keys = {card_key(row) for row in rows}
    fields = {"categories", "summary", "latest", "link"}
    if not isinstance(cards, dict) or cards.keys() - keys:
        raise ValueError("卡片键必须对应收藏原表的英文名和年份")
    for key, card in cards.items():
        if not isinstance(card, dict) or card.keys() - fields:
            raise ValueError(f"卡片字段无效：{key}")
        categories = card.get("categories", [])
        if not isinstance(categories, list) or any(
            not isinstance(value, str) or not value.strip() or value != value.strip()
            or re.search(r"[\r\n\x00]", value) for value in categories
        ) or len(categories) != len(set(categories)):
            raise ValueError(f"分类须为不重复的非空单行名称：{key}")
        if not isinstance(card.get("summary", ""), str):
            raise ValueError(f"简介须为字符串：{key}")
        link = card.get("link", "")
        if not isinstance(link, str) or (link and not DIRECTORY.fullmatch(link)):
            raise ValueError(f"夸克入口须为官方返回且不含授权参数的目录链接：{key}")
        if "latest" in card:
            latest = card["latest"]
            if not isinstance(latest, dict) or latest.keys() != {"date", "label"} or not all(
                isinstance(latest[field], str) and latest[field].strip() for field in latest
            ) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", latest["date"]):
                raise ValueError(f"最近播出须含实际日期和集数或特辑名称：{key}")
            date.fromisoformat(latest["date"])
    return cards


def validate_rows(values):
    if not isinstance(values, list):
        raise ValueError("rows 必须是数组")
    rows = []
    identities = set()
    for number, row in enumerate(values, 1):
        if (
            not isinstance(row, list)
            or len(row) != len(HEADERS)
            or not all(isinstance(cell, str) and not re.search(r"[\r\n\x00]", cell) for cell in row)
        ):
            raise ValueError(f"第 {number} 行需要六个单行字符串")
        chinese, english, year, seasons, note, poster = row = tuple(cell.strip() for cell in row)
        if not chinese or not english or not seasons or not YEAR.fullmatch(year):
            raise ValueError(f"第 {number} 行的剧名、年份或收藏范围无效")
        identity = (" ".join(english.casefold().split()), year)
        if identity in identities:
            raise ValueError(f"第 {number} 行重复了已有作品和年份")
        identities.add(identity)
        if poster not in ("", "待补"):
            match = POSTER.fullmatch(poster)
            if not match:
                raise ValueError(f"第 {number} 行的海报必须使用 HTTPS Markdown 链接")
            url = urlsplit(match[1])
            if not url.hostname or url.username is not None or url.password is not None:
                raise ValueError(f"第 {number} 行的海报链接域名或凭据无效")
        rows.append(row)
    return rows


FIELDS = {"media_quark_folders", "media_quark_categories", "media_missing_policy",
          "publish_domain", "html_path", "rows", "cards"}


def validate(data):
    if not isinstance(data, dict) or data.keys() - FIELDS:
        raise ValueError("影音库 JSON 包含未知字段")
    folders = data.get("media_quark_folders")
    if not isinstance(folders, list) or not folders or any(
        not isinstance(folder, str) or not folder.strip("/") or folder != folder.strip()
        for folder in folders
    ) or len(set(folders)) != len(folders):
        raise ValueError("请提供不重复的夸克来源路径")
    aliases = data.get("media_quark_categories", {})
    if not isinstance(aliases, dict) or aliases.keys() - set(folders) or any(
        not isinstance(value, str) or not value.strip() for value in aliases.values()
    ):
        raise ValueError("分类别名须对应已配置的来源")
    names = [aliases.get(folder, folder.rstrip("/").rsplit("/", 1)[-1]) for folder in folders]
    if len(set(names)) != len(names) or set(names) & {"所有收藏", "未分类"}:
        raise ValueError("请为同名或重名来源配置不同的分类别名")
    if data.get("media_missing_policy", "") not in ("", "remove_after_complete_scan"):
        raise ValueError("移除策略无效")
    domain = data.get("publish_domain", "")
    if not isinstance(domain, str) or (domain and not re.fullmatch(
        r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?", domain
    )):
        raise ValueError("发布域名只填写主机名，国际化域名使用 ASCII 形式")
    if "html_path" in data:
        html = data["html_path"]
        if not isinstance(html, str) or not Path(html).is_absolute() or Path(html).suffix.lower() not in (".html", ".htm"):
            raise ValueError("html_path 须是 HTML 文件的绝对路径")
    rows = validate_rows(data.get("rows"))
    cards = validate_cards(data.get("cards"), rows)
    return dict(data, rows=rows, cards=cards), names


def verify_organization_check(proposal):
    """Require an explicit, current per-source audit before catalog mutation."""
    report = proposal.pop("organization_check", None)
    folders = proposal.get("media_quark_folders")
    if not isinstance(folders, list) or not all(isinstance(f, str) for f in folders):
        raise ValueError("无法核对整理范围：缺少有效来源配置")
    if not isinstance(report, dict) or set(report) != set(folders):
        raise ValueError("整理验收失败：organization_check 必须完整覆盖本轮所有夸克来源")
    fields = {"scan_complete", "postcheck_passed", "checked_entries", "pending", "evidence"}
    for source, check in report.items():
        if not isinstance(check, dict) or set(check) != fields:
            raise ValueError(f"整理验收失败：核对凭据字段不完整：{source}")
        if check["scan_complete"] is not True or check["postcheck_passed"] is not True:
            raise ValueError(f"整理验收失败：查询未完成或未复查通过：{source}")
        count = check["checked_entries"]
        if type(count) is not int or count < 0:
            raise ValueError(f"整理验收失败：核对数量无效：{source}")
        if not isinstance(check["pending"], list) or check["pending"]:
            raise ValueError(f"整理验收失败：仍有待整理项：{source}")
        if not isinstance(check["evidence"], str) or not check["evidence"].strip():
            raise ValueError(f"整理验收失败：缺少本轮复查证据：{source}")


def replace_section(page, name, content):
    start = f"<!-- media-{name}:start -->"
    end = f"<!-- media-{name}:end -->"
    if page.count(start) != 1 or page.count(end) != 1:
        raise ValueError(f"页面缺少唯一的 {name} 数据区标记，请先核对现有页面结构")
    before, _, tail = page.partition(start)
    _, separator, after = tail.partition(end)
    if not separator:
        raise ValueError(f"页面 {name} 数据区顺序错误")
    return before + start + content + end + after


def read_page(path):
    return path.read_bytes().decode("utf-8")


LIBRARY_DATA = re.compile(
    r'(<script type="application/json" id="library">)(.*?)(</script>)', re.S
)


def library_block(page):
    matches = list(LIBRARY_DATA.finditer(page))
    if len(matches) > 1:
        raise ValueError("页面需要唯一的 library 数据区")
    return next(iter(matches), None)


def replace_library(page, block, payload):
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    encoded = encoded.replace("<", r"\u003c")
    return page[:block.start(2)] + encoded + page[block.end(2):]


def render_library(data, names, page, block, previous):
    payload = json.loads(block[2])
    current_shows = {
        f'{show["english"]}|{show["year"]}': show for show in payload["shows"]
    }
    old_inputs = {
        card_key(row): card_inputs(row, previous["cards"].get(card_key(row), {}))
        for row in previous["rows"]
    } if previous else {}

    shows = []
    for row in data["rows"]:
        title, english, year, seasons, _, poster = row
        key = card_key(row)
        card = data["cards"].get(key, {})
        if key in current_shows and old_inputs.get(key) == card_inputs(row, card):
            shows.append(current_shows[key])
            continue
        groups = card.get("categories") or ["未分类"]
        image = POSTER.fullmatch(poster)
        shows.append({
            "title": title,
            "english": english,
            "year": year,
            "seasons": seasons,
            "category": groups[0],
            "categories": groups,
            "poster": image[1] if image else "",
            "summary": card.get("summary", ""),
            "latest": card.get("latest"),
            "link": card.get("link", ""),
        })
    return replace_library(page, block, dict(payload, shows=shows, categories=names)).encode("utf-8")


def card_blocks(page):
    return dict(re.findall(
        r"<!-- media-card:([0-9a-f]{64}):start -->(.*?)<!-- media-card:\1:end -->",
        page, re.S,
    ))


def card_inputs(row, card):
    return row[:4], card.get("categories"), card.get("link")


def render(data, names, page, previous=None):
    block = library_block(page)
    if block:
        return render_library(data, names, page, block, previous)
    details = data["cards"]
    rows = sorted(data["rows"], key=lambda row: details.get(card_key(row), {}).get(
        "latest", {}).get("date", ""), reverse=True)
    categories = set(names)
    cards = []
    old_blocks = card_blocks(page) if previous else {}
    old_inputs = {
        card_key(row): card_inputs(row, previous["cards"].get(card_key(row), {}))
        for row in previous["rows"]
    } if previous else {}
    for row in rows:
        card = details.get(card_key(row), {})
        groups = card.get("categories") or ["未分类"]
        categories.update(groups)
        key = card_key(row)
        token = hashlib.sha256(key.encode()).hexdigest()
        if token in old_blocks and old_inputs.get(key) == card_inputs(row, card):
            body = old_blocks[token]
        else:
            body = card_html(row, card, groups)
        cards.append(f"<!-- media-card:{token}:start -->{body}<!-- media-card:{token}:end -->")
    options = "".join(f'<option>{escape(name)}</option>' for name in sorted(categories))
    page = replace_section(page, "options", options)
    return replace_section(page, "cards", "\n" + "\n".join(cards) + "\n").encode("utf-8")


def card_html(row, card, groups):
    chinese, english, year, seasons, _, poster = row
    match = POSTER.fullmatch(poster)
    cover = f'<img loading="lazy" src="{escape(match[1])}" alt="">' if match else ""
    latest = card.get("latest")
    aired = f'<p>最近播出 {escape(latest["label"])} · {escape(latest["date"])}</p>' if latest else ""
    link = card.get("link")
    action = f'<a href="{escape(link)}" rel="noreferrer">在夸克打开</a>' if link else ""
    return (
        f'<article data-categories="{escape(json.dumps(groups, ensure_ascii=False))}">'
        f'<div class="poster"><span>{escape(chinese)}</span>{cover}</div>'
        f'<div class="details"><h2>{escape(chinese)}</h2>'
        f'<p>{escape(english)} · {escape(year)} · {escape(seasons)}</p>'
        f'<p>{escape(card.get("summary", ""))}</p>{aired}{action}</div></article>'
    )


def page_inputs(data, names):
    return (
        names,
        [row[:4] for row in data["rows"]],
        {key: (card.get("categories"), card.get("link")) for key, card in data["cards"].items()
         if card.get("categories") or card.get("link")},
    )


def write_if_changed(path, content):
    if path.exists() and path.read_bytes() == content:
        return False
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        pending = Path(temp.name)
        try:
            temp.write(content)
            temp.close()
            os.replace(pending, path)
        finally:
            pending.unlink(missing_ok=True)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for mode in ("read", "init", "apply", "render"):
        command = modes.add_parser(mode)
        command.add_argument("catalog", type=Path)
        if mode in ("init", "apply", "render"):
            command.add_argument("--html", type=Path, help="现有页面或新页面的输出路径")
            command.add_argument("--template", type=Path, help="缺少页面时使用的空模板")
        if mode in ("init", "apply"):
            command.add_argument("proposal", type=Path)
    export = modes.add_parser("export-template")
    export.add_argument("html", type=Path)
    export.add_argument("template", type=Path)
    args = parser.parse_args()
    if args.mode == "export-template":
        try:
            if args.template.resolve() == args.html.resolve() or args.template.exists():
                raise ValueError("请选择一个尚不存在的模板文件")
            page = read_page(args.html)
            block = library_block(page)
            if block:
                page = replace_library(page, block, {"shows": []})
            else:
                page = replace_section(page, "options", "")
                page = replace_section(page, "cards", "\n")
            with args.template.open("xb") as destination:
                destination.write(page.encode("utf-8"))
        except (OSError, ValueError) as exc:
            parser.exit(1, f"{exc}\n")
        return
    path = args.catalog.resolve()
    if path.suffix != ".json":
        parser.error("收藏文件须为 JSON")
    lock = path.with_name(".media-library.lock")
    try:
        if args.mode == "read":
            original = path.read_bytes()
            data, _ = validate(json.loads(original))
            result = dict(data, fingerprint=hashlib.sha256(original).hexdigest())
        else:
            lock.touch(mode=0o600, exist_ok=False)
            try:
                if args.mode in ("init", "apply"):
                    proposal = json.loads(args.proposal.read_bytes())
                    if not isinstance(proposal, dict):
                        raise ValueError("候选收藏须为 JSON 对象")
                    if args.mode == "init" and path.exists():
                        raise ValueError("收藏文件已存在，请使用 read 和 apply")
                    if args.mode == "apply":
                        original = path.read_bytes()
                        if proposal.pop("fingerprint", None) != hashlib.sha256(original).hexdigest():
                            raise ValueError("收藏文件已更新，请重新读取并合并后再提交")
                    verify_organization_check(proposal)
                else:
                    proposal = json.loads(path.read_bytes())
                data, names = validate(proposal)
                output = Path(args.html or data.get("html_path") or path.with_name("index.html")).resolve()
                if output == path:
                    raise ValueError("HTML 输出不能指向私人收藏 JSON")
                previous = None
                should_render = not output.exists()
                if args.mode == "apply" and not should_render:
                    previous, previous_names = validate(json.loads(original))
                    should_render = page_inputs(data, names) != page_inputs(previous, previous_names)
                page = None
                if should_render:
                    template = args.template or Path(__file__).resolve().parent.parent / "assets" / "wall.html"
                    page = render(
                        data, names, read_page(output if output.exists() else template), previous
                    )
                changed = False
                if page is not None:
                    changed = write_if_changed(output, page)
                if args.mode != "render":
                    encoded = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
                    write_if_changed(path, encoded)
                result = {"html": str(output), "changed": changed, "rows": len(data["rows"])}
            finally:
                lock.unlink()
        print(json.dumps(result, ensure_ascii=False))
    except FileExistsError:
        parser.exit(1, "已有写入任务。请等任务完成后重新读取；仅在确认原进程已退出后清理残留锁。\n")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
