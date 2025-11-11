# -*- coding: utf-8 -*-
from typing import List

def digits_by_position_fenwick(p: List[int]) -> List[int]:
    """
    Position digits d[i] via Fenwick/BIT (inline, no function-call overhead).
    For each i from right to left:
      s = sum(x-1); d[i] = s; add(x,1)
    Time  O(n log n), Space O(n).
    """
    n = len(p)
    if n <= 1:
        return []
    bit = [0] * (n + 1)
    d = [0] * (n - 1)

    for i in range(n - 1, -1, -1):  # right -> left
        x = p[i]

        # s = prefix sum of (x-1)
        s = 0
        j = x - 1
        while j > 0:
            s += bit[j]
            j -= j & -j

        if i < n - 1:
            d[i] = s

        # add(x,1)
        j = x
        while j <= n:
            bit[j] += 1
            j += j & -j

    return d
