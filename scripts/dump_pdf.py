# -*- coding: utf-8 -*-
"""PDF 逐页抽文 + 可选渲染（图纸/扫描件用）。

用法：
    python dump_pdf.py 文件.pdf [--pages 1-8] [--render 输出目录] [--scale 2.2]

说明：
    文本型 PDF 直接抽文；图纸/扫描件抽文可能为空，用 --render 导出 PNG 后目视读图。
"""
import sys, argparse
from pathlib import Path

try:
    from pypdf import PdfReader
except ImportError:
    sys.exit("缺少 pypdf：pip install -i https://mirrors.aliyun.com/pypi/simple pypdf")


def parse_pages(s, total):
    if not s:
        return list(range(1, total + 1))
    out = []
    for part in s.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return [p for p in out if 1 <= p <= total]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--pages", default="")
    ap.add_argument("--render", default="")
    ap.add_argument("--scale", type=float, default=2.2)
    a = ap.parse_args()

    r = PdfReader(a.pdf)
    total = len(r.pages)
    print(f"# {Path(a.pdf).name}  共 {total} 页")
    pages = parse_pages(a.pages, total)
    for i in pages:
        t = (r.pages[i - 1].extract_text() or "").strip()
        print(f"\n===== P{i} =====  ({len(t)} chars)")
        print(t if t else "（无文本层：图纸或扫描件，请用 --render 渲染后读图）")

    if a.render:
        try:
            import pypdfium2 as pdfium
        except ImportError:
            sys.exit("缺少 pypdfium2：pip install -i https://mirrors.aliyun.com/pypi/simple pypdfium2")
        outdir = Path(a.render); outdir.mkdir(parents=True, exist_ok=True)
        doc = pdfium.PdfDocument(a.pdf)
        for i in pages:
            img = doc[i - 1].render(scale=a.scale).to_pil()
            fp = outdir / f"{Path(a.pdf).stem}_P{i}.png"
            img.save(fp)
            print(f"渲染：{fp}  {img.size}")


if __name__ == "__main__":
    main()
