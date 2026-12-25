---
name: velon_AI_write
description: >-
  【仅限手动点名调用 / MANUAL INVOCATION ONLY】DO NOT auto-activate or load this skill on general writing, polishing, de-AI, academic paper, self-media, novel, or Word (.docx) requests. Activate ONLY when the user explicitly names "velon_AI_write" (or "/velon_AI_write") in their message.
disable-model-invocation: true
user-invocable: true
---

# velon_AI_write — 个人专属七合一去 AI 味与纯净 Word 写作总控台

## 铁律 0：严格手动调用与强制单点路由（最高优先级）

1. **禁止主动触发**：如果用户在当前对话中没有明确点名调用 `velon_AI_write`（或 `/velon_AI_write`），**严禁主动执行本技能**。
2. **禁止自作主张猜模块**：调用本技能时，用户**必须明确指定使用下方 `1` ~ `7` 中的哪一项**（支持单独指定某一项，或指定 **`1~6 中某一项 + 7`** 组合完成“写作/去AI味 + 导出定制 Word”）。
   - 若用户只说了“用 `velon_AI_write` 帮我改下这段话”，**没有指明用 1~7 里的哪一项**，你**绝对不能**自行猜测或偷读下面的子模块文件！必须先输出下方的【七大模块菜单】请用户指定编号。
   - 若用户指定了 **第 5 项（自媒体写作）**，但没有指明是 **`5A 富有逻辑型`** 还是 **`5B 脑残口播型`**，也必须先追问一句确认流派。
3. **按需隔离加载（防串味 & 省 Token）**：确认用户指定的编号后，**只准读取该编号对应的 `MODULE.md` 及其关联文件**，严禁读取任何未指定的其他编号目录，防止不同文体规则互相打架！

---

## 七大模块菜单与路由表

本技能目录结构基于当前 `SKILL.md` 所在根目录定位（所有子模块均位于同级的 `./modules/` 下）：

| 编号 | 模块名称与适用场景 | 对应加载的模块入口文件（仅在用户指定该编号时读取！） |
| :---: | :--- | :--- |
| **1** | **通用去 AI 味（适合短文章 / 日常文稿润色）**<br>源自 `Humanizer-zh`：保事实与确定度，清理短文空话、重复与模板表达 | [modules/1_general_short/MODULE.md](./modules/1_general_short/MODULE.md) |
| **2** | **润色论文（适合长文章 / 语料统计深度去 AI 味）**<br>源自 `lieflat-less-ai-tone`：`detect.py` 定量检测 + 语义层判读 + 分级改写与复测 | [modules/2_paper_polish_long/MODULE.md](./modules/2_paper_polish_long/MODULE.md) |
| **3** | **突破防御性写作（学术/观点鲜明直给）**<br>源自 `anti-defensive-writing`：剔除论文中过度叠甲、无意义免责铺垫与假谦虚（英文稿读同目录 `MODULE_EN.md`） | [modules/3_anti_defensive/MODULE.md](./modules/3_anti_defensive/MODULE.md) |
| **4** | **降低论文 AIGC 率（中英学术查重降率专项）**<br>源自 `aigc-reduce`：`aigc_scan.py` 扫描 + 三轮改写协议打破统计平滑度，锁死术语数据引文 | [modules/4_aigc_reduce/MODULE.md](./modules/4_aigc_reduce/MODULE.md) |
| **5** | **自媒体写作**（需区分两个子流派）：<br>• **5A 富有逻辑型**（源自李继刚 `ljg-writes`：概念可指认、关系可运行、经得住反例的深度逻辑文）<br>• **5B 脑残口播型**（源自 `taishang-laojun`：短视频爆款钩子、口语接地气口播稿与去 AI 味六刀） | • 5A 逻辑型：[modules/5_self_media/logic_ljg/MODULE.md](./modules/5_self_media/logic_ljg/MODULE.md)<br>• 5B 口播型：[modules/5_self_media/spoken_taishang/MODULE.md](./modules/5_self_media/spoken_taishang/MODULE.md) |
| **6** | **小说写作**（源自 `oh-story` 精选核心四件套，按任务子目标按需选读）：<br>• 小说去 AI 味润色：`deslop/MODULE.md`<br>• 长篇小说创作：`long_write/MODULE.md`<br>• 短篇故事创作：`short_write/MODULE.md`<br>• 小说审稿质检：`review/MODULE.md` | • 去味：[modules/6_novel_writing/deslop/MODULE.md](./modules/6_novel_writing/deslop/MODULE.md)<br>• 长篇：[modules/6_novel_writing/long_write/MODULE.md](./modules/6_novel_writing/long_write/MODULE.md)<br>• 短篇：[modules/6_novel_writing/short_write/MODULE.md](./modules/6_novel_writing/short_write/MODULE.md)<br>• 审稿：[modules/6_novel_writing/review/MODULE.md](./modules/6_novel_writing/review/MODULE.md) |
| **7** | **Word 写作与纯净排版导出（`.docx`）**<br>纯黑 `#000000` + 中文 `仿宋_GB2312` + 英文 `Times New Roman` + 小四 12pt + 1.5 倍行距 + 首行缩进 2 字符 + 无页眉页脚 + 无夸张大字重点突出样式 | [modules/7_word_writer/MODULE.md](./modules/7_word_writer/MODULE.md) |

---

## 标准执行工作流

1. **核验指令参数**：
   - 检查用户是否已明确指定 `1` ~ `7` 编号（例如：“调用 `velon_AI_write`，用第 2 项润色下面这篇长文”，或“调用 `velon_AI_write` 的 3+7 写一段并导出 Word”）。
   - **未指定编号时**：立即停止，打印上方 `1` ~ `7` 简明选项菜单询问用户，等待用户回复后再继续。
2. **加载指定子模块**：
   - 仅使用 `read_file` 读取用户所选编号对应的 `MODULE.md`。
   - 若该 `MODULE.md` 内部引用了同目录下的 `references/*.md`、`Workflows/*.md` 或 `scripts/*.py` / `*.js`，请以**该 `MODULE.md` 所在的子目录**为相对路径基准去读取或执行（Windows 环境下 Python 命令统一使用 `python`）。
3. **组合输出 Word（当用户同时选了 `7` 或单独选了 `7`）**：
   - 若是 `X + 7`（如 `1+7`、`2+7`、`4+7`）：先严格遵循 `X` 模块规则完成文字起草或去 AI 味改稿，再读取 `modules/7_word_writer/MODULE.md`，调用 `build_velon_docx.py --verify` 输出纯净 `.docx` 文件。
   - 若是单独选 `7`：直接读取 `modules/7_word_writer/MODULE.md`，按文面铁律处理文稿并通过 `build_velon_docx.py --verify` 生成 `.docx`。
