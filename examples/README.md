# 样例（clone 下来就能构建）

`example_bank.md` 是 **3 道自拟题**（不是任何真实课程的题目），用来演示：

- 一题一张 `:::card`、每题单独一页；
- 卡片内的五个标签行：原题 / 题意 / 解析 / 公式 / 答案；
- 英文原题 + 中文解析 + 带框公式 + 符号解释；
- 文末 `## !索引` 索引页。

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