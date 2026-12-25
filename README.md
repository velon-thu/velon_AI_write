# velon_AI_write

减少AI写作痕迹，让AI创作的文字看起来像是人写的。兼容 Antigravity、Claude Code 和 Codex。

## 为什么做这个仓库

1、AI写出来的内容有非常重的“AI味”，别人一看就是AI  
2、AI输出的word格式非常奇怪，别人一看就知道是AI生成的了  
3、github上有非常多去AI味的skill，但是如果把所有的skill都装入agent，不仅会引起调度的混乱且花费的token也会增加

本项目拟整合所有的去AI味的skill，编写统一的入口，在不同协作场景下采用不同的规则（写中文论文、公众号/小红书等自媒体。。。。）

## 使用方法
把这个项目的github链接拷贝给你的agent让它安装即可！

日常使用方法如下：（根据需要选择对应的选项）

![日常使用方法示例](./assets/usage-demo.jpg)

## 包含的八个模块

| 模块 | 说明 |
| :--- | :--- |
| `1-通用/短句` | 保留原文事实、限定条件与作者语气，删改短文中的空话、重复和模板句式 |
| `2-长文润色与评价` | 先运行本地脚本做语料统计检测，结合语义判读输出分级评价与修改建议，确认后改写并复测 |
| `3-突破防御性写作` | 清理学术写作里多余的叠甲、免责铺垫和绕弯子表达，直接陈述核心判断（支持中/英文论文） |
| `4-降低学术论文的AIGC率` | 扫描句长突发性、模板句密度等指标，通过句法重构打破统计平滑度，同时锁死术语、数据和引文 |
| `5A-有脑子的自媒体创作` | 围绕一个核心判断展开逻辑推演，要求概念可指认、关系可运行、案例可映射、经得起反例检验 |
| `5B-短视频口播创作` | 短视频爆款钩子、口语化口播稿撰写与去 AI 味预检 |
| `6-小说写作` | 包含网文/小说去 AI 味（`deslop`）、长篇写作、短篇故事写作与审稿质检子模块 |
| `7-word排版` | 底层 OOXML 强制统一格式：纯黑色字体（`#000000`），中文 `仿宋_GB2312`，英文与数字 `Times New Roman`，全文小四号（12pt），1.5 倍行距，正文首行缩进 2 字符，无页眉页脚，不做夸张大字标题和正文关键词乱加粗 |

## 扩展与共同创作

欢迎补充与共同创作这个仓库！

## 贡献者

- [Velon](https://github.com/velon-thu)
- [Claude Code](https://github.com/claude)
- [Codex](https://github.com/codex)
- [Antigravity](https://github.com/google-antigravity)

## 致谢与来源

本仓库集成了以下开源项目的规则、词表与检测脚本，谨向各位原作者致谢（各子模块内容分别遵循其源仓库原有的开源协议与使用约定）：

1. **`1-通用/短句`**：[op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)（作者：歸藏 `op7418` 及社区贡献者，源自 [blader/humanizer](https://github.com/blader/humanizer) 与 [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop)，MIT License）
2. **`2-长文润色与评价`**：[larashero3-dotcom/lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone)（作者：`larashero3-dotcom`，遵循源仓库许可证与个人/非商业使用约定）
3. **`3-突破防御性写作`**：[Adkid-Zephyr/anti-defensive-writing-Skill](https://github.com/Adkid-Zephyr/anti-defensive-writing-Skill)（作者：`Adkid-Zephyr`，MIT License）
4. **`4-降低学术论文的AIGC率`**：[xiaofenggan01/aigc-reduce](https://github.com/xiaofenggan01/aigc-reduce)（作者：`xiaofenggan01`，MIT License）
5. **`5A-有脑子的自媒体创作`**：[lijigang/ljg-skills](https://github.com/lijigang/ljg-skills) 中的 `ljg-writes` / `ljg-structure` / `ljg-think`（作者：李继刚 `lijigang`，MIT License）
6. **`5B-短视频口播创作`**：[liuhaisi2026212-maker/taishang-laojun](https://github.com/liuhaisi2026212-maker/taishang-laojun)（作者：`liuhaisi2026212-maker`，遵循源仓库许可证约定）
7. **`6-小说写作`**：[zenstory-ai/oh-story](https://github.com/zenstory-ai/oh-story) 中的 `story-deslop`、`story-long-write`、`story-short-write`、`story-review`（作者：`zenstory-ai`，MIT License）
8. **`7-word排版`**：本仓库原创编写（基于 `python-docx` 与底层 OOXML 规范实现）。
