# -*- coding: utf-8 -*-
"""
main.py

Pipelines (each = 2 full steps):
  • 序数法 + direct-sum (2 steps)        -- Step1 O(n^2), Step2 O(n) cached
  • 序数法 + recursive (2 steps)         -- Step1 O(n^2), Step2 O(n)
  • Fenwick Tree + direct-sum (2 steps)  -- Step1 O(n log n), Step2 O(n) cached
"""

import argparse, math
from itertools import permutations
from typing import List, Tuple

from wcwidth import wcswidth
from timer_utils import time_call, C
from factorial_digits import digits_by_value_desc, digits_by_position
from factorial_digits_fenwick import digits_by_position_fenwick
from rank_algos import rank_recursive_horner


# ---------- Step-2: direct-sum (cached factorials) ----------
def make_rank_direct_sum_cached(n: int):
    facts = [math.factorial(k) for k in range(n + 1)]
    def _rank(d: List[int]) -> int:
        L = len(d) + 1
        m = 0
        for i in range(L - 1):
            m += d[i] * facts[L - 1 - i]
        return m
    return _rank


# ---------- pipelines (2 steps, timed end-to-end) ----------
def pipeline_naive_directsum(p: List[int], ranker) -> Tuple[int, float]:
    a_desc, t1a = time_call(digits_by_value_desc, p)
    d,     t1b  = time_call(digits_by_position, p, a_desc)
    rank,  t2   = time_call(ranker, d)
    return rank, (t1a + t1b + t2)

def pipeline_naive_recursive(p: List[int]) -> Tuple[int, float]:
    a_desc, t1a = time_call(digits_by_value_desc, p)
    d,     t1b  = time_call(digits_by_position, p, a_desc)
    rank,  t2   = time_call(rank_recursive_horner, d)
    return rank, (t1a + t1b + t2)

def pipeline_fenwick_directsum(p: List[int], ranker) -> Tuple[int, float]:
    d,    t1 = time_call(digits_by_position_fenwick, p)
    rank, t2 = time_call(ranker, d)
    return rank, (t1 + t2)


# ---------- pretty table (wcwidth-aware) ----------

def _w(s) -> int:
    """返回可视宽度；任何类型都先转成字符串。"""
    s = str(s)
    w = wcswidth(s)
    return len(s) if w < 0 else w

def _pad(s, width: int) -> str:
    """按可视宽度右侧补空格到指定列宽；任何类型都先转成字符串。"""
    s = str(s)
    cur = _w(s)
    return s if cur >= width else s + " " * (width - cur)

def _row(cols, widths, color=None):
    line = "  ".join(_pad(str(c), w) for c, w in zip(cols, widths))
    return f"{color}{line}{C.RESET}" if color else line


def print_table(rows):
    headers = ["Algorithm", "Result", "Theoretical Time", "Total Time", "Avg Time", "Theoretical Space"]
    base = [32, 8, 20, 14, 14, 18]
    widths = base[:]

    # 表头占位
    for i, h in enumerate(headers):
        widths[i] = max(widths[i], _w(h))

    # 内容占位（全部先转成字符串再测宽）
    for r in rows:
        vals = [
            r["name"],
            r["result"],                 # 可能是 int，这里 _w 内部会转 str
            r["theo_time"],
            f"{r['total_time']:.6f} s",
            f"{r['avg_time']:.6f} s",
            r["theo_space"],
        ]
        for i, v in enumerate(vals):
            widths[i] = max(widths[i], _w(v))

    # 打印
    header_cells = [_pad(h, widths[i]) for i, h in enumerate(headers)]
    print("  ".join(header_cells))  # 粗体可选：用颜色包裹

    for r in rows:
        vals = [
            r["name"],
            r["result"],
            r["theo_time"],
            f"{r['total_time']:.6f} s",
            f"{r['avg_time']:.6f} s",
            r["theo_space"],
        ]
        line = "  ".join(_pad(v, widths[i]) for i, v in enumerate(vals))
        color = r.get("color")
        print(f"{color}{line}\033[0m" if color else line)

# ---------- CLI ----------
def build_argparser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="main.py",
        formatter_class=argparse.RawTextHelpFormatter,
        description=(
            "Compute permutation ranks as FULL two-step pipelines:\n"
            "  • 序数法 + direct-sum (2 steps)\n"
            "  • 序数法 + recursive (2 steps)\n"
            "  • Fenwick Tree + direct-sum (2 steps)\n\n"
            "Input:\n"
            "  --perm 1,2,4,3   single permutation\n"
            "  --n 6            all permutations of [1..n] (warning: n! grows fast)\n"
            "  --mute           only summary in --n mode"
        )
    )
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--perm", type=str, help="Permutation over 1..n, comma-separated")
    g.add_argument("--n", type=int, help="Enumerate all permutations of [1..n]")
    ap.add_argument("--mute", action="store_true", help="Suppress per-permutation tables in --n mode")
    return ap


def main():
    args = build_argparser().parse_args()

    if args.perm is not None:
        p = [int(x) for x in args.perm.split(",")]
        ranker = make_rank_direct_sum_cached(len(p))

        rankA, tA = pipeline_naive_directsum(p, ranker)
        rankB, tB = pipeline_naive_recursive(p)
        rankC, tC = pipeline_fenwick_directsum(p, ranker)

        rows = [
            {"name": "序数法 + direct-sum (2 steps)", "result": rankA,
             "theo_time": "O(n^2) + O(n)", "theo_space": "O(n)",
             "total_time": tA, "avg_time": tA, "color": C.CYAN},
            {"name": "序数法 + recursive (2 steps)", "result": rankB,
             "theo_time": "O(n^2) + O(n)", "theo_space": "O(n)",
             "total_time": tB, "avg_time": tB, "color": C.MAG},
            {"name": "Fenwick Tree + direct-sum (2 steps)", "result": rankC,
             "theo_time": "O(n log n) + O(n)", "theo_space": "O(n)",
             "total_time": tC, "avg_time": tC, "color": C.GREEN},
        ]
        print(f"Permutation: {p}")
        print_table(rows)
        return

    # --n 批量模式
    n = int(args.n)
    base = list(range(1, n + 1))
    ranker = make_rank_direct_sum_cached(n)

    sumA = sumB = sumC = 0.0
    total = 0

    if args.mute:
        for perm in permutations(base):
            p = list(perm)
            _, tA = pipeline_naive_directsum(p, ranker)
            _, tB = pipeline_naive_recursive(p)
            _, tC = pipeline_fenwick_directsum(p, ranker)
            sumA += tA; sumB += tB; sumC += tC
            total += 1
        rows = [
            {"name": "序数法 + direct-sum (2 steps)", "result": "-",
             "theo_time": "O(n^2) + O(n)", "theo_space": "O(n)",
             "total_time": sumA, "avg_time": (sumA/total), "color": C.CYAN},
            {"name": "序数法 + recursive (2 steps)", "result": "-",
             "theo_time": "O(n^2) + O(n)", "theo_space": "O(n)",
             "total_time": sumB, "avg_time": (sumB/total), "color": C.MAG},
            {"name": "Fenwick Tree + direct-sum (2 steps)", "result": "-",
             "theo_time": "O(n log n) + O(n)", "theo_space": "O(n)",
             "total_time": sumC, "avg_time": (sumC/total), "color": C.GREEN},
        ]
        print(f"n = {n} | permutations processed: {total}")
        print("Summary:")
        print_table(rows)
        return

    # 非 mute：逐条打印
    for perm in permutations(base):
        p = list(perm)
        rankA, tA = pipeline_naive_directsum(p, ranker)
        rankB, tB = pipeline_naive_recursive(p)
        rankC, tC = pipeline_fenwick_directsum(p, ranker)
        rows = [
            {"name": "序数法 + direct-sum (2 steps)", "result": rankA,
             "theo_time": "O(n^2) + O(n)", "theo_space": "O(n)",
             "total_time": tA, "avg_time": tA, "color": C.CYAN},
            {"name": "序数法 + recursive (2 steps)", "result": rankB,
             "theo_time": "O(n^2) + O(n)", "theo_space": "O(n)",
             "total_time": tB, "avg_time": tB, "color": C.MAG},
            {"name": "Fenwick Tree + direct-sum (2 steps)", "result": rankC,
             "theo_time": "O(n log n) + O(n)", "theo_space": "O(n)",
             "total_time": tC, "avg_time": tC, "color": C.GREEN},
        ]
        print(f"Permutation: {p}")
        print_table(rows)
        print("-" * 78)


if __name__ == "__main__":
    main()
