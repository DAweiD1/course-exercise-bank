#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""课件扫描：把 PDF 课件拆成「逐页文字 + 逐页位图 + 例题组候选清单」。

用法：
    python3 scan_examples.py 课件.pdf --out .build/scan
    python3 scan_examples.py 课件.pdf --out .build/scan --dpi 160 --pages 12-30

产物：
    <out>/source-text.md   逐页可提取文字（公式常被打散，只作线索，不要照抄）
    <out>/p01.png …        逐页位图（公式是图片时靠它看原文）
    <out>/examples.md      例题组候选清单：组号、页码区间、小节号、首行、待确认页
    <out>/manifest.json    页数、每页字数、图片路径、例题组

为什么要归组：课件里的例题常跨 2—4 页（「An example:」→「Example (cont'd):」），
一道题 = 一组连续页，不是一页。
为什么要位图：PPT 导出的公式多数是图片或矢量对象，文字层只有半截；写公式必须看位图。
"""
import argparse
import json
import pathlib
import re
import sys

# 例题标题行：允许前置项目符号，`An example:` / `Another example:` / `Example (cont'd):`
EXAMPLE_RE = re.compile(
    r"^[\s\u2022\u00b7\u25aa\u25ab\u25cf\u25cb\-\u2013>*]*"
    r"(?:(?:an|another)\s+)?example\b", re.I)
CONT_RE = re.compile(r"cont['\u2019\u2018]?d|continued", re.I)
# 小节标题行：「2.2.1.2  Semi-annual Compounding」
SECTION_RE = re.compile(r"^\s*(\d+(?:\.\d+){1,3})\s+\S")


def parse_pages(spec, n):
    if not spec:
        return list(range(1, n + 1))
    out = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return [p for p in out if 1 <= p <= n]


def example_lines(text):
    """返回该页所有「例题标题行」（原样，去掉行首符号）。"""
    hits = []
    for line in text.split("\n"):
        s = line.strip()
        if s and EXAMPLE_RE.match(s):
            hits.append(s)
    return hits


def section_of(text):
    for line in text.split("\n"):
        m = SECTION_RE.match(line)
        if m:
            return m.group(1), line.strip()[len(m.group(1)):].strip()
    return "", ""


def scan(pdf_path, out_dir, dpi=150, pages=None):
    try:
        import fitz
    except ImportError:
        raise SystemExit("需要 PyMuPDF：python3 -m pip install pymupdf")

    pdf = pathlib.Path(pdf_path).expanduser().resolve()
    out = pathlib.Path(out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(pdf)
    wanted = pages or list(range(1, len(doc) + 1))

    text_md, manifest_pages = ["# %s 逐页文字" % pdf.name, ""], []
    texts = {}
    for i, page in enumerate(doc, start=1):
        if i not in wanted:
            continue
        txt = page.get_text().strip()
        texts[i] = txt
        text_md.append("---\n\n## 第 %d 页（文字 %d 字）\n\n%s\n" % (i, len(txt), txt))
        pix = page.get_pixmap(dpi=dpi)
        img = out / ("p%02d.png" % i)
        pix.save(img)
        manifest_pages.append({"n": i, "chars": len(txt), "image": img.name,
                               "w": pix.width, "h": pix.height})

    # ---- 例题归组
    groups, suspects = [], []
    page_has_example = {}
    for i in sorted(texts):
        lines = example_lines(texts[i])
        sec_no, sec_title = section_of(texts[i])
        page_has_example[i] = bool(lines)
        if lines:
            head = lines[0]
            if CONT_RE.search(head) and groups:
                groups[-1]["pages"].append(i)
                groups[-1]["cont"].append(head)
            else:
                groups.append({"no": len(groups) + 1, "pages": [i], "section": sec_no,
                               "section_title": sec_title, "first": head,
                               "cont": [], "extra": lines[1:]})
        elif groups and i == groups[-1]["pages"][-1] + 1:
            # 紧跟上页、却没有例题标题：可能是没标 cont'd 的续页。
            # 判据：没有小节标题（纯续表/续图），或小节号与上一组相同（续页重复了同一节标题）。
            same_sec = sec_no and sec_no == groups[-1]["section"]
            no_sec = not sec_no
            if (no_sec or same_sec) and re.sub(r"\s", "", texts[i]):
                why = "续页重复了同一节标题" if same_sec else "紧接例题页但未标 cont'd"
                suspects.append({"page": i, "after_group": groups[-1]["no"],
                                 "reason": why + "，需看位图确认",
                                 "chars": len(re.sub(r"\s", "", texts[i])),
                                 "head": [l.strip() for l in texts[i].split("\n")
                                          if l.strip()][:2]})

    md = ["# %s 例题组候选清单" % pdf.name, "",
          "共 **%d** 组／**%d** 页有例题标题；位图见同目录 `pNN.png`。" % (
              len(groups), sum(len(g["pages"]) for g in groups)), "",
          "| 组 | 页码 | 小节 | 标题行 |",
          "| --- | --- | --- | --- |"]
    for g in groups:
        span = "p%s" % g["pages"][0] if len(g["pages"]) == 1 else \
            "p%s–p%s" % (g["pages"][0], g["pages"][-1])
        md.append("| %d | %s | %s | %s |" % (
            g["no"], span, g["section"] or "—",
            g["first"].replace("|", " ").strip("*•· ") or "—"))
    if suspects:
        md += ["", "## 待人工确认：可能是没标 cont'd 的续页", "",
               "| 页 | 组 | 开头两行 |", "| --- | --- | --- |"]
        for s in suspects:
            md.append("| p%d | %d | %s |" % (
                s["page"], s["after_group"],
                " / ".join(x.replace("|", " ") for x in s["head"])[:90]))
    md += ["", "> 清单是**线索**，不是结论：每道题的题干、公式、图形都要打开对应 `pNN.png` 看位图确认。", ""]

    (out / "source-text.md").write_text("\n".join(text_md), encoding="utf-8")
    (out / "examples.md").write_text("\n".join(md), encoding="utf-8")
    (out / "manifest.json").write_text(json.dumps(
        {"pdf": str(pdf), "pages": manifest_pages, "groups": groups,
         "suspects": suspects}, ensure_ascii=False, indent=2), encoding="utf-8")

    print("· 课件    %s（%d 页）" % (pdf, len(doc)))
    print("· 文字    %s" % (out / "source-text.md"))
    print("· 位图    %s/p01.png …（%d dpi）" % (out, dpi))
    print("· 例题    %d 组候选；待确认 %d 页 → %s"
          % (len(groups), len(suspects), out / "examples.md"))
    for g in groups:
        print("   组 %d  p%s  %s  %s" % (
            g["no"], ",".join(str(x) for x in g["pages"]),
            g["section"] or "—", g["first"][:52]))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="课件 PDF → 逐页文字 + 位图 + 例题组清单")
    ap.add_argument("pdf")
    ap.add_argument("--out", default=".build/scan")
    ap.add_argument("--dpi", type=int, default=150, help="位图分辨率（默认 150）")
    ap.add_argument("--pages", help="只处理部分页，如 12-30 或 3,7,9")
    args = ap.parse_args()
    sys.exit(scan(args.pdf, args.out, args.dpi,
                  parse_pages(args.pages, 10 ** 6) if args.pages else None))