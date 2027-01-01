# Lynley’s Agent Skills

[简体中文](README.md) | **English**

AI agent skills I use in everyday projects.

| Skill | What it does | Requirements |
| --- | --- | --- |
| [Mum Test](skills/mum-test.md) | Helps independent developers, entrepreneurs, and product leads evaluate product ideas and identify needs worth exploring. Use it to prepare for or conduct user interviews, review how people use a product during a trial, design prototypes or payment experiments, and decide whether to invest more. | An agent that can read Markdown. |
| [Private Media Library](skills/private-media-library/SKILL.md) | Sync selected Quark Drive folders to an Obsidian note with a poster wall organized by source folder. | Quark Drive skill, Obsidian, and Python 3.9+. The poster wall requires Dataview JavaScript queries. |
| [Apple Photos](skills/apple-photos/SKILL.md) | Analyze, organize, and archive an Apple Photos library with PhotoKit. | macOS, Photos permission, and the Swift toolchain. |

## Installation

Give your agent [mum-test.md](skills/mum-test.md) directly. To invoke it as `$mum-test` in Codex, copy it to `mum-test/SKILL.md` inside your skills directory and keep the front matter.

For [Private Media Library](skills/private-media-library/) and [Apple Photos](skills/apple-photos/), copy the entire skill directory. Codex uses `~/.agents/skills/` for personal skills and `.agents/skills/` in your project for project skills. Open a new session and invoke the skill by name. [Codex skill documentation](https://developers.openai.com/codex/skills)

To try Private Media Library, authorize the Quark Drive skill, give your agent an Obsidian vault and a Quark folder, and ask it to preview the first sync. For Apple Photos, start with a read-only library analysis. [Private Media Library setup](README.md#私人影音库) · [Apple Photos setup](README.md#apple-photos)

## Source and licenses

Apple Photos is maintained in its original repository. This collection includes an installable snapshot. [Apple Photos source repository](https://github.com/lynnete07/apple-photos-skill)

Private Media Library and Apple Photos each include an MIT license. [Private Media Library license](skills/private-media-library/LICENSE) · [Apple Photos license](skills/apple-photos/LICENSE)
