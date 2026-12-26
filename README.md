# 二轮改编优化 2.0 Skill

中文小说原著机制重生与二轮深改 Skill。

它有三种模式：

- **A. 原著机制重生**：只给一本原著时，提取抽象的读者回报和故事机制，生成三个真正不同的新方案；通过七轴反映射审计后，重建人物、关系、世界、因果和结局，再逐章生产并做精彩度与低痕迹盲审。
- **B. 二轮深改**：已有初步改写稿时，做对照审计、去表面平替、人物与因果重构、逐章深度改写和全书连续性复核。
- **C. 对照审计**：只判断换皮感、结构映射和问题等级，不直接改稿。

它不承诺“一键生成无痕精品”。精彩度和低痕迹都被转化成可检查的门槛：方案评分不过不进大纲，样章不过不批量生产，P0/P1 问题未解决不交付为定稿。

## 克隆

```bash
git clone https://github.com/liangbing197400-cmyk/novel-second-pass-adaptation.git
```

## 使用 Skills CLI 安装

```bash
npx skills add liangbing197400-cmyk/novel-second-pass-adaptation --skill novel-second-pass-adaptation
```

## 手动安装

把 `skills/novel-second-pass-adaptation/` 整个文件夹复制到目标 App 的 Skills 目录。不要只复制 `SKILL.md`，否则机制重生流程、质量门槛、模板和审计脚本会丢失。

不支持 Skill 的聊天 App 可以使用根目录的 `PROMPT.md`。

## Claude Code

个人安装，把整个 `novel-second-pass-adaptation` 文件夹复制到：

- macOS / Linux：`~/.claude/skills/novel-second-pass-adaptation/`
- Windows：`%USERPROFILE%\.claude\skills\novel-second-pass-adaptation\`

项目安装，把文件夹复制到项目内的 `.claude/skills/novel-second-pass-adaptation/`。

重启或新开会话后，可以直接说：使用二轮改编优化 2.0 Skill 的 A 模式处理这本原著。

## Codex、Cursor、Copilot、Gemini CLI、OpenCode 等

支持 Agent Skills 的工具通常读取以下位置，具体以该 App 当前版本为准：

- 个人目录：`~/.agents/skills/novel-second-pass-adaptation/`
- 项目目录：`.agents/skills/novel-second-pass-adaptation/`

把整个文件夹复制过去，不要只复制 `SKILL.md`。新开会话后用自然语言点名调用。

## Claude.ai、ChatGPT 等网页或手机 App

如果 App 提供 Skills、自定义智能体、项目知识或文件上传功能，优先上传整个 Skill 文件夹。若它只支持自定义指令，把 `PROMPT.md` 的全部内容粘贴进去。

普通聊天 App 如果没有 Skill、项目知识或文件能力，就在新对话开头粘贴 `PROMPT.md`，再发送小说文本。长篇小说可能超过单次上下文，需要分卷或分章发送，并让 AI 持续维护人物、时间线、知情范围和伏笔台账。

## 调用示例

只给原著，生成新小说方案：

```text
使用二轮改编优化 2.0 Skill 的 A 模式。
这是原著。先提取抽象机制并建立禁用映射清单，
再给我三个真正不同的新方案和评分。不要逐章对照改写。
```

已有初步改写稿，做二轮深改：

```text
使用二轮改编优化 2.0 Skill 的 B 模式。
这是我的初步改写稿和原著。先做全书审计和关键节拍映射，
找出表面平替、人物动机、因果和连续性问题。
先不要覆盖原稿，给我 P0/P1 问题清单和二轮改编方案。
```

## 审计脚本

脚本只使用 Python 标准库，需要 Python 3.10 或更高版本：

```bash
python3 scripts/manuscript_audit.py <稿件路径>
python3 scripts/manuscript_audit.py <稿件路径> --source <参照路径>
```

支持 TXT、Markdown 和 DOCX。脚本输出只是机械统计和文字重合线索，不判断文学质量、结构相似度、原创性或版权状态。

## 权利边界

用户自己的作品、已获授权改编的作品、公有领域作品和私人学习，可以进入相应流程。仍受版权保护且没有授权的作品，只做评论、结构分析，或提取高度抽象机制后进行真正独立的原创重构；本 Skill 不以保留原著骨架换皮、降低查重、躲避识别或冒充原创为目标。
