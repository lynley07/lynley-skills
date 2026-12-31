# 私人影音库 Skill

用 AI Agent 和夸克网盘维护一篇 Obsidian 影音笔记。用指定的网盘文件夹建立收藏，按文件夹分类浏览海报、简介、已收藏季数和最近播出，并打开夸克目录。

## 安装

### 1. 安装本 Skill

从本仓库取用 `skills/private-media-library`，或下载并解压独立发布包。将含 `SKILL.md` 的整个 `private-media-library` 文件夹放进 Agent 的技能目录，保留里面的 `assets`、`references` 和 `scripts`。Codex 个人安装目录为 `~/.agents/skills/private-media-library`，已有同名 Skill 时先核对版本。安装后打开新会话，输入 `$private-media-library` 或直接让 Agent 管理私人影音库。[Codex 技能目录说明](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)

同步脚本需要 **Python 3.9 或更新版本**，只用 Python 标准库。

### 2. 安装并授权夸克网盘 Skill

从[夸克官方安装页](https://b.quark.cn/apps/quarkcloud_skill_info/routes/V-sc7gOBT?uc_param_str=dsdnfrpfbivesscpgimibtbmnijblauputogpintnwktprchmtkp)获取当前发布的 `quarkclouddrive`，按[官方使用手册](https://www.quark.cn/documents/help/quark-drive-skill)安装。确保两个 Skill 由同一个 Agent 环境访问。使用夸克原有的授权流程，让用户在官方授权页确认账号和范围。登录后先让 Agent 只读列出目标目录，以确认连接。整理已有资源需要夸克 Skill 支持相应的移动和改名流程。

### 3. 建立 Obsidian 笔记

准备一个 Agent 能访问和写入的 Obsidian 仓库。把笔记名、仓库路径和夸克目录告诉 Agent，例如：

> 用 private-media-library 在我的 Obsidian 仓库里创建一篇私人影音库，来源是夸克的「影视／英剧」。先只读核对收藏并预览整理方案。

Agent 会使用随附的[空白模板](assets/library-template.md)，设置笔记属性 `media_quark_folders`，随后更新同一篇笔记。首次先核对目标目录和变更预览，确认整理后再执行。增加一个来源文件夹即可增加一个分类，例如在「影视／英剧」之外再加入「影视／动漫」。

如需海报墙，在目标仓库的「设置 → 第三方插件」中安装并启用 [Dataview](https://github.com/blacksmithgu/obsidian-dataview)，再打开 Dataview 的 **Enable JavaScript Queries**，用阅读视图打开笔记。手机端也要在打开该笔记的仓库启用 Dataview 和 JavaScript 查询。等仓库同步后，在阅读视图点一张卡的「在夸克打开」，分别核对 App 是否打开、是否到达对应目录、能否播放。缺少 Dataview 时可以展开「收藏原表」。 已在一套 iPhone、Obsidian 与夸克网盘 App 的组合上验证，目录可打开并播放。请在自己的设备上复测。远程海报需联网加载，图片站会接收到常规的图片请求，其中包含网络连接信息及所请求的海报。

## 日常使用

- **手动同步**。让 Agent 按本 Skill 同步。发现新增、补季、改名等变动时，先按已授权规则整理网盘，复查后再更新收藏表、分类、简介、最近播出和缺失海报。
- **每周同步**。例如「每周日 20:00（Asia/Shanghai）同步这篇影音库，先整理变化的资源，再更新收藏和海报。」需要本地调度器能访问 Obsidian 与已授权的夸克 Skill。先手动跑通，再创建任务。[完整设置流程](references/setup-and-schedule.md)
- **清理**。让 Agent 把确认待清理的项目集中移到「待删除」，由你操作回收站。

入口为 [SKILL.md](SKILL.md)。实际收藏、仓库路径、授权和定时任务保存在各自的本地环境。

公开包使用 [MIT 许可证](LICENSE)。
