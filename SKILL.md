---
name: velon_AI_write
description: >-
  【仅限手动点名调用 / MANUAL INVOCATION ONLY】DO NOT auto-activate or load this skill on general writing, polishing, de-AI, academic paper, self-media, novel, or Word (.docx) requests. Activate ONLY when the user explicitly names "velon_AI_write" (or "/velon_AI_write") in their message.
disable-model-invocation: true
user-invocable: true
---

# velon_AI_write

## 铁律 0：仅限手动调用（禁止主动触发）

如果用户在当前消息中没有明确调用 `velon_AI_write`（或 `/velon_AI_write`），**严禁主动激活或执行本技能**。

---

## 第一步：调用后一律先列出八个模块询问，并启动 2 分钟超时默认机制

用户每次调用本技能后，**无论用户在调用消息中附带了什么文本内容，都严禁跳过询问直接读取子模块执行**，必须严格按以下顺序执行第一步：

1. **在对话中用普通文本原样列出以下八个模块，询问用户使用哪个模块**（**严禁使用 `ask_question` / `AskUserQuestion` 等阻塞式弹窗工具**，否则会导致 2 分钟定时器无法在超时后自动接管执行）：

   - `1-通用/短句`
   - `2-长文润色与评价`
   - `3-突破防御性写作`
   - `4-降低学术论文的AIGC率`
   - `5A-有脑子的自媒体创作`
   - `5B-短视频口播创作`
   - `6-小说写作`
   - `7-word排版`

   同时提示用户：请回复要使用的模块编号（如超过 2 分钟未选择，将默认使用 `1-通用/短句`）。

2. **在同一轮立即启动 2 分钟（120 秒）超时定时器并结束本轮等待**：
   - 若当前环境支持 `schedule` 工具（如 Antigravity）：在输出上述询问文本的同一轮，立即调用 `schedule` 工具，参数严格设为：
     - `DurationSeconds`: `120`
     - `TimerCondition`: `"any"`（用户在 2 分钟内一旦回复，定时器自动提前取消）
     - `Prompt`: `"用户已超过2分钟没有选择模块，请立即默认按【1-通用/短句】读取 ./modules/1_general_short/MODULE.md 并执行下一步。"`
   - 调用完 `schedule` 后**立即结束当前轮次（不再调用任何其他工具，也不要提前偷读 `./modules/` 下的文件）**，等待用户回复或 2 分钟定时器唤醒。

---

## 第二步：根据用户选择（或 2 分钟超时默认项）按需加载模块执行

- **若用户在 2 分钟内回复了选择**：读取用户所选模块对应的入口文件执行下一步（若用户同时选择了写作/润色模块与 `7-word排版`，则先按所选写作模块完成文本处理，再按 `7-word排版` 导出 `.docx`）。
- **若用户超过 2 分钟没有选择（收到 120 秒定时器超时唤醒通知）**：默认选择 **`1-通用/短句`**，立即读取 `./modules/1_general_short/MODULE.md` 对用户待处理的文本执行下一步（若用户调用时还未提供待处理文本，则告知已默认进入 `1-通用/短句` 模式并请用户发送文本）。
- **隔离原则**：只准读取被选定模块对应的 `MODULE.md` 及其同目录下的关联文件，**严禁读取任何未选中的其他模块目录**。

---

## 八个模块对应路由表

以下路径均相对于当前 `SKILL.md` 所在根目录：

| 模块 | 对应加载入口文件 |
| :--- | :--- |
| `1-通用/短句` | [modules/1_general_short/MODULE.md](./modules/1_general_short/MODULE.md) |
| `2-长文润色与评价` | [modules/2_paper_polish_long/MODULE.md](./modules/2_paper_polish_long/MODULE.md) |
| `3-突破防御性写作` | [modules/3_anti_defensive/MODULE.md](./modules/3_anti_defensive/MODULE.md)（英文论文读同目录 `MODULE_EN.md`） |
| `4-降低学术论文的AIGC率` | [modules/4_aigc_reduce/MODULE.md](./modules/4_aigc_reduce/MODULE.md) |
| `5A-有脑子的自媒体创作` | [modules/5_self_media/logic_ljg/MODULE.md](./modules/5_self_media/logic_ljg/MODULE.md) |
| `5B-短视频口播创作` | [modules/5_self_media/spoken_taishang/MODULE.md](./modules/5_self_media/spoken_taishang/MODULE.md) |
| `6-小说写作` | • 去 AI 味：[modules/6_novel_writing/deslop/MODULE.md](./modules/6_novel_writing/deslop/MODULE.md)<br>• 长篇写作：[modules/6_novel_writing/long_write/MODULE.md](./modules/6_novel_writing/long_write/MODULE.md)<br>• 短篇写作：[modules/6_novel_writing/short_write/MODULE.md](./modules/6_novel_writing/short_write/MODULE.md)<br>• 审稿质检：[modules/6_novel_writing/review/MODULE.md](./modules/6_novel_writing/review/MODULE.md) |
| `7-word排版` | [modules/7_word_writer/MODULE.md](./modules/7_word_writer/MODULE.md)（调用同模块 `scripts/build_velon_docx.py --verify` 输出 `.docx`） |
