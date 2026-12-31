# Lynley 的 Agent Skills

**简体中文** | [English](README_EN.md)

我在日常项目中使用的 AI Agent 技能合集。

| Skill | 适合用来做什么 |
| --- | --- |
| [妈妈测试](#妈妈测试) | 用行为证据、访谈或小实验验证产品需求，判断该继续、调整还是停手。 |
| [私人影音库](#私人影音库) | 把夸克网盘的收藏同步到 Obsidian，按来源浏览海报和已收藏季数。 |
| [Apple Photos](#apple-photos) | 在 Mac 上分析、整理和归档 Apple Photos 图库。 |

## 安装

单篇 Markdown 可以直接交给 Agent 阅读。要在 Codex 中用 `$mum-test` 调用，把 [mum-test.md](skills/mum-test.md) 复制为 `mum-test/SKILL.md`，保留文件头的元数据。

私人影音库和 Apple Photos 各自带有运行文件。安装时复制整个技能目录。Codex 的个人技能目录为 `~/.agents/skills/`，项目技能目录为 `.agents/skills/`。安装后打开新会话，再用 `$技能名` 调用。[Codex 技能文档](https://developers.openai.com/codex/skills)

## 妈妈测试

基于 Rob Fitzpatrick 的《The Mom Test》。适合验证新产品想法、筛选功能需求、整理客户反馈，或设计下一次试用和试单。[打开 mum-test.md](skills/mum-test.md)

> 我打算做一个给小型工作室用的自动对账工具。请用妈妈测试 Skill 先判断最值得排除的风险，给我一个本周能做的验证动作和停止条件。

## 私人影音库

安装 [private-media-library](skills/private-media-library/)，保留其中的模板、参考资料和脚本。同步脚本需要 Python 3.9 或更新版本，只使用标准库。[技能入口](skills/private-media-library/SKILL.md) · [MIT 许可证](skills/private-media-library/LICENSE)

### 授权夸克网盘

从[夸克官方安装页](https://b.quark.cn/apps/quarkcloud_skill_info/routes/V-sc7gOBT?uc_param_str=dsdnfrpfbivesscpgimibtbmnijblauputogpintnwktprchmtkp)获取当前发布的 `quarkclouddrive`，按[官方使用手册](https://www.quark.cn/documents/help/quark-drive-skill)安装。确保两个 Skill 由同一个 Agent 环境访问。使用夸克原有的授权流程，让用户在官方授权页确认账号和范围。登录后先让 Agent 只读列出目标目录，以确认连接。整理已有资源需要夸克 Skill 支持相应的移动和改名流程。

### 建立 Obsidian 笔记

准备一个 Agent 能访问和写入的 Obsidian 仓库。把笔记名、仓库路径和夸克目录告诉 Agent，例如：

> 用 private-media-library 在我的 Obsidian 仓库里创建一篇私人影音库，来源是夸克的「影视／英剧」。先只读核对收藏并预览整理方案。

Agent 会使用随附的[空白模板](skills/private-media-library/assets/library-template.md)，设置笔记属性 `media_quark_folders`，随后更新同一篇笔记。首次先核对目标目录和变更预览，确认整理后再执行。增加一个来源文件夹即可增加一个分类，例如在「影视／英剧」之外再加入「影视／动漫」。

如需海报墙，在目标仓库的「设置 → 第三方插件」中安装并启用 [Dataview](https://github.com/blacksmithgu/obsidian-dataview)，再打开 Dataview 的 **Enable JavaScript Queries**，用阅读视图打开笔记。手机端也要在打开该笔记的仓库启用 Dataview 和 JavaScript 查询。等仓库同步后，在阅读视图点一张卡的「在夸克打开」，分别核对 App 是否打开、是否到达对应目录、能否播放。缺少 Dataview 时可以展开「收藏原表」。已在一套 iPhone、Obsidian 与夸克网盘 App 的组合上验证，目录可打开并播放。请在自己的设备上复测。远程海报需联网加载，图片站会接收到常规的图片请求，其中包含网络连接信息及所请求的海报。

## 日常使用

- **手动同步**。让 Agent 按本 Skill 同步。发现新增、补季、改名等变动时，先按已授权规则整理网盘，复查后再更新收藏表、分类、简介、最近播出和缺失海报。
- **每周同步**。例如「每周日 20:00（Asia/Shanghai）同步这篇影音库，先整理变化的资源，再更新收藏和海报。」需要本地调度器能访问 Obsidian 与已授权的夸克 Skill。先手动跑通，再创建任务。[完整设置流程](skills/private-media-library/references/setup-and-schedule.md)
- **清理**。让 Agent 把确认待清理的项目集中移到「待删除」，由你操作回收站。

## Apple Photos

用 PhotoKit 读取和整理图库。准备能访问目标图库的 Mac、Swift 工具链和系统 Photos 权限。安装 [apple-photos](skills/apple-photos/) 后，在新会话输入 `$apple-photos`，可以先让 Agent 只读分析图库。[技能入口与权限说明](skills/apple-photos/SKILL.md)

Apple Photos 在原仓库维护和发布。这里收录源提交 `782ed1c7038a71ba636cbe805d7ef06e378ad6c0` 的可安装快照。[Apple Photos 原仓库](https://github.com/lynnete07/apple-photos-skill) · [MIT 许可证](skills/apple-photos/LICENSE)
