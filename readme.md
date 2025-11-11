# Permutation Ranking & Unranking System

高效实现排列与序号（rank）的双向转换（字典序，0-based），支持：
- 三种 **Ranking**（排列 → 序号）
- 两种 **Unranking**（序号 → 排列）  
所有算法均采用“两步完整流水线”结构，并以彩色等宽表格对齐输出。

## 环境安装

```bash
conda create -n com_math python=3.10 -y
conda activate com_math
pip install -r requirements.txt
````

`requirements.txt`:

```
wcwidth>=0.2.13
```

---

## 使用示例

### 1. 排列 → 序号（Ranking）

```bash
python main.py --perm 1,2,4,3
```

输出示例：

```
Permutation: [1, 2, 4, 3]
Algorithm                           Result  Theoretical Time      Total Time      Avg Time        Space
序数法 + direct-sum (2 steps)       1       O(n²)+O(n)            0.000019 s      0.000019 s      O(n)
Fenwick Tree + direct-sum (2 steps) 1       O(n log n)+O(n)       0.000013 s      0.000013 s      O(n)
```

枚举全部：

```bash
python main.py --n 9 --mute
```

---

### 2. 序号 → 排列（Unranking）

```bash
python main_rev.py --n 4 --rank 2
```

输出：

```
n=4, rank=2
序数展开 + 顺序表弹出 (2 steps)      [1,3,2,4]  O(n)+O(n²)
序数展开 + Fenwick选第k小 (2 steps)  [1,3,2,4]  O(n)+O(n log n)
```

枚举验证：

```bash
python main_rev.py --n 8 --all --mute
```

---

## 参数说明

| 参数        | 含义                |
| --------- | ----------------- |
| `--perm`  | 输入排列（仅 main.py）   |
| `--n`     | 元素规模              |
| `--rank`  | 序号（仅 main_rev.py） |
| `--all`   | 全部枚举              |
| `--limit` | 枚举上限              |
| `--mute`  | 汇总模式              |
| `--help`  | 显示帮助              |

---

## 正确性验证

```bash
python main.py --perm 1,3,2,4
python main_rev.py --n 4 --rank 2
```

结果应完全一致。
批量验证：`python main_rev.py --n 8 --all --mute`

---

## 算法总览

### Ranking（排列 → 序号）

| 流水线                       | Step-1     | Step-2 | 时间复杂度      | 空间   |
| ------------------------- | ---------- | ------ | ---------- | ---- |
| 序数法 + direct-sum          | O(n²)      | O(n)   | O(n²)      | O(n) |
| 序数法 + recursive           | O(n²)      | O(n)   | O(n²)      | O(n) |
| Fenwick Tree + direct-sum | O(n log n) | O(n)   | O(n log n) | O(n) |

### Unranking（序号 → 排列）

| 流水线                | Step-1 | Step-2     | 时间复杂度      | 空间   |
| ------------------ | ------ | ---------- | ---------- | ---- |
| 阶乘展开 + 顺序表弹出       | O(n)   | O(n²)      | O(n²)      | O(n) |
| 阶乘展开 + Fenwick选第k小 | O(n)   | O(n log n) | O(n log n) | O(n) |

---

## 复杂度汇总

| 类别                   | 时间复杂度           | 空间   |
| -------------------- | --------------- | ---- |
| Ranking O(n²)        | O(n²)+O(n)      | O(n) |
| Ranking O(n log n)   | O(n log n)+O(n) | O(n) |
| Unranking O(n²)      | O(n)+O(n²)      | O(n) |
| Unranking O(n log n) | O(n)+O(n log n) | O(n) |

---

## FAQ

**Q1.** 为什么 O(n log n) 有时反而更慢？
小规模下 Python 调用常数大；PyPy/C++ 时优势明显。

**Q2.** rank 与排列关系？
字典序 0-based：`1234→0`, `1243→1`, `1324→2`, …, `4321→23`。

**Q3.** 若题面为 1-based rank？
输出时 +1 或输入时 −1 即可。

**Q4.** 如何批量验证？
使用 `--all` 双向比对 ranking ↔ unranking。

---

## 附注

* 表格采用 `wcwidth` 对齐中英混排。
* 计时不含 `print`，仅算法部分。
* 默认排列范围 `[1..n]`。
* 每个算法均为独立“两步流水线”，便于扩展。

---

## 许可证

教学与研究用途可自由修改使用；若正式开源，可补充 MIT License。

---

## 推荐执行顺序

1. `python main.py --perm ...` （Ranking）
2. `python main_rev.py --n ... --rank ...` （Unranking）
3. 对比结果一致性。

```

---

是否希望我在这份 README 底部追加一个**“命令行速查页”**（即常用命令与典型输入输出的一页简表）？那部分我可以设计成 CLI cheat-sheet 风格，直接复制到 README 最后。
```
