# 二轮改编优化 2.2

中文小说原著机制重生、二轮深改与网文生产 Skill。

它不是把原著逐章换名、换职业、换地点，而是先提取抽象的读者回报和故事机制，再重建人物、关系、世界、事件因果和结局。目标是生成一部能独立成立的新小说，同时用可检查的门槛控制精彩度和原著痕迹。

## 三种模式

- **A. 原著机制重生**：只给一本原著或参照小说。提取抽象机制，建立禁用映射清单，生成至少三个真正不同的方案，经七轴反映射审计后重建新作。
- **B. 二轮深改**：已有初步改写稿。审计表面平替，重构人物动机、因果、关系和连续性，逐章深改。
- **C. 对照审计**：只判断文字、人物、关系、转折顺序、秘密结构和结局功能的相似风险，不直接改稿。

## 2.1 网文生产层与 2.2 运行时可靠性层

长篇生产叠加文件系统记忆、追踪主数据唯一事实源、续写状态卡、作者真相/读者已知/人物已知三分离、专业分工、题材与平台知识分阶段读取、旧稿逆向导入、写前守卫、写后提交、去 AI 味分级处理和确认制作者记忆。

2.2 再叠加章节工作区与原子提交、带正文证据的结构化状态增量及校验脚本、作者意图/当前焦点/本章意图输入治理、上下文编译 trace、observation 审稿、非正史分支推演、字数治理、证据化文风指南、作品形态 Profile 和失败恢复。

## 克隆

```bash
git clone https://github.com/liangbing197400-cmyk/novel-second-pass-adaptation.git
```

## Skills CLI 安装

```bash
npx skills add liangbing197400-cmyk/novel-second-pass-adaptation --skill novel-second-pass-adaptation
```

也可以把 `skills/novel-second-pass-adaptation/` 整个文件夹复制到目标 App 的 Skills 目录。不要只复制 `SKILL.md`，否则机制重生、质量门槛、网文生产层、运行时可靠性层、模板和脚本会丢失。

不支持 Skill 的 App 可以把 `PROMPT.md` 作为系统提示或新对话开头，再发送小说文件或分章文本。

## 调用示例

```text
使用二轮改编优化 2.2 Skill 的 A 模式。
这是原著。先提取抽象机制并建立禁用映射清单，
再给我三个真正不同的新方案和评分。不要逐章对照改写。
```

## 审计脚本

```bash
python3 skills/novel-second-pass-adaptation/scripts/manuscript_audit.py <稿件路径>
python3 skills/novel-second-pass-adaptation/scripts/manuscript_audit.py <稿件路径> --source <参照路径>
python3 skills/novel-second-pass-adaptation/scripts/tracking_state_check.py <_tracking-state.json> --delta <state-delta.json>
```

脚本只做机械统计、文字重合、AI 腔句式、工程词和状态结构排查，不判断文学质量、结构相似度或版权状态。

## 权利边界

用户自己的作品、已获授权改编的作品、公有领域作品和私人学习可以进入相应流程。仍受版权保护且没有授权的作品，只做评论、结构分析，或提取高度抽象机制后真正独立重构；本 Skill 不以保留原著骨架换皮、降低查重、躲避识别或冒充原创为目标。
