# -*- coding: utf-8 -*-
from typing import List

def digits_by_value_desc(p: List[int]) -> List[int]:
    """
    Return digits [a(n-1), a(n-2), ..., a(1)].
    a(k): count of elements < (k+1) to the RIGHT of (k+1).
    Time O(n^2).
    """
    n = len(p)
    pos = {v: i for i, v in enumerate(p)}
    a_desc = []
    for v in range(n, 1, -1):  # v = n..2
        i = pos[v]
        cnt = 0
        for j in range(i + 1, n):
            if p[j] < v:
                cnt += 1
        a_desc.append(cnt)
    return a_desc

def digits_by_position(p: List[int], a_desc: List[int]) -> List[int]:
    """
    Convert a(k) to position digits d[i] = a(p[i]-1).
    Time O(n), Space O(n).
    """
    n = len(p)
    a_by_value = [0] * n  # a_by_value[k]=a(k), k=1..n-1
    for idx, k in enumerate(range(n - 1, 0, -1)):
        a_by_value[k] = a_desc[idx]
    d = [0] * (n - 1) if n >= 2 else []
    for i in range(n - 1):
        d[i] = a_by_value[p[i] - 1]
    return d
