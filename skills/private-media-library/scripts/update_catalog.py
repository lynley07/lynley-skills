"""Read or replace the collection rows in a single Obsidian Markdown note."""

import argparse
import hashlib
import json
import os
import re
import stat
import tempfile
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit


START = "> %% media-catalog:start %%"
END = "> %% media-catalog:end %%"
HEADERS = ("中文名", "英文名", "首播年份", "已收藏", "核对备注", "海报")
YEAR = re.compile(r"(?:\d{4}(?:及\d{4})*|待核)")
POSTER = re.compile(r"\[海报\]\((https://[^\s()<>]+)\)")
CARDS = re.compile(
    r"^> %% media-cards:start %%\r?\n> ```json\r?\n> ([^\r\n]*)\r?\n> ```\r?\n> %% media-cards:end %%\r?$",
    re.M,
)
CARD_MARKERS = re.compile(r"^> %% media-cards:(?:start|end) %%\r?$", re.M)
DIRECTORY = re.compile(
    r"https://pan\.quark\.cn/open/v1/oauth/agent#/skill-sub-file-list\?fid=(?:[A-Za-z0-9_~|-]|%7[Cc])+"
)


def card_key(row):
    return f"{row[1]}|{row[2]}"


def collection_section(markdown):
    heading = re.search(r"^## 已收藏[ \t]*\r?$", markdown, re.M)
    if heading is None:
        return None
    rest = markdown[heading.end():]
    next_heading = re.search(r"^## ", rest, re.M)
    return rest[:next_heading.start()] if next_heading else rest


def locate_cards(markdown):
    matches = list(CARDS.finditer(markdown))
    markers = CARD_MARKERS.findall(markdown)
    if not matches and not markers:
        return None, {}
    section = collection_section(markdown)
    if len(matches) != 1 or len(markers) != 2 or section is None or not CARD_MARKERS.search(section):
        raise ValueError("已收藏下需要恰好一组卡片数据标记和一行 JSON")
    if len(CARD_MARKERS.findall(section)) != 2:
        raise ValueError("卡片数据标记不能跨越已收藏章节")
    return matches[0], json.loads(matches[0][1])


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


def read_cells(line):
    body = line.removeprefix("> ").strip()
    if not body.startswith("|") or not body.endswith("|"):
        raise ValueError("收藏表格行缺少竖线")
    return tuple(
        cell.strip().replace(r"\|", "|")
        for cell in re.split(r"(?<!\\)\|", body[1:-1])
    )


def locate_catalog(markdown):
    lines = markdown.splitlines(keepends=True)
    content = [line.rstrip("\r\n") for line in lines]
    if content.count(START) != 1 or content.count(END) != 1:
        raise ValueError("需要恰好一组收藏原表标记")
    start, end = content.index(START), content.index(END)
    if start >= end:
        raise ValueError("收藏原表标记顺序错误")
    section = collection_section(markdown)
    if section is not None and not {START, END}.issubset(section.splitlines()):
        raise ValueError("收藏原表标记须放在已收藏下")

    table = [i for i in range(start + 1, end) if content[i].startswith("> |")]
    if len(table) < 2 or table != list(range(table[0], table[-1] + 1)):
        raise ValueError("需要一张连续的引用表格")
    if read_cells(content[table[0]]) != HEADERS:
        raise ValueError("收藏原表列名或顺序不符合模板")
    divider = read_cells(content[table[1]])
    if len(divider) != len(HEADERS) or not all(re.fullmatch(r":?-{3,}:?", c) for c in divider):
        raise ValueError("收藏原表缺少有效的 Markdown 分隔线")

    rows = [read_cells(content[i]) for i in table[2:]]
    if any(len(row) != len(HEADERS) for row in rows):
        raise ValueError("收藏原表存在列数错误")
    fingerprint = hashlib.sha256("".join(lines[start:end + 1]).encode()).hexdigest()
    return lines, table, rows, fingerprint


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


def render_rows(rows, originals, newline):
    for row in rows:
        if row in originals:
            yield originals[row]
        else:
            escaped = [cell.replace("|", r"\|") for cell in row]
            yield "> | " + " | ".join(escaped) + " |" + newline


def replace_note(path, original, updated):
    temporary = None
    lock = path.with_name(f".{path.name}.media-library.lock")
    try:
        lock.touch(mode=0o600, exist_ok=False)
    except FileExistsError as exc:
        raise ValueError("已有写入任务，请稍后重新读取。若上次进程已退出，请检查残留的写入锁") from exc
    try:
        with tempfile.NamedTemporaryFile(
            dir=path.parent, prefix=".media-catalog-", delete=False
        ) as temp:
            temporary = Path(temp.name)
            temp.write(updated)
        temporary.chmod(stat.S_IMODE(path.stat().st_mode))
        if path.read_bytes() != original:
            raise ValueError("笔记刚被修改。请重新读取，合并后再提交")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        lock.unlink()


def apply(path, original, proposal, catalog):
    lines, table, current, fingerprint = catalog
    if not isinstance(proposal, dict) or proposal.get("fingerprint") != fingerprint:
        raise ValueError("收藏原表已变化。请重新读取并合并差异")
    wanted = validate_rows(proposal.get("rows"))
    current_text = original.decode("utf-8")
    block, current_cards = locate_cards(current_text)
    validate_cards(current_cards, current)
    if "cards" in proposal:
        if block is None:
            raise ValueError("旧笔记须先安装新版卡片数据区")
        if proposal.get("note_fingerprint") != hashlib.sha256(original).hexdigest():
            raise ValueError("笔记或卡片数据已变化。请重新读取，合并后再提交")
        wanted_cards = validate_cards(proposal["cards"], wanted)
    else:
        wanted_cards = {card_key(row): current_cards[card_key(row)] for row in wanted if card_key(row) in current_cards}
    if wanted == current and wanted_cards == current_cards:
        return {"changed": False, "rows": len(current), "cards": len(current_cards)}

    divider_line = lines[table[1]]
    newline = "\r\n" if divider_line.endswith("\r\n") else "\n"
    preserved = dict(zip(current, [lines[i] for i in table[2:]]))
    lines[table[1] + 1:table[-1] + 1] = list(render_rows(wanted, preserved, newline))
    updated = "".join(lines)
    if wanted_cards != current_cards:
        refreshed_block, _ = locate_cards(updated)
        cards_json = json.dumps(wanted_cards, ensure_ascii=False, sort_keys=True).replace("<", r"\u003c")
        updated = updated[:refreshed_block.start(1)] + cards_json + updated[refreshed_block.end(1):]
    if locate_catalog(updated)[2] != wanted or locate_cards(updated)[1] != wanted_cards:
        raise ValueError("生成的表格无法还原输入数据")
    replace_note(path, original, updated.encode("utf-8"))
    return {"changed": True, "rows": len(wanted), "cards": len(wanted_cards)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("read").add_argument("note", type=Path)
    write = modes.add_parser("apply")
    write.add_argument("note", type=Path)
    write.add_argument("proposal", type=Path)
    args = parser.parse_args()
    try:
        path = args.note.resolve(strict=True)
        raw = path.read_bytes()
        catalog = locate_catalog(raw.decode())
        if args.mode == "read":
            _, cards = locate_cards(raw.decode())
            result = {
                "fingerprint": catalog[3],
                "note_fingerprint": hashlib.sha256(raw).hexdigest(),
                "rows": catalog[2],
                "cards": validate_cards(cards, catalog[2]),
            }
        else:
            proposal = json.loads(args.proposal.read_text(encoding="utf-8"))
            result = apply(path, raw, proposal, catalog)
        print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
