# Lynley 的 Agent Skills

**简体中文** | [English](README_EN.md)

我在日常项目中使用的 AI Agent 技能合集。

| Skill | 适合用来做什么 |
| --- | --- |
| [妈妈测试](skills/mum-test.md) | 用行为证据、访谈或小实验验证产品需求，判断该继续、调整还是停手。 |
| [夸克网盘影视库](skills/quark-media-library/SKILL.md) | 整理夸克网盘中的影视资源，转化成 HTML 海报墙入口（包含剧集简介、更新信息等），点击后跳转至夸克浏览器/夸克网盘进行播放。 |
| [Apple Photos](skills/apple-photos/SKILL.md) | 在 Mac 上分析、整理和归档 Apple Photos 图库。 |

## 如何让 AI Agent 使用 Skill

- **单个 Markdown 文件**。把文件发给 Agent，或提供它能读取的链接，请它按文档完成你的任务。
- **带脚本或模板的技能目录**。下载整个目录并保留文件结构。让 Agent 先读 `SKILL.md`，再按说明使用目录里的脚本和模板。
