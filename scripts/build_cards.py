#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""例题集构建器：Markdown 源文件 → 单文件 HTML → A4 PDF，一题一页 + 自检。

用法：
    python3 build_cards.py 源文件.md                      # 出 PDF（默认与源文件同目录的 out/）
    python3 build_cards.py 源文件.md --html-only          # 只出 HTML（调试版式）
    python3 build_cards.py 源文件.md --out 指定.pdf
    python3 build_cards.py 源文件.md --check-formulas 公式表/L02.md
    python3 build_cards.py 源文件.md --open               # 构建完打开 PDF

产物：
    <out>                    最终 PDF
    <build>/preview.html     构建用 HTML（内嵌 KaTeX，离线可用）
    <build>/qa/page-XX.png   逐页位图（人工复核）
    <build>/qa/report.json   自检结果

版式：每道题一张卡片（:::card），**除第一题外，每张卡片从新页开始**。
自检项：公式渲染错误、公式/表格横向溢出、页面尺寸、空白页、未闭合的 $、
未定义的公式引用、**一题一页**（每题恰好占一页、顺序正确）、单题超长、公式与公式表不一致、
**译文与原题逐块对齐**（段→段、条目→条目、公式框→公式框、表格→表格）。
任一致命项失败 → 退出码 1（此时不要交付）。
"""
import argparse
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import katexkit  # noqa: E402
import mdrender  # noqa: E402

A4_W_MM, A4_H_MM = 210.0, 297.0
# 例题集只有一档版式：一题一页，题目之间不共享页面
MARGINS = {"cards": {"top": 18.0, "bottom": 14.0, "left": 21.0, "right": 21.0}}
DENSITY = "cards"
CARD_MARGIN_MM = 8.0          # 卡片上下外边距合计，估算「一页装不装得下」时预留

# ------------------------------------------------------------------ 版式 CSS
CSS_TEMPLATE = r"""
@page { size: A4; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body {
  width: CONTENT_W_MMmm; margin: 0 auto; padding: 0;
  font-family: "Times New Roman", "Songti SC", "SimSun", serif;
  font-size: 10pt; line-height: 1.62; color: #000; background: #fff;
  text-align: left;
  -webkit-font-smoothing: antialiased;
}
p { margin: 0 0 1.6mm; text-indent: 2em; orphans: 2; widows: 2; }
strong { font-weight: 700; }
em { font-style: italic; }
code { font-family: "SF Mono", Menlo, monospace; font-size: 0.9em; }
sup, sub { line-height: 0; }

/* ---------------- 篇首（首页，与第一题同页） ---------------- */
.doc-head { text-align: center; border-bottom: 0.45pt solid #000;
            padding-bottom: 3.4mm; margin: 0 0 4.6mm; }
.doc-course { display: none; }        /* 课程名已在页眉，标题块里不再重复 */
.doc-title { font-size: 15pt; font-weight: 700; line-height: 1.4;
             margin: 0 0 1.2mm; letter-spacing: 0.02em; }
.doc-subtitle { font-size: 9.4pt; font-style: italic; margin-bottom: 1.6mm; }
.doc-meta { font-size: 8.4pt; color: #333; letter-spacing: 0.02em; }

/* ---------------- 标题（索引页用） ---------------- */
h2 { font-size: 12.5pt; font-weight: 700; line-height: 1.5;
     margin: 6mm 0 2.2mm; break-after: avoid; page-break-after: avoid; }
h2 .no { margin-right: 0.55em; }
h2.pb { break-before: page; page-break-before: always; margin-top: 0; }
h2.plain { font-size: 12.5pt; margin-top: 0; }

/* ---------------- 公式 ---------------- */
.eq { display: inline-block; width: 100%; position: relative; padding-right: 0;
      margin: 1.8mm 0 0.9mm; break-inside: avoid; page-break-inside: avoid; }
.eq-body { text-align: center; break-inside: avoid; page-break-inside: avoid; }
.eq-no { position: absolute; right: 0; top: 50%; transform: translateY(-50%);
         font-size: 9.5pt; white-space: nowrap; }
.eq-plain { padding-right: 0; }
.eq-wrap { break-inside: avoid; page-break-inside: avoid; text-align: center; }
.eq-cap { font-size: 8.6pt; line-height: 1.45; color: #222; text-align: center;
          margin: 0 0 2.4mm; text-indent: 0; }
.math-display { font-size: 1.0em; }
.eqref { white-space: nowrap; }

/* 公式框：只框公式本体（KaTeX 盒）——做题时要找的是「用哪条公式」，框住才好扫读 */
.eq-body .katex-display { display: inline-block; margin: 0;
                          border: 0.55pt solid #4d4d4d; background: #fff;
                          padding: 1.0mm 2.4mm 1.0mm; }

/* ---------------- 表格（booktabs 风格） ---------------- */
table.tbl { border-collapse: collapse; margin: 1.6mm auto 3.4mm; font-size: 9pt;
            line-height: 1.5; border-top: 0.9pt solid #000; border-bottom: 0.9pt solid #000;
            break-inside: avoid; page-break-inside: avoid; }
table.tbl th { font-weight: 700; padding: 1.2mm 2.8mm; border-bottom: 0.45pt solid #000;
               text-align: left; }
table.tbl td { padding: 1.2mm 2.8mm; vertical-align: top; }
table.tbl tr:last-child td { border-bottom: none; }
table.tbl-sym td:first-child, table.tbl-sym th:first-child { white-space: nowrap; padding-right: 4mm; }
table.tbl.tbl-break { break-inside: auto; page-break-inside: auto; }
table.tbl thead { display: table-header-group; }

/* ---------------- 列表 ---------------- */
ul, ol { margin: 0.9mm 0 1.6mm; padding-left: 2.2em; }
li { margin: 0 0 0.7mm; orphans: 2; widows: 2; }

/* ---------------- 例题卡片：一题一页 ---------------- */
.box { margin: CARD_MARGINmm 0 0 0; padding: 0 0 0 4mm;
       border-left: 0.9pt solid #000; font-size: 9.6pt; line-height: 1.6; }
/* 除第一题外，每题都从新页开始（首页标题块与第一题共页，不浪费一页） */
body > .box + .box { break-before: page; page-break-before: always; }
.box-h { font-weight: 700; font-size: 11.6pt; line-height: 1.45; text-indent: 0;
         margin: 0 0 1.6mm; padding-bottom: 0.8mm; border-bottom: 0.4pt solid #000;
         break-after: avoid; page-break-after: avoid; }
.box p { text-indent: 2em; margin-bottom: 1.2mm; }
/* 卡片第一行是出处（「课件 p13 · 2.2 … · 公式表 L02 §…」），排成小字、不缩进 */
.box-b > p:first-child:not(.lbl) { text-indent: 0; font-size: 8.8pt; color: #333;
                                   line-height: 1.45; margin-bottom: 1.8mm; }
.box .eq { margin: 1.4mm 0 0.6mm; }
.box table.tbl { font-size: 8.8pt; margin: 1mm auto 1.8mm; }

/* 标签行：**原题** / **题意** / **解析** / **公式** / **答案** */
p.lbl { text-indent: 0; font-weight: 700; font-size: 9.3pt; letter-spacing: 0.08em;
        margin: 2.6mm 0 0.7mm; break-after: avoid; page-break-after: avoid; }
p.legend { font-size: 8.7pt; color: #222; text-indent: 0; margin: 0.2mm 0 1.4mm;
           break-before: avoid; page-break-before: avoid; }
"""


def css_for():
    margins = MARGINS[DENSITY]
    content_w = A4_W_MM - margins["left"] - margins["right"]
    return CSS_TEMPLATE.replace("CONTENT_W_MM", f"{content_w:.0f}").replace(
        "CARD_MARGIN", f"{CARD_MARGIN_MM / 2:.1f}")


HEADER_TMPL = """<div style="width:100%;font-family:'Songti SC','Times New Roman',serif;
font-size:8pt;color:#000;padding:0 {pad}mm;display:flex;justify-content:space-between;">
<span>{left}</span><span>{right}</span></div>"""

FOOTER_TMPL = """<div style="width:100%;font-family:'Songti SC','Times New Roman',serif;
font-size:8.5pt;color:#000;text-align:center;">
第 <span class="pageNumber"></span> 页 / 共 <span class="totalPages"></span> 页</div>"""

FIT_JS = r"""
() => {
  // 公式比版心宽时按比例缩字号。注意公式框有固定的 padding/border，
  // 缩字号不会缩它们，所以必须用「内容宽度」而不是元素总宽来算比例。
  const out = [];
  document.querySelectorAll('.eq-body, .fq-body').forEach((body) => {
    const kd = body.querySelector('.katex-display');
    if (!kd) return;
    const cs = getComputedStyle(kd);
    const pad = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight)
              + parseFloat(cs.borderLeftWidth) + parseFloat(cs.borderRightWidth);
    const avail = body.getBoundingClientRect().width - 1.0;   // 留 1px 余量
    const w = kd.getBoundingClientRect().width;
    if (w <= avail + 0.5) return;
    const contentAvail = Math.max(20, avail - pad);
    const contentW = Math.max(1, w - pad);
    const scale = Math.max(0.72, contentAvail / contentW);
    kd.style.fontSize = (scale * 100) + '%';
    out.push({ eq: 'formula', avail: Math.round(avail * 10) / 10,
               width: Math.round(w * 10) / 10, scale: Math.round(scale * 100) });
  });
  return out;
}
"""

MEASURE_JS = r"""
() => {
  const MM = 25.4 / 96;
  const body = document.body;
  const bodyW = body.getBoundingClientRect().width;
  const res = { bodyW: Math.round(bodyW * MM * 10) / 10, overflows: [], math: 0,
                mathErrors: 0, headings: { h2: 0, h3: 0 }, tables: 0, eqs: 0, cards: [] };
  res.math = document.querySelectorAll('.math[data-tex]').length;
  res.mathErrors = document.querySelectorAll('[data-rendered="error"], .katex-error').length;
  res.headings.h2 = document.querySelectorAll('h2').length;
  res.headings.h3 = document.querySelectorAll('h3').length;
  res.tables = document.querySelectorAll('table.tbl').length;
  res.eqs = document.querySelectorAll('.eq').length;

  // 每张卡片的高度：用来判断「一题有没有超过一页」
  document.querySelectorAll('body > .box').forEach((box, i) => {
    const r = box.getBoundingClientRect();
    res.cards.push({ i: i + 1,
                     h: Math.round(r.height * MM * 10) / 10,
                     title: (box.querySelector('.box-h') || {}).textContent || '' });
  });
  // 首页标题块高度：第一张卡片与它同页，可用高度要扣掉
  const dh = document.querySelector('.doc-head');
  res.headH = Math.round(((dh ? dh.getBoundingClientRect().height : 0)) * MM * 10) / 10;

  // 公式是否超出自己的公式栏
  document.querySelectorAll('.eq-body').forEach((b) => {
    const kd = b.querySelector('.katex-display');
    if (!kd) return;
    const bw = b.getBoundingClientRect().width;
    const kw = kd.getBoundingClientRect().width;
    if (kw - bw > 1.2) {
      res.overflows.push({ what: '公式压边', px: Math.round(kw - bw), mm: 0 });
    }
  });

  const right = body.getBoundingClientRect().right;
  const label = (el) => {
    if (el.tagName === 'TABLE') return '表格';
    const box = el.closest('.box');
    if (box) return '卡片「' + ((box.querySelector('.box-h') || {}).textContent || '').slice(0, 20) + '」';
    if (el.tagName === 'IMG') return '图片';
    return el.tagName.toLowerCase() + '「' + (el.innerText || '').slice(0, 16) + '」';
  };
  const seen = new Set();
  body.querySelectorAll('*').forEach((el) => {
    if (el.closest('.katex') || el.closest('[aria-hidden="true"]')) return;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden') return;
    const r = el.getBoundingClientRect();
    if (r.width === 0) return;
    const over = r.right - right;
    if (over > 1.2) {
      let node = el;
      while (node.parentElement && node.parentElement !== body) {
        const pr = node.parentElement.getBoundingClientRect();
        if (pr.right - right > 1.2) node = node.parentElement; else break;
      }
      if (seen.has(node)) return;
      seen.add(node);
      res.overflows.push({ what: label(node), px: Math.round(over * 10) / 10,
                           mm: Math.round(over * MM * 10) / 10 });
    }
  });
  res.docHeightMM = Math.round(body.getBoundingClientRect().height * MM);
  return res;
}
"""


# ------------------------------------------------------------------ 公式一致性
def norm_tex(tex):
    """公式比对用的归一化：去空白、统一分式写法、去掉排版修饰。"""
    s = tex or ""
    for a, b in (("\\dfrac", "\\frac"), ("\\tfrac", "\\frac"), ("\\left", ""),
                 ("\\right", ""), ("\\,", ""), ("\\;", ""), ("\\!", ""),
                 ("\\ ", ""), ("\\displaystyle", ""), ("~", "")):
        s = s.replace(a, b)
    s = re.sub(r"\s+", "", s)
    return s.rstrip(".,;:")


def collect_formula_sheet(path):
    """读公式表 md，返回归一化后的公式集合。"""
    text = pathlib.Path(path).expanduser().read_text(encoding="utf-8")
    _meta, body = mdrender.split_frontmatter(text)
    out = set()

    def walk(bs):
        for b in bs:
            if b["k"] == "eq":
                out.add(norm_tex(b["tex"]))
            elif b["k"] == "box":
                walk(b["blocks"])

    walk(mdrender.parse_blocks(body.split("\n")))
    return out


def numbered_formulas(path):
    """公式表按出现顺序编号，返回 [(编号字符串, 归一化 TeX), …]。

    编号规则与 lecture-kp-notes 的构建器一致：只有带说明（或 id）的公式才编号，
    章号取自公式表 frontmatter 的 lecture，例如 lecture: 2 → `(2.1)`、`(2.2)`……
    """
    text = pathlib.Path(path).expanduser().read_text(encoding="utf-8")
    meta, body = mdrender.split_frontmatter(text)
    chapter = ((meta.get("lecture") or "").strip())
    chapter = chapter if re.fullmatch(r"\d+", chapter) else ""
    out, k = [], 0
    for b in mdrender.parse_blocks(body.split("\n")):
        if b["k"] == "eq" and (b.get("cap") or b.get("id")):
            k += 1
            num = ("(%s.%d)" % (chapter, k)) if chapter else ("(%d)" % k)
            out.append((num, norm_tex(b["tex"])))
    return out


CITE_RE = re.compile(r"\((\d+\.\d+)\)")


def card_texts(blocks):
    """每张卡片的全部文字：[(标题, 拼起来的正文文本), …]，用于找「套 (2.N)」引用。"""
    out = []
    for b in blocks:
        if b["k"] != "box" or b["type"] != "card":
            continue
        buf = [b["title"] or ""]

        def walk(bs):
            for x in bs:
                if x["k"] in ("p", "h2", "h3"):
                    buf.append(x.get("text") or "")
                elif x["k"] in ("ul", "ol"):
                    buf.extend(x.get("items") or [])
                elif x["k"] == "table":
                    for row in x["rows"]:
                        buf.extend(row)
                elif x["k"] == "eq":
                    buf.append(x.get("cap") or "")
                elif x["k"] == "box":
                    buf.append(x.get("title") or "")
                    walk(x["blocks"])

        walk(b["blocks"])
        out.append((b["title"] or "", " ".join(buf)))
    return out


def sheet_chapter(path):
    """公式表 frontmatter 里的章号（字符串），没有就返回空串。"""
    text = pathlib.Path(path).expanduser().read_text(encoding="utf-8")
    meta, _body = mdrender.split_frontmatter(text)
    ch = ((meta.get("lecture") or "").strip())
    return ch if re.fullmatch(r"\d+", ch) else ""


def check_cheatsheet_refs(blocks, sheet_path):
    """校验「卡片里引用的公式编号」与「公式表实际编号」对得上。

    规则：有公式表的科目，解析里每用一条公式都要标 `(章.序号)`。
    编号正则按公式表的章号限定（章号 2 时只认 `(2.N)`），
    免得把 $r_{2}(0.5)$ 这类普通括号数字误当成公式编号。
    返回 (问题列表, 公式表条数/编号条数)。只报警告，不阻断。
    """
    numbered = numbered_formulas(sheet_path)
    if not numbered:
        return [], 0, 0
    valid = {num for num, _ in numbered}
    by_tex = [(num, tex) for num, tex in numbered]
    chapter = sheet_chapter(sheet_path)
    cite_re = (re.compile(r"\(%s\.(\d+)\)" % chapter) if chapter else CITE_RE)
    problems = []

    cards = {t: txt for t, txt in card_texts(blocks)}

    for title, tex in card_formulas(blocks):
        text = cards.get(title, "")
        cited = set("(" + (chapter + "." if chapter else "") + m + ")" for m in cite_re.findall(text))
        bad = cited - valid
        if bad:
            problems.append("「%s」引用了公式表里不存在的编号：%s" % (title, "、".join(sorted(bad))))
        nums = set()
        for seg in formula_segments(tex) or [norm_tex(tex)]:
            for num, stex in by_tex:
                if seg in stex:
                    nums.add(num)
        if nums and not (nums & cited):
            problems.append("「%s」的公式对应公式表 %s，但卡片里没标这个编号"
                            % (title, "、".join(sorted(nums))))
    return problems, len(collect_formula_sheet(sheet_path)), len(numbered)


def formula_segments(tex):
    """把一条公式按 `\\qquad` 拆成若干段。

    卡片常引用公式表里「两式并列」条目的一半（只留反解式），或把两条公式并排写成一条；
    只要每一段都能在公式表里找到出处，就算与 cheat sheet 一致。
    """
    out = []
    for part in re.split(r",?\s*\\qquad\s*", tex or ""):
        seg = norm_tex(part)
        if len(seg) >= 8:                 # 太短的碎片不参与比对，免得空过
            out.append(seg)
    return out


def check_formula_consistency(blocks, sheet_path):
    """返回不一致清单：[(卡片标题, 片段), …]。片段是公式里找不到出处的部分。"""
    sheet = collect_formula_sheet(sheet_path)
    bad = []
    for title, tex in card_formulas(blocks):
        for seg in formula_segments(tex) or [norm_tex(tex)]:
            if not any(seg in s for s in sheet):
                bad.append((title, seg))
    return bad, len(sheet), len(card_formulas(blocks))


def card_formulas(blocks):
    """取每张卡片里「**公式**」标签之后的公式：[(卡片标题, tex), …]。"""
    out = []
    for b in blocks:
        if b["k"] != "box" or b["type"] != "card":
            continue
        title = b["title"] or "(未命名)"
        in_formula = False
        for inner in b["blocks"]:
            if inner["k"] == "p":
                if mdrender.LABEL_RE.match(inner["text"]):
                    in_formula = inner["text"].strip("*").strip() == "公式"
            elif inner["k"] == "eq" and in_formula:
                out.append((title, inner["tex"]))
    return out


# ------------------------------------------------------------------ 卡片清单
def card_titles(blocks):
    return [b["title"] for b in blocks if b["k"] == "box" and b["type"] == "card"]


def token_of(title):
    """从题号标题里取一个页面比对用的短标记：去空白后的前 10 个字符。"""
    return re.sub(r"\s+", "", title)[:10]


# --------------------------------------------------- v0.4 步骤公式检查
STEP_RE = re.compile(r"\*\*(?:\([a-z0-9]+\)\s*)?套\s*\(\d+\.\d+\)")


def check_step_blocks(blocks):
    """v0.4 约定：每个「套 (2.x)」步骤后面必须紧跟一个独立公式框（公式表原式）。

    只查「公式有没有摆出来」；原式与公式表是否逐字一致仍需人工保证——解题处的框
    通常还带着代入数字，没法整体拿去和公式表比对。
    顺带提示 v0.4 起废弃的「公式」区（公式只写在解题处）。
    """
    out = []
    for b in blocks:
        if b["k"] != "box" or b["type"] != "card":
            continue
        title = b["title"] or "(未命名)"
        inner = b["blocks"]
        old_formula_section = False
        for i, x in enumerate(inner):
            if x["k"] == "p" and mdrender.LABEL_RE.match(x["text"] or ""):
                if (x["text"] or "").strip("*").strip() == "公式":
                    old_formula_section = True
            if x["k"] == "p" and STEP_RE.search(x["text"] or ""):
                nxt = inner[i + 1] if i + 1 < len(inner) else None
                if not nxt or nxt["k"] != "eq":
                    out.append("「%s」的「套 (x.y)」步骤后面没有独立公式框："
                               "先把公式表原式（纯符号）放进 $$ … $$，再代数字" % title)
        if old_formula_section:
            out.append("「%s」还有「公式」区：v0.4 起公式只写在解题处，删掉这一段" % title)
    return out


# ------------------------------------------------------ 译文块结构（v0.6）
NOTE_PARA_RE = re.compile(r"^（原文")
# 只有这几个标签行才算「段落开关」；解析里偶尔出现的加粗小标题（**第一步：…**）不算
CARD_LABELS = {"原题", "译文", "解析", "答案", "题意", "公式"}


def _split_label_sections(card_blocks):
    """把一张卡片按标签行（**原题** / **译文** / …）切成若干段，返回 {标签: [块]}。

    第一个标签行之前的内容（出处小字）不算任何一段。
    """
    sections = {}
    cur = None
    for b in card_blocks:
        if b["k"] == "p" and mdrender.LABEL_RE.match((b["text"] or "").strip()):
            name = (b["text"] or "").strip().strip("*").strip()
            if name in CARD_LABELS:
                cur = name
                sections.setdefault(cur, [])
                continue
        if cur is not None:
            sections[cur].append(b)
    return sections


def _block_shape(sec):
    """一段正文的块序列：段 / 公式框 / N 条 / 表M行。

    「（原文…）」开头的独立段落是写给译者的排版、笔误校注，原题里有就够了，
    译文不必复制一遍，所以两侧都不计数。
    """
    shape = []
    for b in sec:
        k = b["k"]
        if k == "p":
            if NOTE_PARA_RE.match((b["text"] or "").strip()):
                continue
            shape.append("段")
        elif k == "eq":
            shape.append("公式框")
        elif k in ("ul", "ol"):
            shape.append("%d 条" % len(b.get("items") or []))
        elif k == "table":
            shape.append("表%d行" % len(b.get("rows") or []))
    return shape


def check_translation_parity(blocks):
    """v0.6 硬规则：译文必须与原题**逐块对齐**。

    构建器把同一段落里的连续几行连成一段（源文件里的软换行会被吞掉），所以
    「原题一句话一行 / 一个项目符号一条」的结构，译文必须原样保留：

        原题：段 → 3 条 → 公式框 → 段
        译文：段 → 3 条 → 公式框 → 段

    否则读者看到的译文就是一整坨文字，和原文对不上。这里逐块比对，报出不一致的卡片。
    """
    out = []
    for b in blocks:
        if b["k"] != "box" or b.get("type") != "card":
            continue
        title = b.get("title") or "(未命名)"
        secs = _split_label_sections(b["blocks"])
        q, a = secs.get("原题"), secs.get("译文")
        if q is None:
            out.append("「%s」没有「**原题**」段" % title)
            continue
        if a is None:
            out.append("「%s」没有「**译文**」段" % title)
            continue
        sq, sa = _block_shape(q), _block_shape(a)
        if sq != sa:
            out.append("「%s」译文与原题块结构不一致：原题 %s ／ 译文 %s"
                       % (title,
                          " → ".join(sq) or "（空）",
                          " → ".join(sa) or "（空）"))
    return out


# ------------------------------------------------------------------ 构建
def build(src_path, out_path=None, out_dir=None, html_only=False, open_pdf=False,
          keep_qa=True, formula_sheet=None):
    src = pathlib.Path(src_path).expanduser().resolve()
    text = src.read_text(encoding="utf-8")
    meta, body = mdrender.split_frontmatter(text)
    blocks = mdrender.parse_blocks(body.split("\n"))
    if not blocks:
        raise SystemExit("源文件没有正文：%s" % src)

    titles = card_titles(blocks)
    if not titles:
        raise SystemExit("源文件里没有 :::card 卡片，例题集至少要有一道题")

    errors = []
    warnings = mdrender.lint(blocks)
    warnings += check_step_blocks(blocks)
    parity = check_translation_parity(blocks)

    # 卡片标题不要写公式：标题会被拿去和 PDF 文字比对，公式会把文字层打散
    for t in titles:
        if "$" in t:
            warnings.append("卡片标题里有公式（%s）：标题只写文字，公式放进正文" % t)

    if formula_sheet:
        bad, n_sheet, n_card = check_formula_consistency(blocks, formula_sheet)
        for title, seg in bad:
            warnings.append("公式与公式表不一致：「%s」的这段公式在 %s 里找不到出处：%s"
                            % (title, pathlib.Path(formula_sheet).name, seg[:70]))
        ref_problems, _n_all, n_numbered = check_cheatsheet_refs(blocks, formula_sheet)
        warnings.extend(ref_problems)
        print("· 公式表  %s（%d 条公式，已编号 %d 条）· 卡片引用 %d 条 · 不一致 %d 段"
              % (pathlib.Path(formula_sheet).name, n_sheet, n_numbered, n_card, len(bad)))

    html_doc, stats = mdrender.build_html(
        meta, blocks, css_for(), katexkit.head_snippets(),
        katexkit.body_snippets(), errors, density=DENSITY)
    if errors:
        for e in errors:
            print("✗", e, file=sys.stderr)
        raise SystemExit("公式引用错误：先修好再构建")

    build_dir = src.parent / ".build" / src.stem
    build_dir.mkdir(parents=True, exist_ok=True)
    html_path = build_dir / "preview.html"
    html_path.write_text(html_doc, encoding="utf-8")

    print("· 源文件  %s" % src)
    print("· 题目    %d 道（一题一页）" % len(titles))
    for w in warnings:
        print("⚠ %s" % w, file=sys.stderr)
    print("· HTML    %s（%.0f KB，单文件离线）" % (html_path, len(html_doc) / 1024))

    if html_only:
        if parity:
            print("✗ 译文结构与原题不一致 %d 张卡片：" % len(parity), file=sys.stderr)
            for x in parity:
                print("  · %s" % x, file=sys.stderr)
            print("  译文要按原题的段/条目/公式框/表格逐块对应", file=sys.stderr)
        return 0 if (not errors and not parity) else 1

    if out_path is None:
        out_path = default_out_path(meta, src, out_dir)
    out_pdf = pathlib.Path(out_path).expanduser().resolve()
    out_pdf.parent.mkdir(parents=True, exist_ok=True)

    margins = MARGINS[DENSITY]
    measure = print_pdf(html_path, out_pdf, meta, margins)
    content_h = A4_H_MM - margins["top"] - margins["bottom"]
    qa = run_qa(out_pdf, measure, build_dir / "qa", margins, titles, content_h,
                keep_png=keep_qa)
    qa["translation_parity"] = parity
    if parity:
        qa["ok"] = False
    # 把译文检查结果也写进 report.json，返工时能直接看
    (build_dir / "qa" / "report.json").write_text(
        json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8")
    print_report(out_pdf, measure, qa)
    if open_pdf:
        import subprocess
        subprocess.run(["open", str(out_pdf)], check=False)
    return 0 if qa["ok"] else 1


def default_out_path(meta, src, out_dir=None):
    explicit = meta.get("out", "").strip()
    if explicit:
        p = pathlib.Path(explicit)
        return p if p.is_absolute() else src.parent / p
    course = re.sub(r"[^0-9A-Za-z]+", "", meta.get("course", "")) or "COURSE"
    course = re.sub(r"([A-Za-z]+)(\d+)", r"\1\2", course)
    lecture = meta.get("lecture", "").strip()
    tag = ("L%02d" % int(lecture)) if lecture.isdigit() else ""
    title = meta.get("title", "").strip() or src.stem
    doc_tag = meta.get("doc_tag", "").strip() or "例题集"
    name = "_".join(x for x in (course, tag, title, doc_tag) if x) + ".pdf"
    base = pathlib.Path(out_dir).expanduser() if out_dir else src.parent / "out"
    return base / name


# ------------------------------------------------------------------ 打印
def launch_browser(pw):
    errors = []
    for kwargs in ({"channel": "chrome"}, {"channel": "msedge"}, {}):
        try:
            return pw.chromium.launch(**kwargs)
        except Exception as exc:                       # noqa: BLE001
            errors.append("%s: %s" % (kwargs, exc))
    raise RuntimeError("无法启动浏览器（Chrome/chromium），先跑：python3 -m playwright install chromium\n"
                       + "\n".join(errors))


def print_pdf(html_path, out_pdf, meta, margins):
    from playwright.sync_api import sync_playwright

    left = " · ".join(x for x in (meta.get("course", ""), meta.get("course_zh", "")) if x)
    lecture = meta.get("lecture", "").strip()
    right = (("第 %s 章 " % lecture) if lecture.isdigit() else "") + meta.get("title", "")
    tag = meta.get("doc_tag", "").strip()
    if tag:
        right += " · " + tag
    header = HEADER_TMPL.format(left=left, right=right, pad=margins["left"])

    with sync_playwright() as pw:
        browser = launch_browser(pw)
        page = browser.new_page(viewport={"width": 1400, "height": 1000})
        page.goto(html_path.as_uri(), wait_until="load")
        page.emulate_media(media="print")
        page.wait_for_timeout(300)
        try:
            page.wait_for_function("document.fonts.status === 'loaded'", timeout=20000)
            page.wait_for_function(
                "document.querySelectorAll('.math[data-tex]').length === "
                "document.querySelectorAll('.math[data-rendered]').length", timeout=20000)
        except Exception as exc:                       # noqa: BLE001
            print("⚠ 公式渲染等待超时：%s" % exc, file=sys.stderr)
        page.wait_for_timeout(400)
        shrunk = page.evaluate(FIT_JS)
        if shrunk:
            page.wait_for_timeout(150)
        measure = page.evaluate(MEASURE_JS)
        measure["shrunk"] = shrunk
        page.pdf(
            path=str(out_pdf),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template=header,
            footer_template=FOOTER_TMPL,
            margin={k: "%smm" % v for k, v in margins.items()},
            prefer_css_page_size=False,
        )
        browser.close()
    return measure


# ------------------------------------------------------------------ 一题一页校验
def check_one_per_card(pdf_path, titles, margins):
    """PDF 复读：每题恰好占一页、顺序与源文件一致。返回 (结果, 明细)。"""
    import fitz

    doc = fitz.open(pdf_path)
    tokens = [token_of(t) for t in titles]
    pages = []
    for i, page in enumerate(doc):
        flat = re.sub(r"\s+", "", page.get_text())
        hit = [j for j, tok in enumerate(tokens) if tok and tok in flat]
        pages.append({"n": i + 1, "cards": hit, "flat": flat})
    n_pages = len(doc)
    doc.close()

    # 索引页：页里有「索引」二字（syntax.md 约定的写法），或一页会出现 ≥3 个题号
    index_pages = [p["n"] for p in pages if "索引" in p["flat"]]
    if not index_pages:
        index_pages = [p["n"] for p in pages if len(p["cards"]) >= 3]
    for p in pages:
        p.pop("flat", None)
    body_pages = [p for p in pages if p["n"] not in index_pages]

    problems = []
    seen = []
    for p in body_pages:
        if len(p["cards"]) > 1:
            problems.append("第 %d 页同时出现 %d 道题（%s）：一页只放一道题"
                            % (p["n"], len(p["cards"]),
                               "、".join(titles[j] for j in p["cards"])))
        for j in p["cards"]:
            seen.append(j)

    # 顺序与覆盖：必须 0,1,2,… 依次出现且不重复
    dedup = []
    for j in seen:
        if not dedup or dedup[-1] != j:
            dedup.append(j)
    if dedup != list(range(len(titles))):
        missing = [titles[j] for j in range(len(titles)) if j not in seen]
        if missing:
            problems.append("这些题在 PDF 里找不到（可能标题跨行被拆散）：%s" % "、".join(missing))
        else:
            problems.append("题目在 PDF 里的顺序与源文件不一致：%s"
                            % " → ".join(titles[j] for j in dedup[:12]))

    expected = len(titles) + len(index_pages)
    if n_pages != expected:
        problems.append("页数对不上：%d 页，期望 %d 页（%d 题 + %d 页索引）；"
                        "多出来通常是某题超过了一页" % (n_pages, expected, len(titles),
                                                         len(index_pages)))

    detail = {"pages": n_pages, "cards": len(titles), "index_pages": index_pages,
              "per_page": pages, "problems": problems}
    return (not problems), detail


# ------------------------------------------------------------------ 自检
def run_qa(pdf_path, measure, qa_dir, margins, titles, content_h, keep_png=True):
    import fitz

    qa_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(pdf_path)
    pages = []
    blank = []
    for i, page in enumerate(doc):
        rect = page.rect
        w_mm, h_mm = rect.width * 25.4 / 72, rect.height * 25.4 / 72
        text = page.get_text().strip()
        n_chars = len(re.sub(r"\s", "", text))
        pages.append({"n": i + 1, "w_mm": round(w_mm, 1), "h_mm": round(h_mm, 1),
                      "chars": n_chars})
        if n_chars < 60 and i < len(doc) - 1:
            blank.append(i + 1)

    # 分页处公式碎片：正文不应落在下边距之外（页脚除外）
    fragments = []
    footer_re = re.compile(r"第\s*\d+\s*页\s*/\s*共\s*\d+\s*页")
    for i, page in enumerate(doc):
        H = page.rect.height
        content_bottom = H - margins["bottom"] * 72 / 25.4
        for blk in page.get_text("dict")["blocks"]:
            for line in blk.get("lines", []):
                for span in line["spans"]:
                    txt = span["text"].strip()
                    if not txt or footer_re.search(txt):
                        continue
                    y0, y1 = span["bbox"][1], span["bbox"][3]
                    if y1 > content_bottom + 1.5 and y0 < H - 25:
                        fragments.append({"page": i + 1, "text": txt[:20],
                                          "size": round(span["size"], 1)})

    doc.set_metadata({
        "title": pdf_path.stem.replace("_", " "),
        "subject": "课程例题集（原题 + 解析 + 配套公式）",
        "keywords": "例题,习题,解析,公式,复习",
        "creator": "course-exercise-bank",
    })
    doc.saveIncr()
    doc.close()

    if keep_png:
        doc2 = fitz.open(pdf_path)
        for i, page in enumerate(doc2):
            pix = page.get_pixmap(dpi=110)
            pix.save(qa_dir / ("page-%02d.png" % (i + 1)))
        doc2.close()

    per_card, card_detail = check_one_per_card(pdf_path, titles, margins)

    # 单题超长：卡片渲染高度超过可用高度。
    # 卡片只有 margin-top（CARD_MARGIN_MM/2），且第一张与首页标题块同页，可用高度要扣掉标题块。
    card_margin = CARD_MARGIN_MM / 2.0
    head_h = (measure or {}).get("headH", 0) or 0
    too_long = []
    for c in (measure or {}).get("cards", []):
        avail = content_h - card_margin - (head_h if c["i"] == 1 else 0)
        if c["h"] > avail + 0.5:
            too_long.append({"i": c["i"], "h": c["h"], "avail": round(avail, 1),
                             "title": c["title"]})

    bad_size = [p["n"] for p in pages
                if abs(p["w_mm"] - A4_W_MM) > 0.6 or abs(p["h_mm"] - A4_H_MM) > 0.6]
    overflows = (measure or {}).get("overflows", [])
    math_errors = (measure or {}).get("mathErrors", 0)
    ok = not (bad_size or blank or overflows or math_errors or fragments
              or card_detail["problems"] or too_long)

    report = {
        "ok": ok,
        "pdf": str(pdf_path),
        "pages": len(pages),
        "cards": len(titles),
        "page_detail": pages,
        "bad_size": bad_size,
        "blank_pages": blank,
        "overflows": overflows,
        "math_errors": math_errors,
        "page_fragments": fragments,
        "one_per_page": card_detail,
        "too_long": too_long,
        "shrunk": (measure or {}).get("shrunk", []),
    }
    (qa_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),
                                        encoding="utf-8")
    return report


def print_report(out_pdf, measure, qa):
    m = measure or {}
    print("· PDF     %s" % out_pdf)
    print("· 页数    %d 页（%d 题 + 索引页 %s）"
          % (qa["pages"], qa["cards"], qa["one_per_page"]["index_pages"] or "无"))
    print("· 版心    %s mm" % m.get("bodyW", "?"))
    for sh in (qa.get("shrunk") or []):
        print("⚠ 公式超宽，已缩到 %d%%" % sh["scale"])
    for fr in qa.get("page_fragments") or []:
        print("✗ 第 %d 页分页处有公式碎片：%r" % (fr["page"], fr["text"]))
    if qa["math_errors"]:
        print("✗ 公式渲染错误 %d 处（检查 TeX 语法）" % qa["math_errors"])
    for ov in qa["overflows"]:
        print("✗ 横向溢出 %s mm：%s" % (ov["mm"], ov["what"]))
    if qa["bad_size"]:
        print("✗ 页面尺寸不是 A4：第 %s 页" % qa["bad_size"])
    for tl in qa.get("too_long") or []:
        hint = "（首页还要让位给标题块）" if tl["i"] == 1 else ""
        print("✗ 「%s」超过一页%s：约 %.0f mm，可用 %.0f mm，要砍掉约 %.0f mm —— 先删冗余句，不要缩字号"
              % (tl["title"], hint, tl["h"], tl["avail"], max(0, tl["h"] - tl["avail"])))
    for pb in qa["one_per_page"]["problems"]:
        print("✗ %s" % pb)
    for x in qa.get("translation_parity") or []:
        print("✗ 译文结构与原题不一致：%s" % x)
    if qa.get("translation_parity"):
        print("  ↳ 改法：原题一段译一段、原题几条译几条、原题有公式框/表格译文就在同一位置"
              "放一个（公式 TeX 照抄原题）；「（原文…）」校注段只在原题里留一份")
    if qa["ok"]:
        print("✓ 自检通过：一题一页、公式已排版；逐页位图在 qa/ 目录，请人工再看一遍")
    else:
        print("✗ 自检未通过：按上面提示修，不要交付")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="课程例题集：Markdown → 一题一页 PDF")
    ap.add_argument("src", help="Markdown 源文件")
    ap.add_argument("--out", help="PDF 输出路径")
    ap.add_argument("--out-dir", help="PDF 输出目录（默认 <源文件目录>/out）")
    ap.add_argument("--check-formulas", metavar="公式表.md",
                    help="校验卡片「公式」段是否与公式表一致（不一致只警告）")
    ap.add_argument("--html-only", action="store_true", help="只出 HTML，不打印 PDF")
    ap.add_argument("--open", action="store_true", help="构建完打开 PDF")
    ap.add_argument("--no-png", action="store_true", help="不生成逐页位图")
    args = ap.parse_args()
    sys.exit(build(args.src, args.out, args.out_dir, args.html_only, args.open,
                   not args.no_png, args.check_formulas))