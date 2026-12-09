# -*- coding: utf-8 -*-
"""工作簿采信审校：可见性判定 + 可见表内容导出。

用法：
    python audit_workbook.py 文件1.xlsx [文件2.xlsx ...] [--dump] [--max-rows 60]

输出：
    1) 每个工作簿每张表的 state / 隐藏行数 / 隐藏列，以及采信结论
    2) --dump 时导出可见表的单元格内容（跳过空行，长文本保留）

判定规则见 references/data-trust-rules.md：只采信 visible 表；隐藏表与隐藏行列不采信。
"""
import sys, argparse
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("缺少 openpyxl：pip install -i https://mirrors.aliyun.com/pypi/simple openpyxl（并清空代理环境变量）")

VERDICT = {"visible": "采信", "hidden": "不采信", "veryHidden": "不采信"}


def audit(path, dump=False, max_rows=60):
    p = Path(path)
    print("=" * 78)
    print(f"工作簿：{p.name}")
    wb = openpyxl.load_workbook(p, data_only=True)
    for ws in wb.worksheets:
        hrows = [r for r, d in ws.row_dimensions.items() if d.hidden]
        hcols = [c for c, d in ws.column_dimensions.items() if d.hidden]
        state = ws.sheet_state
        print(f"  [{ws.title}] state={state} dims={ws.dimensions} "
              f"隐藏行={len(hrows)} 隐藏列={len(hcols)} → {VERDICT.get(state, '不采信')}")
        if hrows:
            print(f"      隐藏行示例：{hrows[:12]}{' …' if len(hrows) > 12 else ''}")
        if hcols:
            print(f"      隐藏列：{hcols}")
        if dump and state == "visible":
            print("      ---- 可见表内容 ----")
            n = 0
            for row in ws.iter_rows(max_row=ws.max_row, max_col=ws.max_column, values_only=True):
                vals = [("" if v is None else str(v).replace("\n", " / ").strip()) for v in row]
                while vals and vals[-1] == "":
                    vals.pop()
                if not vals:
                    continue
                print("      " + " | ".join(vals))
                n += 1
                if n >= max_rows:
                    print(f"      …（已截断，共 {ws.max_row} 行）")
                    break
    print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--dump", action="store_true", help="导出可见表内容")
    ap.add_argument("--max-rows", type=int, default=60)
    a = ap.parse_args()
    for f in a.files:
        audit(f, a.dump, a.max_rows)


if __name__ == "__main__":
    main()
