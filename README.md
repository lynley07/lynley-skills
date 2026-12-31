# Lynley 的 Agent Skills

我在日常项目里使用的 AI Agent 技能合集，涵盖产品需求验证、私人影音库和 Apple Photos 图库整理。每个 Skill 都可以单独安装。

A collection of AI agent skills I use in everyday projects, from validating product ideas to organizing a personal media library and managing Apple Photos. Each skill can be installed individually.

| Skill | 能做什么 | 运行要求 |
| --- | --- | --- |
| [私人影音库](skills/private-media-library/README.md) | 把选定的夸克网盘文件夹同步成一篇可按来源分类的 Obsidian 海报墙。 | 夸克网盘 Skill、Obsidian、Python 3.9+。海报墙需启用 Dataview JavaScript 查询。 |
| [妈妈测试](skills/mum-test/README.md) | 验证产品需求，设计低成本实验，决定下一步是继续、调整还是停手。 | 支持读取 `SKILL.md` 的 Agent。 |
| [Apple Photos](skills/apple-photos/README.md) | 用 PhotoKit 分析、整理和归档 Apple Photos 图库。 | macOS、Photos 授权和 Swift 工具链。 |

## 安装

下载或克隆这个仓库，把 `skills/` 下想用的整个文件夹复制到 Agent 的 Skill 目录。Codex 的个人技能目录为 `~/.agents/skills/`，项目技能目录为项目中的 `.agents/skills/`。[Codex 安装目录说明](https://developers.openai.com/api/reference/cli)

打开新会话，调用对应的 Skill，例如 `$private-media-library`、`$mum-test` 或 `$apple-photos`。各技能的使用说明和运行要求见上表。

## 来源和许可证

Apple Photos 在原仓库维护和发布。本合集提供入口和可独立安装的版本快照。[Apple Photos 原仓库](https://github.com/lynnete07/apple-photos-skill)

Apple Photos is maintained and released in its original repository. This collection provides an entry point and an installable snapshot. [Original Apple Photos repository](https://github.com/lynnete07/apple-photos-skill)

私人影音库与 Apple Photos 各自附有 MIT 许可证。妈妈测试目前未附许可证。
