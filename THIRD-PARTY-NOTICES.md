# Third-Party Notices

本仓库包含以下第三方内容与衍生代码。

## KaTeX

- 位置：`scripts/vendor/katex/`
- 版本：随仓库固定（`katex.min.js` / `katex.min.css` / 字体文件）
- 许可：MIT License
- 版权：Copyright (c) 2014-present Khan Academy and other contributors
- 用途：离线渲染 TeX 公式，使构建产物不需要联网、不需要 LaTeX
- 许可全文见 `scripts/vendor/katex/LICENSE`

## mdrender.py / katexkit.py

- 位置：`scripts/mdrender.py`、`scripts/katexkit.py`
- 来源：[lecture-kp-notes](https://github.com/DAweiD1/lecture-kp-notes)（同一作者的 MIT 项目）
- 许可：MIT License
- 改动：`mdrender.py` 增加了 `card` 块类型、标签行（`p.lbl`）、无编号标题（`## !标题`）、
  以及在 `cards` 版式下排版正文段；`katexkit.py` 未改动。

## PyMuPDF / Playwright

仅作为运行期依赖安装，不随仓库分发，各自遵循其自身许可。