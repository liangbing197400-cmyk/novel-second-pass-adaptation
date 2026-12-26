# 二轮改编优化 Skill

对已有初步改写中文小说做对照审计、去表面平替、因果与人物重构、逐章深度改写和全书连续性复核。适用于仿写、改编、衍生创作、审稿、深度优化与定稿。

## 克隆

```bash
git clone https://github.com/liangbing197400-cmyk/novel-second-pass-adaptation.git
```

## 使用 Skills CLI 安装

```bash
npx skills add liangbing197400-cmyk/novel-second-pass-adaptation --skill novel-second-pass-adaptation
```

## 手动安装

把 `skills/novel-second-pass-adaptation/` 整个文件夹复制到目标 App 的 Skills 目录。不要只复制 `SKILL.md`，否则参考文件和审计脚本会丢失。

不支持 Skill 的聊天 App 可以使用根目录的 `PROMPT.md`。

## Claude Code

个人安装，把整个 `novel-second-pass-adaptation` 文件夹复制到：

- macOS / Linux：`~/.claude/skills/novel-second-pass-adaptation/`
- Windows：`%USERPROFILE%\.claude\skills\novel-second-pass-adaptation\`

项目安装，把文件夹复制到项目内的 `.claude/skills/novel-second-pass-adaptation/`。

重启或新开会话后，可以直接说：使用二轮改编优化 Skill，审阅这部改写稿。

## Codex、Cursor、Copilot、Gemini CLI、OpenCode 等

支持 Agent Skills 的工具通常读取以下位置，具体以该 App 当前版本为准：

- 个人目录：`~/.agents/skills/novel-second-pass-adaptation/`
- 项目目录：`.agents/skills/novel-second-pass-adaptation/`

把整个文件夹复制过去，不要只复制 `SKILL.md`，否则参考文件和审计脚本会丢失。新开会话后用自然语言点名调用。

## Claude.ai、ChatGPT 等网页或手机 App

如果 App 提供 Skills、自定义智能体、项目知识或文件上传功能，优先上传整个 Skill 文件夹或本压缩包。若它只支持自定义指令，把 `PROMPT.md` 的全部内容粘贴进去。

普通聊天 App 如果没有 Skill、项目知识或文件能力，就在新对话开头粘贴 `PROMPT.md`，再发送小说文本。长篇小说可能超过单次上下文，需要分卷或分章发送，并让 AI 持续维护人物、时间线和伏笔台账。

## 审计脚本

脚本只使用 Python 标准库，需要 Python 3.10 或更高版本：

```bash
python3 scripts/manuscript_audit.py <改写稿路径>
python3 scripts/manuscript_audit.py <改写稿路径> --source <原著路径>
```

支持 TXT、Markdown 和 DOCX。脚本输出只是机械统计和文本重合线索，不判断文学质量、原创性或版权状态。

## 调用示例

```text
使用二轮改编优化 Skill。
这是我的初步改写稿和原著。先做全书审计和关键节拍映射，
找出表面平替、人物动机、因果和连续性问题。
先不要覆盖原稿，给我 P0/P1 问题清单和二轮改编方案。
```
