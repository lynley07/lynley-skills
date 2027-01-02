# 收藏 JSON 与 HTML

每个片库用私人 `catalog.json` 保存指定的夸克文件夹、收藏记录和卡片数据。默认在同目录生成 `index.html`。收藏目录应位于版本控制之外。提案、查询清单和工具输出也保存在私人位置。

用 Python 3.9 或更新版本运行 `scripts/update_catalog.py`。以下命令中的路径按实际位置替换。

```sh
python3 scripts/update_catalog.py init /private/library/catalog.json /private/proposal.json
python3 scripts/update_catalog.py read /private/library/catalog.json
python3 scripts/update_catalog.py apply /private/library/catalog.json /private/proposal.json
python3 scripts/update_catalog.py render /private/library/catalog.json
```

`init` 和 `apply` 必须携带本轮整理复查证明：在候选 JSON 中加入 `organization_check`，每个 `media_quark_folders` 路径恰好对应一项，字段为 `scan_complete`（完整分页）、`postcheck_passed`（按整理规则复查合规）、`checked_entries`（实际核对的作品目录及散文件数，非负整数）、`pending`（未解决项列表，必须为空）和 `evidence`（本轮真实工具结果引用或查询范围摘要，非空）。已经合规不需要改名，但不能省略本轮查询。仅凭已有 HTML 或旧记录不得填通过。工具在写入前阻止缺失、范围不符、查询不完整、未通过核对或有待整理的提交；此结构是 Agent 的核对凭据，不替代服务端实际查询，也不会留在正式收藏 JSON 或 HTML。不要直接修改正式文件绕过检查。

`init` 创建新库并渲染页面，已有收藏时会报错。`read` 返回完整配置、收藏及 `fingerprint`。`apply` 接收带指纹的完整目标集合，保留未变动的配置和记录。指纹不匹配时重新读取并合并。改名时把卡片资料迁到新键，移除收藏时一并移除对应卡片资料。`render` 只在页面缺失时用现有收藏生成页面，也可在首次页面写入失败后重试。只用于明确的既有收藏页面恢复，不是绕过整理验收的同步模式。

```json
{
  "media_quark_folders": ["影视/英剧"],
  "media_quark_categories": {},
  "organization_check": {
    "影视/英剧": {
      "scan_complete": true,
      "postcheck_passed": true,
      "checked_entries": 1,
      "pending": [],
      "evidence": "虚构示例：复查来源完整列表与该剧季目录"
    }
  },
  "rows": [["示例剧", "Fictional Example", "2026", "S01", "收藏备注", "待补"]],
  "cards": {
    "Fictional Example|2026": {
      "categories": ["英剧"],
      "summary": "虚构示例。",
      "latest": {"label": "S01E02", "date": "2026-01-08"}
    }
  }
}
```

收藏列依次为中文名、英文名、首播年份、已收藏、核对备注、海报。海报值使用 `[海报](https://…)`、空字符串或「待补」。卡片键为原表英文名加竖线和年份。`link` 使用已授权查询返回的官方 HTTPS 目录链接，只接受不含授权参数的已知格式。缺可用入口时省略按钮。核对备注留在私人收藏数据中。

私人收藏的 `html_path` 保存原版 HTML 的绝对路径。工具优先用显式传入的 `--html`，然后用 `html_path`，最后用相邻的 `index.html`。在 `~/.config/quark-media-library/config.json` 中用 `catalog_path` 指向默认私人收藏。

可选字段 `media_missing_policy` 接受 `remove_after_complete_scan`，启用以完整复查后的来源目录为准的移除策略。

收藏和页面分别原子替换，内容相同则跳过写入。验收时直接在浏览器打开 `index.html`，核对搜索、类别、最近播出排序、缺图占位和夸克入口。海报图片需要网络。用目标设备验证 App 唤起、目录落点和播放。

## 现有 HTML 和空模板

现有 HTML 是版式来源。日常同步用私人配置里的 `html_path` 指向该页面，保留原有元素、样式和交互。只有作品增减、收藏范围、类别或夸克入口发生变化时才写入页面。简介、最近播出、海报补全和备注本身可以更新私人收藏数据，等对应卡片发生上述变化时再随卡片更新。未受影响的卡片沿用原有 HTML。首次设置与原页面对应的收藏快照时用 `init`，现有页面会保留原样。

已有海报墙若使用 `<script type="application/json" id="library">` 保存卡片，可直接更新其中的数据。更新只替换该区的 JSON，按英文名和年份沿用未变化的卡片数据，原页面的标记、CSS 和 JavaScript 保留原样。沿用页面已有的类别筛选逻辑。随附空模板支持多类别筛选。

接入其他自定义页面时，先确认它从哪里读取类别和卡片数据。沿用原文件的结构，给类别和卡片区加上 `<!-- media-options:start -->` / `<!-- media-options:end -->` 与 `<!-- media-cards:start -->` / `<!-- media-cards:end -->` 两对标记。类别区只包住从来源生成的选项，保留固定选项和外层控件。逐卡沿用时，以 `<!-- media-card:HASH:start -->` 和 `<!-- media-card:HASH:end -->` 包住原卡片，`HASH` 是收藏键「英文名|年份」的 UTF-8 SHA-256 十六进制摘要。确认渲染器输出的卡片元素和类名符合原页面，再用真实数据核对筛选和链接。尚未适配的现有页面先保留原样。

适配到位后，可从页面剥离类别和卡片数据，导出空模板。检查文档其余位置的脚本、属性或注释，移除可能残留的片名、目录入口和用户配置。模板只保留结构、样式及交互。

```sh
python3 scripts/update_catalog.py export-template /private/library/custom.html /private/library/template.html
python3 scripts/update_catalog.py apply /private/library/catalog.json /private/proposal.json \
  --html /private/library/custom.html --template /private/library/template.html
```

页面存在时，以现有页面为准。缺少页面时，优先用用户保存的空模板，以同一份收藏生成到原路径。用户没有自定义模板时，使用 Skill 自带的空模板。它沿用原版片库的海报布局、剧名搜索、类别按钮和三种外观模式。定时任务沿用同一组页面和模板路径。
