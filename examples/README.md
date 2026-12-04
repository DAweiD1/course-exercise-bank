# 样例（clone 下来就能构建）

`example_bank.md` 是 **3 道自拟题**（不是任何真实课程的题目），用来演示：

- 一题一张 `:::card`、每题单独一页；
- 卡片内的标签行：原题 / 译文 / 题意 / 解析 / 答案（v0.4 起没有「公式」区）；
- 每个 `套 (2.x)` 步骤都先摆公式表原式、再代数字（原式框 → 代入框）；
- 一题只走一条解法路径；文末 `## !索引` 索引页。

课程号用占位的 `FIN 101` / `示例课程`。

## 跑起来

```bash
python3 scripts/build_cards.py examples/example_bank.md
```

产物：

```
examples/out/FIN101_L02_现值、自助法与久期_例题集.pdf     # 4 页：3 题 + 索引
examples/.build/example_bank/preview.html                 # 单文件离线 HTML
examples/.build/example_bank/qa/page-01.png …             # 逐页位图
examples/.build/example_bank/qa/report.json               # 自检结果
```

期望输出最后一行是 `✓ 自检通过：一题一页、公式已排版`。

## 想验证自检真的会拦错

把 `example_bank.md` 复制一份，在任意一张卡片里粘 40 行重复句子，再构建一次，
应当看到：

```
✗「例 2-1 …」超过一页（约 XXX mm，可用 257 mm）：先删冗余句，不要缩字号
✗ 页数对不上：… 多出来通常是某题超过了一页
```

且退出码为 1（`echo $?` 应为 `1`）。

## 关于公式编号 `(2.1)`

样例用 `套 (2.1)`、`套 (2.3)` 这类编号演示写法，编号本身是虚构的（样例没有配公式表）。
真实使用时换成你公式表 PDF 上印的编号，再用构建器查「编号是否真实存在」：

```bash
python3 scripts/build_cards.py 你的例题集.md --check-formulas 公式表/L02_xxx.md
```

v0.4 的公式摆在解析里（框内还带代入数字），所以**原式是否与公式表逐字一致要靠照抄**，
构建器只自动校验：① 引用的编号在公式表里存在；② 每个「套 (x.y)」步骤后面真的跟着公式框。
