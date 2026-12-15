# -*- coding: utf-8 -*-
"""流程 2：三线表 → LaTeX（booktabs + ctex），用本机 F:/Tools/tectonic 编译成 PDF。

tectonic 首次编译会按需下载宏包（本机已缓存 booktabs、ctex、Fandol 字体）。
运行：python f2_three_line_latex.py
"""
import os
import subprocess
import common

TECTONIC = r"F:\Tools\tectonic\tectonic.exe"

TEX = r"""\documentclass[UTF8,zihao=-4]{ctexart}
\usepackage{booktabs}
\usepackage{caption}
\captionsetup[table]{labelsep=quad, font=small, justification=centering}
\usepackage[margin=2.5cm]{geometry}
\renewcommand{\arraystretch}{1.15}
\begin{document}
\begin{table}[htbp]
  \centering
  \caption{主要变量的描述统计与相关矩阵（$N=468$）}
  \begin{tabular}{lcccccc}
    \toprule
    变量 & $M$ & $SD$ & 1 & 2 & 3 & 4 \\
    \midrule
    1\quad 政策知晓度 & 3.42 & 0.78 & 1 & & & \\
    2\quad 服务可及性 & 3.05 & 0.91 & $0.46^{***}$ & 1 & & \\
    3\quad 经办负担   & 2.78 & 0.84 & $-0.31^{***}$ & $-0.38^{***}$ & 1 & \\
    4\quad 制度信任   & 3.61 & 0.73 & $0.42^{***}$ & $0.35^{***}$ & $-0.44^{***}$ & 1 \\
    \bottomrule
    \multicolumn{7}{l}{\footnotesize 注：$^{*}p<0.05$，$^{**}p<0.01$，$^{***}p<0.001$；对角线为 1。} \\
  \end{tabular}
\end{table}
\end{document}
"""


def main():
    work = os.path.join(common.OUT, "_latex")
    os.makedirs(work, exist_ok=True)
    tex = os.path.join(work, "table1.tex")
    with open(tex, "w", encoding="utf-8") as fh:
        fh.write(TEX)
    r = subprocess.run([TECTONIC, "-X", "compile", tex], cwd=work,
                       capture_output=True, text=True, timeout=600)
    print("tectonic 返回码", r.returncode)
    tail = (r.stderr or r.stdout).strip().splitlines()[-3:]
    print("  " + "\n  ".join(tail))
    pdf = os.path.join(work, "table1.pdf")
    if os.path.exists(pdf):
        print("写出", pdf, os.path.getsize(pdf), "字节")
        # 转 PNG 供肉眼核对
        import pymupdf
        d = pymupdf.open(pdf)
        pix = d[0].get_pixmap(dpi=200)
        png = os.path.join(common.OUT, "表1_三线表_latex.png")
        pix.save(png)
        print("写出", png, pix.width, "×", pix.height)
    else:
        print("未生成 PDF，检查 tectonic 日志")


if __name__ == "__main__":
    main()
