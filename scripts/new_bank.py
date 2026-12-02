#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新建一份例题集源文件骨架（frontmatter + 一张空卡片 + 索引页）。

用法：
    python3 new_bank.py --course "FIN 101" --course-zh 示例课程 \
        --lecture 2 --title 固定收益证券基础 \
        --title-en "Basics of Fixed Income Securities" \
        --dir 题目汇总/01_课件例题

生成：<dir>/L02_固定收益证券基础_例题集.md（已存在则不加 --force 不覆盖）
"""
import argparse
import datetime
import pathlib
import sys

SKELETON = """---
course: {course}
course_zh: {course_zh}
lecture: {lecture}
title: {title}
title_en: {title_en}
doc_tag: {doc_tag}
date: {date}
source_note: {source_note}
---

:::card 例 {lecture}-1 · （一句话概括这题在算什么）

课件 {section_placeholder}　·　公式表 {sheet}

**原题**

（英文原题逐字抄；公式用 $…$ 重打，不要照抄文字层）

**题意**

（中文两三句：已知什么、求什么、口径是什么）

**解析**

（分步骤写，每步一句「为什么这样做」；数字写出中间量）

**公式**

$$ Z(t,T)=\\left[1+\\frac{{r_{{n}}(t,T)}}{{n}}\\right]^{{-n(T-t)}} $$

$n$ 一年复利次数；$r_{{n}}(t,T)$ 年化**报价**利率（不是每期利率）。

**答案**

（最终数字 + 口径，例如「$r_{{2}}=4.43\\%$，半年复利年化」）

:::

:::pagebreak
## 索引

| 题号 | 课件页 | 小节 | 主题 | 考查点 | 公式表 |
| --- | --- | --- | --- | --- | --- |
| 例 {lecture}-1 | p? | ? | （主题） | （考查点） | {sheet} |
"""


def main():
    ap = argparse.ArgumentParser(description="新建例题集源文件骨架")
    ap.add_argument("--course", default="FIN 101", help="课程号，进页眉与文件名")
    ap.add_argument("--course-zh", default="示例课程", help="课程中文名，进页眉")
    ap.add_argument("--lecture", default="1", help="讲次/章号（整数）")
    ap.add_argument("--title", required=True, help="本章中文名")
    ap.add_argument("--title-en", default="", help="本章英文名")
    ap.add_argument("--doc-tag", default="例题集", help="文档类型（默认「例题集」）")
    ap.add_argument("--source-note", default="", help="frontmatter 的 source_note")
    ap.add_argument("--sheet", default="", help="公式表出处文字，如「L02 §利率与复利频率」")
    ap.add_argument("--dir", default=".", help="输出目录")
    ap.add_argument("--force", action="store_true", help="文件已存在也覆盖")
    args = ap.parse_args()

    lecture = args.lecture.strip()
    tag = ("L%02d" % int(lecture)) if lecture.isdigit() else ""
    name = "_".join(x for x in (tag, args.title, args.doc_tag) if x) + ".md"
    out_dir = pathlib.Path(args.dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / name
    if path.exists() and not args.force:
        raise SystemExit("已存在：%s（要覆盖加 --force）" % path)

    path.write_text(SKELETON.format(
        course=args.course, course_zh=args.course_zh, lecture=lecture,
        title=args.title, title_en=args.title_en, doc_tag=args.doc_tag,
        date=datetime.date.today().isoformat(),
        source_note=args.source_note or ("依据第 %s 章课件整理" % lecture if lecture.isdigit() else ""),
        section_placeholder="?", sheet=args.sheet or "（填公式表出处）",
    ), encoding="utf-8")
    print("· 源文件  %s" % path)
    print("  下一步：按 references/syntax.md 写卡片，再跑")
    print("  python3 build_cards.py %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())