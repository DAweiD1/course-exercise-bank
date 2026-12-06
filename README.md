# course-exercise-bank

把课程材料（**课件 PDF 里的例题、习题集、作业、考题**）整理成「**一题一页**、可直接做题」的例题集：

- **每题一张卡片、单独占一页**，绝不把几道题堆在一页；
- 卡片里四件套：**英文原题**（逐字保留）+ **中文译文**（逐句对应，并与原题逐块对齐：原题几段几条、译文就几段几条，公式框与表格放在同一位置）
  + **零基础分步解析**（术语先解释、每个数字都算过；每条公式先摆公式表原式、再代数字）+ **答案**；
- 公式**只在解题处出现一次**：不设卡片末尾的「公式」区，一题只走一条解法路径；
- 解析按「**没学过这门课的人也读得懂**」来写：第一个术语先用人话解释，每个公式前先说清为什么用它，
  不用「显然」「易得」这类跳过步骤的词；
- 论文式排版：A4 单栏、宋体 + Times、全黑、公式 KaTeX 真排版并加细线框、单文件离线可用。

一句话：**把课件里散落在幻灯片中的例题，变成可以打印出来刷的题册。**

## 它解决什么问题

课件里的例题通常长这样：`• An example:` 后面跟着三四页 `Example (cont'd):`，公式是图片，
答案直接印在底下。想拿它练题，得自己抄题干、补解析、翻公式——一道题要来回翻五页。

这个 skill 把这件事流水线化：扫课件 → 归组题目 → 一题一卡写解析 → 构建成 A4 PDF，
并由构建器自动校验「**每道题恰好占一页**」。

## 安装

```bash
git clone https://github.com/DAweiD1/course-exercise-bank.git ~/.agents/skills/course-exercise-bank
# Claude Code 用户也可以软链一份
ln -s ~/.agents/skills/course-exercise-bank ~/.claude/skills/course-exercise-bank
```

依赖：

```bash
python3 -m pip install pymupdf playwright
python3 -m playwright install chromium      # 用本机 Chrome 打印 PDF
```

KaTeX 已随仓库附带（`scripts/vendor/katex/`，MIT），**不需要 LaTeX、不需要联网**。

## 快速开始（先跑通自带样例，30 秒）

```bash
SKILL=~/.agents/skills/course-exercise-bank
python3 $SKILL/scripts/build_cards.py $SKILL/examples/example_bank.md
```

得到 3 页 PDF：3 道自拟例题各占一页，逐页位图在 `examples/.build/example_bank/qa/`。

## 用法（四步）

```bash
# 1) 扫课件：逐页文字 + 逐页位图 + 例题组候选清单
python3 $SKILL/scripts/scan_examples.py 课件.pdf --out .build/scan

# 2) 建源文件骨架（一章/一份材料一个 md）
python3 $SKILL/scripts/new_bank.py --course "FIN 101" --course-zh 示例课程 \
    --lecture 2 --title 固定收益证券基础 --title-en "Basics of Fixed Income Securities" \
    --dir "题目汇总/01_课件例题"

# 3) 按 references/syntax.md 写卡片（原题 / 译文 / 题意 / 解析 / 答案；公式写在解析里）

# 4) 构建 + 自检（一题一页、公式溢出、超长卡片、公式与公式表一致性）
python3 $SKILL/scripts/build_cards.py "题目汇总/01_课件例题/L02_固定收益证券基础.md" \
    --check-formulas "公式表/L02_固定收益证券基础.md"
```

也可以直接对 AI 助手说：

> 把 `课件/02_xxx.pdf` 里的例题整理成一题一页的例题集，每题要有原题、解析和公式，公式跟我 `公式表/L02` 里的一致。

## 产物

```
题目汇总/01_课件例题/
├── L02_固定收益证券基础.md              ← 源文件（可改）
├── out/FIN101_L02_固定收益证券基础_例题集.pdf
└── .build/L02_固定收益证券基础/
    ├── preview.html                    ← 单文件离线，公式已排版
    └── qa/page-01.png …                ← 逐页位图，交付前人工复核
```

## 构建器会替你挡掉这些错

| 检查 | 挡掉什么 |
|---|---|
| 一题一页 | 两题挤在一页；某题超过一页导致后面全部错页 |
| 单题超长 | 卡片高度超过版心（约 257 mm）时报警，要求删句而不是缩字号 |
| 公式与公式表一致 | 卡片里手打的公式与 `公式表/L0X.md` 对不上（旧版「公式」区） |
| 步骤公式 | 写了「套 (2.3)」却没在解题处摆出公式框；卡片还留着已废弃的「公式」区 |
| 公式溢出 | 公式比版心宽、压到边距 |
| 公式渲染 | TeX 语法错、`$` 未闭合 |
| 页面尺寸 / 空白页 / 分页碎片 | A4 尺寸不对、整页空、公式被切在分页处 |

任一致命项失败 → 退出码 1，**不要交付**。

## 目录结构

```
course-exercise-bank/
├── SKILL.md                     # 给 AI 助手看的完整流程与写作硬规则
├── scripts/
│   ├── build_cards.py           # 构建器（主入口）
│   ├── scan_examples.py         # 课件扫描 + 例题归组
│   ├── new_bank.py              # 新建源文件骨架
│   ├── mdrender.py              # Markdown → HTML（卡片、标签行、索引表）
│   ├── katexkit.py              # 离线 KaTeX
│   └── vendor/katex/            # KaTeX 本体（MIT）
├── references/
│   ├── syntax.md                # 源文件语法
│   ├── authoring-guide.md       # 解析怎么写
│   ├── layout-spec.md           # 版式参数
│   └── qa-checklist.md          # 验收清单
└── examples/example_bank.md     # 3 道自拟题，clone 即能构建
```

## 三件套 skill 的关系

| skill | 组织单位 | 产物 | 用途 |
|---|---|---|---|
| **course-exercise-bank**（本仓库） | **一道题** | 一题一页的例题集 | **做题、对答案、刷题** |
| [lecture-kp-notes](https://github.com/DAweiD1/lecture-kp-notes) | 一个知识点 | 知识点总结 + 公式表 | 背诵、速查、拼 cheat sheet |
| [bilingual-slide-handout](https://github.com/DAweiD1/bilingual-slide-handout) | 一页幻灯片 | 中英对照精读讲义 | 逐页读懂原文 |

三者互补：讲义负责读懂，知识点总结负责背，本仓库负责练。

## 更新记录

- **v0.6**：译文必须与原题**逐块对齐**——原题一段译一段、N 条译 N 条、独立公式框/表格放在同一位置
  （公式 TeX 照抄原题）；构建器新增 `check_translation_parity` 自动检查，块结构不一致直接退出码 1。
- **v0.5**：卡片默认不写「题意」段、默认不出索引页；结构固定为原题 → 译文 → 解析 → 答案。
- **v0.4**：公式只在解题处出现（原式框 → 代入框），取消卡片末尾的「公式」区；
  一题只走一条解法路径；**不写「易错 / 常见错法」段**；
  构建器新增「套 (x.y) 步骤是否摆了公式框」检查。
- **v0.3**：解析必须标注 cheat sheet 公式编号（`套 (2.3)`）。
- **v0.2**：每题加中文译文，解析改为零基础写法。
- **v0.1**：初版。

## 关于课程材料与隐私

本仓库**只包含工具与自拟示例**，不包含任何真实课程的课件、习题、答案或成绩。
课程材料通常受版权保护，且作业里常有姓名与学号——这些都不该进公开仓库。
`SKILL.md` 第九节给出了发布前的脱敏检查命令。

## License

MIT