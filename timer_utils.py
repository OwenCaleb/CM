# -*- coding: utf-8 -*-
from time import perf_counter
from typing import Callable, Any, Tuple

def time_call(fn: Callable[..., Any], *args, **kwargs) -> Tuple[Any, float]:
    t0 = perf_counter()
    res = fn(*args, **kwargs)
    t1 = perf_counter()
    return res, (t1 - t0)

# ANSI colors
class C:
    RESET = "\033[0m"
    BOLD  = "\033[1m"
    CYAN  = "\033[36m"
    MAG   = "\033[35m"
    GREEN = "\033[32m"
    BLUE  = "\033[34m"
