# 收藏原表与卡片资料

同一篇笔记维护两个折叠区。收藏原表的六列依次是中文名、英文名、首播年份、已收藏、核对备注、海报。列值内的竖线按 Markdown 规则转义。卡片资料位于 `media-cards:start` 和 `media-cards:end` 之间，以「原表英文名|原表首播年份」为键，资料可为空对象。各类别名称来自来源文件夹，作品可以归入多个类别。

## 更新工具

使用 Python 3.9 或更新版本。安装后从任意工作目录调用。

```sh
python3 "/path/to/private-media-library/scripts/update_catalog.py" read "/path/to/影音库.md"
python3 "/path/to/private-media-library/scripts/update_catalog.py" apply "/path/to/影音库.md" "/path/to/proposed-catalog.json"
```

`read` 返回 `fingerprint`、`note_fingerprint`、`rows` 和 `cards`。确认扫描范围、分页和整理结果后，提交相同结构的完整目标集合，未变化的数据照抄。旧调用可以只提交原表的 `fingerprint` 和 `rows`，工具会保留仍在原表中的卡片资料。改名需把资料迁到更新后的键，移除原表条目后相应资料会被清掉。

原表每行是六个单行字符串。海报字段使用 HTTPS Markdown 链接或「待补」。卡片资料可以包含 `categories`、`summary`、`latest` 和 `link`。

```json
{
  "Fictional Example|2026": {
    "categories": ["英剧"],
    "summary": "虚构示例。",
    "latest": {"label": "S01E02", "date": "2026-01-08"}
  }
}
```

入口使用授权查询返回的官方 HTTPS 目录链接，格式为夸克网盘的 `/open/v1/oauth/agent` 页面加 `skill-sub-file-list` 的目录参数。原样保存可用链接。没有对应链接时留空，由海报墙省略按钮。脚本只接收不含授权参数的已知官方格式，其他链接需要另行核实。

脚本同时校验两区数据，原子替换笔记，原样保留两区之外的内容。提交卡片资料前核对整篇快照；快照过期时重新读取并合并。脚本对同一路径的写入串行保护。Obsidian 和同步服务仍可独立编辑，建议避免在同步中同时修改原表。授权、完整扫描、作品映射和播出日期由 Agent 复核，脚本负责格式及写入。

查询清单、工具输出和提案 JSON 只在本机处理。发布包和演示使用空模板或虚构数据。
