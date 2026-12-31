# Lynley’s Agent Skills

[简体中文](README.md) | **English**

AI agent skills I use in everyday projects.

| Skill | What it does | Requirements |
| --- | --- | --- |
| [Private Media Library](skills/private-media-library/README.md) | Sync selected Quark Drive folders into a categorized poster wall in Obsidian. | Quark Drive Skill, Obsidian, and Python 3.9+. The poster wall uses Dataview JavaScript queries. |
| [Mum Test](skills/mum-test/README.md) | Test product demand, design low-cost experiments, and decide whether to proceed, adjust, or stop. | An agent that can load `SKILL.md`. |
| [Apple Photos](skills/apple-photos/README.md) | Analyze, organize, and archive an Apple Photos library with PhotoKit. | macOS, Photos permission, and the Swift toolchain. |

## Installation

Download or clone this repository. Copy the whole folder for the skill you want from `skills/` into your agent’s skills directory. Codex uses `~/.agents/skills/` for personal skills and `.agents/skills/` in your project for project-specific skills. [Codex installation directories](https://developers.openai.com/api/reference/cli)

Start a new session and invoke the skill by name, for example `$private-media-library`, `$mum-test`, or `$apple-photos`. See the links in the table for setup and usage.

## Source and licenses

Apple Photos is maintained and released in its original repository. This collection includes an installable snapshot. [Original Apple Photos repository](https://github.com/lynnete07/apple-photos-skill)

Private Media Library and Apple Photos each include an MIT license. Mum Test currently has no license file.
