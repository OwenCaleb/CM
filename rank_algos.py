# -*- coding: utf-8 -*-
from typing import List

def rank_recursive_horner(d: List[int]) -> int:
    """
    Horner accumulation in factorial base:
      acc = acc*(n-i) + d[i], i=0..n-2
    """
    n = len(d) + 1
    acc = 0
    for i in range(n - 1):
        acc = acc * (n - i) + d[i]
    return acc
