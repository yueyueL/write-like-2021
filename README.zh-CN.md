<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner.svg" alt="Write Like 2021：参照 AI 写作工具出现之前发表的真实论文来写学术英语。" width="860">
</picture>

[![license](https://img.shields.io/badge/license-MIT-c15f3c?style=flat-square&labelColor=3d3d3a)](LICENSE)
![version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FyueyueL%2Fwrite-like-2021%2Fmain%2F.claude-plugin%2Fplugin.json&query=%24.version&label=version&style=flat-square&color=c15f3c&labelColor=3d3d3a)
![reference sentences](https://img.shields.io/badge/reference_sentences-pre--2022_papers-c15f3c?style=flat-square&labelColor=3d3d3a)
![works with](https://img.shields.io/badge/works_with-Claude_·_Codex_·_Cursor_·_ChatGPT_·_Gemini-e8e6dc?style=flat-square&labelColor=3d3d3a)

[English](README.md) · **简体中文**

</div>

AI 写的稿子读起来都差不多，因为它总在用那几种句子结构。AI 写作工具出现之前的论文不是这样：那时还没有人用聊天机器人写论文。

Write Like 2021 是一个学术写作 agent skill，靠的就是那些论文。改写每一句之前，它先在自带的句库和网上，从 AI 写作工具出现之前发表的论文里找出 3 到 5 句承担相同功能的真实句子，再照着它们写。然后把这些参考句，连同 AI 爱用的词的朴素替换词（每个都附一句真实用例）一起给你，方便你用自己的话写出最终版本。所有数字、引用和论点保持原样，不编造任何内容。

## 你会得到什么

给它一句 AI 写的句子：

> In this paper, we leverage a novel framework to comprehensively evaluate the security of 1,200 open-source Android apps.

它会返回一个更朴素的句子，以及背后的依据：

> **Rewrite:** We evaluate the security of 1,200 open-source Android apps.
>
> **参考句**
> 1. "In this paper, we evaluate the security guarantees of INS-aided GPS tracking and navigation for road transportation systems." *IEEE S&P 2019, arXiv:1808.03515, CC0*
> 2. "This paper proposes MDroid+, a framework for effective mutation testing of Android apps." *ESEC/FSE 2017, arXiv:1707.09038, CC0*
> 3. "In this paper, we present Deemon, to the best of our knowledge the first automated security testing framework to discover CSRF vulnerabilities." *ACM CCS 2017, arXiv:1708.08786, CC0*
>
> **替换词**
> - *leverage*：*use*、*exploit*、*build on*
> - *novel*：*new*，或直接删掉，因为 "we propose" 已经表达了"新"
> - *comprehensively*：*fully*、*in detail*，或直接删掉

<sub>有删节。参考句是 `scripts/exemplars.py` 的真实输出。完整输出还会给出每个词在句库中有多常见，并为每个替换词附一句真实句子。</sub>

> [!IMPORTANT]
> **它不能让 AI 写的文字通过 GPTZero。** 我们公开做了 GPTZero 测试：凡是 LLM 写出或改写的文字，没有一篇被判为人类，无论改写来自本工具还是另外三个 humanizer skill。人写的草稿被判为人类，经过 proofread 模式修改后也一样。如果检测分数对你很重要，最终的句子必须由你自己写，参考句和替换词正是为此准备的。[查看结果](#测试方法与结果)

## 里面有什么

- **AI 写作工具出现之前发表的论文中的真实句子。** 当前版本收录约 10 万句 2020 年以前发表的论文中的句子，来自知名会议和期刊的摘要、引言、方法、结果、讨论，以及基金摘要；每句都标注了章节、功能（背景、研究空白、目标、方法、结果等）、长度和领域，并附出处。只收 CC0、CC BY 4.0 或美国公有领域的文本（[`references/exemplars.tsv.gz`](references/exemplars.tsv.gz)）。
- **每一句都有参考句。** 在 model 模式下，它为每一句检索句库（速度快，离线可用）和网络（2022 年以前发表的论文，任何章节，不只是摘要），保留最佳匹配句的句子框架，只换入你的信息，并列出 3 到 5 句参考句，每句附出处或链接。检查器防止抄袭：不保留参考句的主题词，也不连续照搬 6 个以上的词，除非那是至少出现在三篇论文里的常用框架（[`scripts/template_check.py`](scripts/template_check.py)）。
- **替换词。** AI 爱用的词和短语（*leverage*、*delve*、*seamlessly*、*alongside*、*plays a crucial role* 等），给出 AI 写作工具出现之前的论文实际使用的更朴素的词、各自有多常见，以及一句真实用例（[`references/word-choices.tsv`](references/word-choices.tsv)）。
- **学术短语词典。** 按章节和功能整理、经语料核对的学术句式（[`references/phrases.md`](references/phrases.md)），以及一份至少出现在三篇论文里的六词框架清单，所以普通的学术表达不会被当成抄袭。
- **24 种 AI 痕迹（24 tells）。** 来自科学写作研究、其他 humanizer skill，以及我们自己对 2020 年以前的论文与对应 AI 文本的比较：空洞的开头和研究空白句、句末的 -ing 分词尾巴、缺少冠词和被动语态、句子节奏单一、堆砌修饰语等。
- **为你自己写的稿子做 proofread。** 用最小的改动修正语法和用词，正确的句子一律不动。专为用第二语言写作的人设计。
- **不编造，不遗漏。** 数字、引用、交叉引用、术语和限定语都会锁定。缺少的事实写成 `[[ADD: ...]]`，扫描器会检查有没有被改动。
- **不耍花招。** 不加错别字、同形字、隐藏字符或生僻同义词。这些会损害论文，可能构成学术不端，而且检测器照样能识别。

每个版本的具体规模和数量见 [`CHANGELOG.md`](CHANGELOG.md)。

## 为什么是 2021 年

ChatGPT 于 2022 年 11 月 30 日发布。在那之前，作者不会用聊天机器人起草论文，所以测量科学论文中 AI 写作的研究都把 ChatGPT 之前的论文当作人类写作的基准。2021 年是它之前的最后一个完整年份，所以名字说的就是目标：像 2021 年那样写。

<p align="center">
  <img src="assets/chatgpt-release.png" alt="OpenAI 发布 ChatGPT 的公告页面（ChatGPT: Optimizing Language Models for Dialogue），日期为 2022 年 11 月 30 日" width="440">
  <br>
  <sub>OpenAI 发布 ChatGPT 的公告，日期为 2022 年 11 月 30 日（© OpenAI）。截图来自互联网档案馆 2022 年 12 月 2 日保存的页面：<a href="https://web.archive.org/web/20221202010338/https://openai.com/blog/chatgpt/">web.archive.org</a>。</sub>
</p>

当前版本中，联网搜索使用 2022 年以前发表的论文；本地句库使用 2020 年以前发表的论文，早于 GPT-3，多留了一段余量。那时的作者会用拼写检查、编辑润色和翻译工具，但不会用聊天机器人写作。名字说的是目标，不是时间范围：句库以后可以扩充，但只收 AI 写作工具出现之前的文字。

## 安装

**Claude Code**

```text
/plugin marketplace add yueyueL/write-like-2021
/plugin install write-like-2021@write-like-2021
```

或者作为个人 skill：

```bash
git clone https://github.com/yueyueL/write-like-2021 ~/.claude/skills/write-like-2021
```

**Codex、Cursor、Gemini CLI 等 agent**

```bash
npx skills add yueyueL/write-like-2021 --global --agent codex     # 或 --agent cursor、--agent '*'
```

**Claude.ai 和 Claude Desktop：** 从 [Releases](https://github.com/yueyueL/write-like-2021/releases) 下载 `write-like-2021-skill.zip`，打开代码执行功能后，在设置的 Skills 中上传。

**ChatGPT、Gemini 等聊天应用：** 新建对话，附上 `write-like-2021-skill.zip`，把 [`prompts/chatgpt-instructions.md`](prompts/chatgpt-instructions.md) 中的指令块作为第一条消息发送。如果对话能运行代码，它会使用同样的脚本。打开联网搜索，它能找到更多参考句。

## 使用

直接用自然语言提要求（用中文说也可以）：

```text
Rewrite this paragraph from real pre-2022 sentences. ChatGPT drafted it.      → model
Proofread my abstract. I wrote it myself; English is my second language.      → proofread
Coach me through the introduction. Here are my notes.                         → coach
Show me plainer words for this paragraph.                                     → 替换词
Check my abstract for AI tells before I submit.                               → check
```

| 模式 | 作用 |
|---|---|
| model | 参照 AI 写作工具出现之前发表的真实句子逐句改写 AI 草稿，并为每一句列出 3 到 5 句参考句和替换词。 |
| proofread | 用最小的改动修正你自己稿子里的错误，正确的句子、术语和论点都保留。 |
| coach | 给你论点清单、段落计划和参考句，再校对你写出来的句子。 |
| check | 列出 AI 痕迹、空洞句式和节奏问题，不改写。 |
| polish | 在原文上修改，保留结构。 |
| rebuild | 删掉空话，把一节内容缩成论点清单，再据此重写。 |
| interview | 最多问五个问题，收集只有你知道的事实。 |
| voice | 根据你自己的论文建立写作风格档案。 |

脚本只需要 Python 3：

```bash
python3 scripts/exemplars.py --section introduction --function gap --field security -n 5 "your sentence"   # 参考句
python3 scripts/exemplars.py --words draft.md              # 替换词及真实用例
python3 scripts/exemplars.py --online --field security -n 5 "your sentence"   # 更多参考句：网上 2022 年以前的论文
python3 scripts/scan.py draft.md                           # AI 痕迹、节奏、从句、痕迹指数
python3 scripts/scan.py rewrite.md --original draft.md     # 检查数字、引用和名称是否保留
python3 scripts/exemplars.py --check rewrite.md            # 检查是否照搬句库中 6 个以上的连续词
```

## 测试方法与结果

1.0.0 版的结果：共 418 次 GPTZero 扫描（Advanced Scan，2026 年 12 月）。所有输入、输出和扫描记录都在 [`eval/`](eval/)。

| 文本 | 扫描次数 | GPTZero 判定 |
|---|---|---|
| 2019 和 2020 年人写的 arXiv 摘要 | 32 | 全部为人类 |
| 植入了语法错误的人写草稿：原样、经 proofread 模式修改、经普通的"修正语法"请求修改 | 48 | 全部为人类 |
| 同样的草稿经普通的"润色"（polish）请求修改 | 30 | 28 次为混合 |
| AI 草稿，以及本工具（所有模式）和另外三个 humanizer skill 的改写 | 308 | 全部为 AI（其中一篇只是勉强：AI 56% 到 57%） |

- 对 AI 草稿的任何改写都没有改变判定。GPTZero 甚至有一个专门识别"AI 改写"的标签。之后在 ChatGPT 和 Claude 中抽测 model 模式，结果同样是 AI。
- 只要改动小，你自己写的文字就会被判为人类。"润色"会把人写的草稿推向"混合"，proofread 模式不会。
- 开发时用过的一个免费检测器把七篇改写中的六篇判为人类，GPTZero 对这六篇的判定全都相反。免费检测器的分数不能用来预测 GPTZero。

## 常见问题

**能过 GPTZero 吗？** AI 写的文字不能，见[测试方法与结果](#测试方法与结果)。请参照参考句和替换词，自己写出最终的句子。在我们的测试中，被判为人类的正是这样的文字。

**会把我的稿子发到网上吗？** 联网搜索只带上句子的功能和几个主题词，不会带上你的句子、数字、结果或未发表的名称。`--online` 最多发送八个已出现在已发表论文中的词，并显示发送了什么。要求离线模式时，只用句库。

**论文是我自己写的，用哪个模式？** proofread。它用最小的改动修正英语，并逐条列出改动。

**支持 LaTeX 吗？** 支持。只改正文，不动命令、公式、标签、引用和注释。

**句库覆盖哪些领域？** 以生物医学、NLP 与计算机视觉为主，其次是物理与社会科学、机器学习、系统、软件工程、安全和 HCI。当前版本中安全和 HCI 较少，欢迎提交开放许可论文的 PR。

## 负责任地使用

- 想法、数据和论点必须是你自己的。本工具改变的是表达方式，不是内容。
- 遵守投稿会议、期刊和资助机构的 AI 政策，按要求披露 AI 的使用。
- 检测器误判非英语母语者和正式文体的比例明显更高（Liang et al., 2023），所以单凭检测分数说明不了什么。

## 致谢

- [blader/humanizer](https://github.com/blader/humanizer)、[matsuikentaro1/humanizer_academic](https://github.com/matsuikentaro1/humanizer_academic) 和 [AIScientists-Dev/academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer)（均为 MIT 许可）提供了 AI 痕迹的写法、rebuild 流程，以及论点与证据对应的原则。三者都在同一套测试中接受了检验。
- AI 痕迹背后的研究见 [`references/sources.md`](references/sources.md)，包括 Kobak et al. 2025、Juzek and Ward 2025 和 Liang et al. 2024。
- 句库使用的开放许可文本来自 arXiv、ACL Anthology、PLOS、eLife、PubMed Central、Royal Society Open Science、New Journal of Physics、Physical Review X、PNAS、PACMPL、TACL 和 NSF 基金摘要。

## 参与贡献

请先阅读 [`AGENTS.md`](AGENTS.md)，提交 PR 前运行 `python3 scripts/validate.py`。新的 AI 痕迹需要有证据，新的示例不能编造事实。

## 许可证

代码和说明采用 MIT 许可。句库中的句子保留各自的原始许可（CC0、CC BY 4.0 或美国公有领域），每句都有记录。`assets/chatgpt-release.png` 截图归 OpenAI 所有，仅用于说明发布日期。
