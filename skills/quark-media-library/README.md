# 夸克网盘影视库

整理夸克网盘中的影视资源，转化成 HTML 海报墙入口（包含剧集简介、更新信息等），点击后跳转至夸克浏览器/夸克网盘进行播放。

将含 [SKILL.md](SKILL.md) 的目录放入 Agent 的技能目录，保留 `assets`、`references` 和 `scripts`。更新工具需要 Python 3.9 或更高版本，在同一个 Agent 环境安装并授权 [夸克网盘 Skill](https://www.quark.cn/documents/help/quark-drive-skill)。

> 用 quark-media-library 创建片库，夸克文件夹是「影视/英剧」和「影视/动漫」。

首次需要指定夸克文件夹。以后可说「同步片库」，沿用已保存的文件夹和页面路径。每次同步都核对作品文件夹命名，发现不合规时先提供改名方案。生成的 HTML 可以自行发布或封装。[首次使用和定时同步](references/setup-and-schedule.md)

公开包使用 [MIT 许可证](LICENSE)。
