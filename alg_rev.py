# -*- coding: utf-8 -*-
"""
算法.py
给定 rank(0-based) 和 n，计算其对应的排列（1..n）。
实现两条完整流水线：
  • 序数展开 + 顺序表弹出 (2 steps)         -- O(n^2)
  • 序数展开 + Fenwick Tree选第k小 (2 steps) -- O(n log n)
"""

from typing import List

# ---------- Step-1：把 rank 展开为“按位置”的 factoradic digits d[0..n-2] ----------

def digits_from_rank(rank: int, n: int) -> List[int]:
    """
    正确的阶乘进制展开（0-based）：
      先用 1,2,...,n 的递增基数做“除基取余”，得到 factoradic 的低位→高位；
      再反向取出作为位置 digits：d[i] = a_{n-1-i}，仅保留前 n-1 位。
    例如 n=4, rank=2:
      低位→高位 a = [0, 0, 1, 0]  ->  d = [0, 1, 0]  ->  permutation = 1324
    时间 O(n)，空间 O(n)。
    """
    if n <= 1:
        return []

    a = [0] * n     # a[0] 是 0! 位，a[k] ∈ [0, k]
    m = rank
    # 用 1,2,...,n 的基数从低位开始生成
    for k in range(1, n + 1):        # k = 1..n
        a[k - 1] = m % k
        m //= k
    if m != 0:
        # rank >= n! 的非法输入
        raise ValueError("rank 超界（应在 [0, n!-1]）")

    # 位置 digits：d[i] = a_{n-1-i}，只要前 n-1 位（最后 0! 位恒为 0）
    d = [a[n - 1 - i] for i in range(n - 1)]
    return d

# ---------- Step-2a：顺序表弹出（O(n^2)） ----------
def perm_from_digits_naive(d: List[int], n: int) -> List[int]:
    """
    按位置 digits d 构造排列：
      维护一个剩余元素表 rem=[1..n]，第 i 步取 rem[d[i]] 并弹出。
    时间 O(n^2)（list.pop(k) 为 O(n)）。
    """
    if n == 0:
        return []
    rem = list(range(1, n + 1))
    p = []
    for i in range(n - 1):
        k = d[i]
        if k >= len(rem):
            raise ValueError("rank 超界：digits 索引越界")
        p.append(rem.pop(k))
    # 最后剩一个
    p.append(rem[0])
    return p


# ---------- Step-2b：Fenwick/BIT 选第 k 小（O(n log n)） ----------
def perm_from_digits_fenwick(d: List[int], n: int) -> List[int]:
    """
    用树状数组维护“还未选用”的元素个数；每步选择第 (d[i]+1) 个 1 的位置并清零。
    时间 O(n log n)，空间 O(n)。
    """
    if n == 0:
        return []

    # Fenwick 内联实现（含 find_kth）
    bit = [0] * (n + 1)

    # 构建：全为 1
    for i in range(1, n + 1):
        j = i
        while j <= n:
            bit[j] += 1
            j += j & -j

    def prefix_sum(x: int) -> int:
        s = 0
        while x > 0:
            s += bit[x]
            x -= x & -x
        return s

    def add(pos: int, delta: int) -> None:
        while pos <= n:
            bit[pos] += delta
            pos += pos & -pos

    # 找到第 k 个 1 的位置（k>=1）
    # 典型 binary lifting：从最高位往下试探
    def find_kth(k: int) -> int:
        idx = 0
        # 最高的 2 的幂
        step = 1 << (n.bit_length() - 1)
        while step:
            nxt = idx + step
            if nxt <= n and bit[nxt] < k:
                k -= bit[nxt]
                idx = nxt
            step >>= 1
        return idx + 1

    p = []
    for i in range(n - 1):
        k = d[i] + 1               # 第 k 个未使用元素
        pos = find_kth(k)
        p.append(pos)
        add(pos, -1)               # 删除该元素

    # 最后一个：此时剩 1 个 1，对应 k=1
    pos = find_kth(1)
    p.append(pos)
    return p


# ---------- 两条完整流水线（供 main_rev 调用） ----------
def pipeline_naive_unrank(n: int, rank: int):
    """
    流水线A：序数展开(O(n)) + 顺序表弹出(O(n^2))
    返回：(permutation)
    """
    d = digits_from_rank(rank, n)
    return perm_from_digits_naive(d, n)

def pipeline_fenwick_unrank(n: int, rank: int):
    """
    流水线B：序数展开(O(n)) + Fenwick选第k小(O(n log n))
    返回：(permutation)
    """
    d = digits_from_rank(rank, n)
    return perm_from_digits_fenwick(d, n)
