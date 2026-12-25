# velon_AI_write

把常用的中文“去 AI 味”写作规则与朴素 Word（`.docx`）排版脚本整合在同一个入口下的 Agent Skill，兼容 Antigravity、Claude Code 和 Codex。

## 为什么做这个仓库

日常用 AI 写中文材料时，有三个很实际的问题：

1. AI 写出来的内容“AI 味”很重，套话、假对比和机械排比多，别人一眼就能看出来是机器生成的。
2. AI 导出的 Word 文档格式很怪，中英文字体混杂，经常带着默认蓝色大号标题、分割线和满篇随机加粗的重点词，一看就不像真人排的稿子。
3. GitHub 上已经有不少优秀的去 AI 味 Skill，但如果把它们一股脑全装进 Agent，不同文体的规则会互相打架（比如自媒体要求碎句口语，论文和公文严禁口语化），既引起调度混乱，又白白增加每次对话的 Token 开销。

随着基础模型能力越来越强，常驻挂载过多 Skill 反而容易束缚模型原本的表达能力；但到了需要对外交付稿件的时候（写中文论文、发公众号或短视频口播、交标准格式 Word 文档），又确实需要一套明确的文风和排版规范。

因此有了这个仓库：把不同场景的去 AI 味和写作模块收进同一个目录，只暴露根目录唯一一个 `SKILL.md` 入口，并在头部加上了标准开关 `disable-model-invocation: true`（禁止模型自动触发，平时完全静默，只有用户主动点名调用时才生效）。内部子模块的说明文件统一改名为 `MODULE.md`，只有当你指定了具体场景编号时，Agent 才会按需读取对应那一项的规则。

## 包含的七个模块

调用时需明确指定使用以下 `1`～`7` 中的哪一项（支持单独调用某一项，也支持“1～6 任选一项 + 7”在改完稿后直接输出 Word）：

| 编号 | 场景与功能 | 说明 |
| :---: | :--- | :--- |
| `1` | 通用去 AI 味（适合短文章） | 保留原文事实、限定条件与作者语气，删改空话、重复和模板句式 |
| `2` | 润色论文（适合长文章） | 先跑本地脚本做语料统计检测，结合语义判读给出分级修改建议，确认后改写并复测 |
| `3` | 突破防御性写作 | 清理学术写作里多余的叠甲、免责铺垫和绕弯子表达，直接陈述核心判断（支持中/英文论文） |
| `4` | 降低论文 AIGC 率 | 扫描句长突发性、模板句密度等指标，通过句法重构打破统计平滑度，同时锁死术语、数据和引文 |
| `5` | 自媒体写作 | 细分为两类：`5A` 富有逻辑型（把一个核心判断写透、经得起反例推敲）；`5B` 口播型（短视频钩子、接地气口播稿与去 AI 味检查） |
| `6` | 小说写作 | 包含网文/小说去 AI 味（`deslop`）、长篇写作、短篇故事写作与审稿质检四个子模块 |
| `7` | 纯净 Word（`.docx`）排版导出 | 底层 OOXML 强制统一格式：纯黑色字体（`#000000`），中文 `仿宋_GB2312`，英文与数字 `Times New Roman`，全文小四号（12pt），1.5 倍行距，正文首行缩进 2 字符，无页眉页脚，不搞夸张大字标题和正文关键词乱加粗 |

## 安装与准备

1. 将本仓库克隆到本地对应的全局 Skill 目录（任选你正在使用的客户端，也可以克隆到常用目录后通过软链接挂载）：

```bash
# Antigravity
git clone https://github.com/velon-thu/velon_AI_write.git ~/.gemini/config/skills/velon_AI_write

# Claude Code
git clone https://github.com/velon-thu/velon_AI_write.git ~/.claude/skills/velon_AI_write

# Codex
git clone https://github.com/velon-thu/velon_AI_write.git ~/.codex/skills/velon_AI_write
```

2. 如需使用第 `7` 项导出 `.docx` 文档，本地需安装 Python 3 与 `python-docx`：

```bash
pip install python-docx
```

## 使用方法

本技能不会在普通对话中自动触发。使用时请在对话中直接点名 `velon_AI_write`（或输入 `/velon_AI_write`），并指明要用的模块编号；如果只点名但没写编号，Agent 会先列出菜单等你指定，不会自行猜测。

常用调用示例：

```text
调用 velon_AI_write 的第 1 项，帮我把下面这段短文去 AI 味：
[粘贴草稿]

调用 velon_AI_write 的第 4 项，扫描并降低这段论文的 AIGC 率：
[粘贴论文段落]

调用 velon_AI_write 的 5A，围绕“xxx”写一篇 1200 字左右的文章。

调用 velon_AI_write 的 5B，按短视频口播风格写一条关于“xxx”的脚本。

调用 velon_AI_write 的 2+7，润色下面这篇长文，完成后导出成 Word 文档：
[粘贴长文]

调用 velon_AI_write 的第 7 项，把这段定稿直接排成 Word 文档保存为 output.docx：
[粘贴定稿]
```

## 扩展与共同创作

欢迎对本仓库进行扩展或提交 PR 共同维护（例如补充公文、技术文档、英译中等新场景规则，或增加新的本地排版模板）。

扩展新模块的操作可以直接交给你的 Agent 自动执行，只需向 Agent 发送类似下面的指令：

```text
请帮我在 velon_AI_write 仓库中扩展一个新的写作场景模块：
1. 在 modules/ 下新建编号目录（例如 8_xxx/）；
2. 将该场景的规则文件命名为 MODULE.md（不要命名为 SKILL.md，避免被客户端扫描器当成独立全局技能自动触发），配套词表或脚本放在同级的 references/ 或 scripts/ 下；
3. 在根目录 SKILL.md 的路由表中补充该编号的入口说明，并更新 README.md。
```

## 致谢与来源

本仓库在整合与编写过程中直接集成了以下开源项目的规则、词表与检测脚本，谨向各位原作者致谢（各子模块内容分别遵循其源仓库原有的开源协议与使用约定）：

1. **模块 1（通用短文去 AI 味）**：[op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)（作者：歸藏 `op7418` 及社区贡献者，源自 [blader/humanizer](https://github.com/blader/humanizer) 与 [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop)，MIT License）
2. **模块 2（语料统计长文/论文润色）**：[larashero3-dotcom/lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone)（作者：`larashero3-dotcom`，遵循源仓库许可证与个人/非商业使用约定）
3. **模块 3（突破学术防御性写作）**：[Adkid-Zephyr/anti-defensive-writing-Skill](https://github.com/Adkid-Zephyr/anti-defensive-writing-Skill)（作者：`Adkid-Zephyr`，MIT License）
4. **模块 4（降低学术论文 AIGC 率）**：[xiaofenggan01/aigc-reduce](https://github.com/xiaofenggan01/aigc-reduce)（作者：`xiaofenggan01`，MIT License）
5. **模块 5A（富有逻辑型自媒体写作）**：[lijigang/ljg-skills](https://github.com/lijigang/ljg-skills) 中的 `ljg-writes` / `ljg-structure` / `ljg-think`（作者：李继刚 `lijigang`，MIT License）
6. **模块 5B（短视频口播创作与去 AI 味）**：[liuhaisi2026212-maker/taishang-laojun](https://github.com/liuhaisi2026212-maker/taishang-laojun)（作者：`liuhaisi2026212-maker`，遵循源仓库许可证约定）
7. **模块 6（小说写作与网文去 AI 味）**：[zenstory-ai/oh-story](https://github.com/zenstory-ai/oh-story) 中的 `story-deslop`、`story-long-write`、`story-short-write`、`story-review`（作者：`zenstory-ai`，MIT License）
8. **模块 7（朴素纯净中文 Word 排版脚本）**：本仓库原创编写（基于 `python-docx` 与底层 OOXML 规范实现）。
