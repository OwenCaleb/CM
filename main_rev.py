# -*- coding: utf-8 -*-
"""
main_rev.py
给定 n 与 rank(0-based)，求对应排列（unranking）。
以“一个算法=两步完整流水线”的风格输出表格：Algorithm / Result / Theoretical Time / Total / Avg / Space
支持：
  - 单次：--n 4 --rank 13
  - 批量：--n 4 --all（枚举 0..n!-1），可配合 --mute 仅汇总

依赖：
  pip install wcwidth
"""

import argparse, math
from itertools import islice
from typing import List

from wcwidth import wcswidth

from alg_rev import (
    pipeline_naive_unrank,
    pipeline_fenwick_unrank,
)
from time import perf_counter

# ---------- 计时 ----------
def time_call(fn, *args, **kw):
    t0 = perf_counter()
    res = fn(*args, **kw)
    t1 = perf_counter()
    return res, (t1 - t0)

# ---------- 彩色 ----------
class C:
    RESET="\033[0m"; BOLD="\033[1m"
    CYAN="\033[36m"; MAG="\033[35m"; GREEN="\033[32m"; BLUE="\033[34m"

# ---------- 表格工具（中英混排对齐） ----------
def _w(s) -> int:
    s = str(s)
    w = wcswidth(s)
    return len(s) if w < 0 else w

def _pad(s, width: int) -> str:
    s = str(s)
    cur = _w(s)
    return s if cur >= width else s + " " * (width - cur)

def print_table(rows):
    headers = ["Algorithm", "Result", "Theoretical Time", "Total Time", "Avg Time", "Theoretical Space"]
    base = [34, 16, 22, 14, 14, 18]
    widths = base[:]
    for i, h in enumerate(headers):
        widths[i] = max(widths[i], _w(h))
    for r in rows:
        vals = [
            r["name"], r["result"], r["theo_time"],
            f"{r['total_time']:.6f} s", f"{r['avg_time']:.6f} s",
            r["theo_space"]
        ]
        for i, v in enumerate(vals):
            widths[i] = max(widths[i], _w(v))
    head = "  ".join(_pad(h, widths[i]) for i, h in enumerate(headers))
    print(f"{C.BOLD}{head}{C.RESET}")
    for r in rows:
        vals = [
            r["name"], r["result"], r["theo_time"],
            f"{r['total_time']:.6f} s", f"{r['avg_time']:.6f} s",
            r["theo_space"]
        ]
        line = "  ".join(_pad(v, widths[i]) for i, v in enumerate(vals))
        color = r.get("color")
        print(f"{color}{line}{C.RESET}" if color else line)

# ---------- CLI ----------
def build_argparser():
    ap = argparse.ArgumentParser(
        prog="main_rev.py",
        formatter_class=argparse.RawTextHelpFormatter,
        description=(
            "Unranking: 给定 n 与 rank(0-based)，返回对应的排列（1..n）。\n"
            "算法流水线：\n"
            "  • 序数展开 + 顺序表弹出 (2 steps)         -- O(n^2)\n"
            "  • 序数展开 + Fenwick Tree 选第k小 (2 steps) -- O(n log n)\n\n"
            "用法示例：\n"
            "  python main_rev.py --n 4 --rank 13\n"
            "  python main_rev.py --n 4 --all --mute   # 枚举全部 rank，仅汇总\n"
        )
    )
    ap.add_argument("--n", type=int, required=True, help="排列规模 n（元素为 1..n）")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--rank", type=int, help="单次 rank (0-based)")
    g.add_argument("--all", action="store_true", help="枚举 0..n!-1 的全部 rank")
    ap.add_argument("--mute", action="store_true", help="在 --all 模式下仅输出汇总")
    ap.add_argument("--limit", type=int, default=None,
                    help="在 --all 模式下仅取前 limit 个 rank 做演示（调试用）")
    return ap

# ---------- 主逻辑 ----------
def main():
    args = build_argparser().parse_args()
    n = args.n

    def run_one(rank: int):
        # A: O(n^2)
        ansA, tA = time_call(pipeline_naive_unrank, n, rank)
        # B: O(n log n)
        ansB, tB = time_call(pipeline_fenwick_unrank, n, rank)

        rows = [
            {"name":"序数展开 + 顺序表弹出 (2 steps)",
             "result": ansA, "theo_time":"O(n) + O(n^2)", "theo_space":"O(n)",
             "total_time": tA, "avg_time": tA, "color": C.CYAN},
            {"name":"序数展开 + Fenwick选第k小 (2 steps)",
             "result": ansB, "theo_time":"O(n) + O(n log n)", "theo_space":"O(n)",
             "total_time": tB, "avg_time": tB, "color": C.GREEN},
        ]
        print_table(rows)

    # 单次
    if args.rank is not None:
        if args.rank < 0 or args.rank >= math.factorial(n):
            raise ValueError("rank 超界（应在 [0, n!-1]）")
        print(f"n = {n}, rank = {args.rank}")
        run_one(args.rank)
        return

    # 枚举全部（或前 limit 个）rank
    total = math.factorial(n)
    it = range(total)
    if args.limit is not None:
        it = islice(it, args.limit)

    cnt = 0
    sumA = sumB = 0.0
    lastA = lastB = None

    for r in it:
        ansA, tA = time_call(pipeline_naive_unrank, n, r)
        ansB, tB = time_call(pipeline_fenwick_unrank, n, r)
        sumA += tA; sumB += tB
        cnt += 1
        lastA = ansA; lastB = ansB
        if not args.mute:
            rows = [
                {"name":"序数展开 + 顺序表弹出 (2 steps)",
                 "result": ansA, "theo_time":"O(n) + O(n^2)", "theo_space":"O(n)",
                 "total_time": tA, "avg_time": tA, "color": C.CYAN},
                {"name":"序数展开 + Fenwick选第k小 (2 steps)",
                 "result": ansB, "theo_time":"O(n) + O(n log n)", "theo_space":"O(n)",
                 "total_time": tB, "avg_time": tB, "color": C.GREEN},
            ]
            print(f"n = {n}, rank = {r}")
            print_table(rows)
            print("-" * 78)

    # 汇总
    if cnt > 0:
        rows = [
            {"name":"序数展开 + 顺序表弹出 (2 steps)",
             "result":"-", "theo_time":"O(n) + O(n^2)", "theo_space":"O(n)",
             "total_time": sumA, "avg_time": (sumA/cnt), "color": C.BLUE},
            {"name":"序数展开 + Fenwick选第k小 (2 steps)",
             "result":"-", "theo_time":"O(n) + O(n log n)", "theo_space":"O(n)",
             "total_time": sumB, "avg_time": (sumB/cnt), "color": C.GREEN},
        ]
        print(f"n = {n} | ranks processed: {cnt}")
        print("Summary:")
        print_table(rows)


if __name__ == "__main__":
    main()
