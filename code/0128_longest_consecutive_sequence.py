"""
LeetCode 128. 最长连续序列
Longest Consecutive Sequence

时间复杂度 O(n)，空间复杂度 O(n)。

题意：给一个**未排序**的整数数组 nums，求「数值上连续」的最长序列有多长。
      连续指的是 1、2、3、4 这种差 1 的关系，跟它们在数组里排第几位**完全无关**；
      同一个值出现多次也只算一个。题目明确要求 O(n)。

思路：哈希集合 + 只从「序列起点」开始数。
    · 先把所有数丢进 set —— 一是去重，二是把「某个数在不在」变成 O(1)
    · 遍历每个 x：只有当 **x-1 不在集合里**时，x 才是一段连续序列的起点。
      不是起点的直接跳过，它迟早会被真正的起点数到
    · 从起点 x 往右数 x+1、x+2……直到断掉，这一段就是完整的、不重不漏的序列

为什么是 O(n) 而不是 O(n²)
    每个数最多被碰到两次：一次是外层遍历看到它，
    一次是它所在序列的起点向右扩展时踩到它 —— 总步数 ≤ 2n。
    把 `if x - 1 in pool: continue` 这一行删掉，一段长度为 L 的序列
    就会被它的 L 个成员各自完整地走一遍，变成 O(L²)，见 SolutionExpandAll。

边界：
    · 空数组 → 0（best 初值是 0，循环一次都不进）
    · 全是重复值（如 [1,1,1]）→ 1；遍历时也必须去重，否则同一个起点会被反复扩展
    · 负数 / 0 → 不影响，「连续」只看差 1
    · 所有数互不相邻 → 1
"""

from typing import List


class Solution:
    """推荐提交版本：哈希集合 + 只从起点数，O(n) 时间、O(n) 空间。"""

    def longestConsecutive(self, nums: List[int]) -> int:
        pool = set(nums)                    # 去重 + 把「在不在」变成 O(1)
        best = 0
        for x in dict.fromkeys(nums):       # 遍历去重后的数：重复的起点不必反复扩展
            if x - 1 in pool:
                continue                    # x 不是起点，它会被真正的起点数到
            length = 1
            while x + length in pool:
                length += 1
            best = max(best, length)
        return best


class SolutionSort:
    """对照写法：先排序再线性扫描，O(n log n) 时间、O(1) 额外空间。

    这是最容易想到的解法，LeetCode 上也能过。但题目要求 O(n)，
    而基于比较的排序下界就是 O(n log n) —— 排序这一步已经把复杂度抬上去了，
    后面那趟扫描再快也救不回来。

    排好之后，同一段连续序列一定**挨在一起**，所以只要一趟扫描：
    · a[i] == a[i-1] + 1 → 当前段 +1
    · a[i] == a[i-1]     → 重复值，既不打断也不延长（这一支最容易漏）
    · 否则               → 段断了，从 a[i] 重新起一段
    """

    def longestConsecutive(self, nums: List[int]) -> int:
        if not nums:
            return 0
        a = sorted(nums)                    # O(n log n)：整个写法的瓶颈就在这一步
        best = 1
        length = 1
        for i in range(1, len(a)):
            if a[i] == a[i - 1]:
                continue                    # 重复值：不延长也不打断
            if a[i] == a[i - 1] + 1:
                length += 1
            else:
                length = 1                  # 段断了，从 a[i] 重新起一段
            best = max(best, length)
        return best


class SolutionExpandAll:
    """❌ 对照写法：少了「只从起点数」那一行判断，每个数都往两边摸。

    答案是**对的**，但复杂度是 O(n²)：
        一段长度为 L 的连续序列，会被它的 L 个成员各自完整地走一遍
        （每个成员都要一路摸到 lo、再一路摸到 hi），总步数 ≈ L × 2L = O(L²)。
    数组里有一整段 1..n 时（LeetCode 的大数据里就有），直接超时。

    它和 Solution 的差别只有开头这两行：

        if x - 1 in pool:
            continue

    代价却是平方级的。动画里能直观看到：同一段 1→7 被反反复复摸了 7 遍。
    """

    def longestConsecutive(self, nums: List[int]) -> int:
        pool = set(nums)
        best = 0
        for x in dict.fromkeys(nums):
            lo = hi = x                     # 从 x 出发，往两边摸
            while lo - 1 in pool:
                lo -= 1
            while hi + 1 in pool:
                hi += 1
            best = max(best, hi - lo + 1)
        return best


# ======================================================================
# 动画轨迹：tools/build.py 会把它序列化成前端可播放的帧
# ======================================================================


def _positions(nums):
    """值 -> 它在数组里出现过的全部下标。

    重复值的所有下标都要记下来：动画里点亮一个数，就得把它出现的每一格都点亮，
    否则观众会以为「只算了一个」。
    """
    pos = {}
    for i, v in enumerate(nums):
        pos.setdefault(v, []).append(i)
    return pos


def _fmt(values):
    """把一串数拼成 `1 → 2 → 3` 这种读起来像序列的字符串。"""
    return " → ".join(str(v) for v in values)


def trace(nums):
    """主轨道：哈希集合 + 起点判断，逐帧展示「跳过非起点」和「从起点往右数」。"""
    pos = _positions(nums)
    n = len(nums)
    pool = set(nums)
    order = list(dict.fromkeys(nums))

    if n == 0:
        yield {
            "values": [],
            "label": "空数组：集合是空的，for 循环一次都不进，best 保持初值 0。",
            "note": "这就是为什么 best 要初始化成 0 而不是 1。",
            "vars": {"pool": "∅", "已看过的数": 0, "扩展步数": 0, "best": 0},
            "codeLine": "pool = set(nums)",
        }
        return

    best = 0
    best_vals = []
    skipped = []            # 已确认「不是起点」的下标
    checked = 0             # 外层遍历看了几个数
    walked = 0              # while 向右扩展了几步
    state = {"prev_i": 0}

    def emit(label, note, code_line, cur, marks, dropped=None, win=None, back=None):
        """拼一帧。cur = 当前高亮格，marks = 本段序列已点亮的格子。"""
        frame = {
            "i": cur,
            "marks": list(marks),
            "label": label,
            "note": note,
            "codeLine": code_line,
            "vars": {
                "pool": "{%s}" % ", ".join(str(v) for v in sorted(pool)),
                "已看过的数": checked,
                "扩展步数": walked,
                "best": best,
            },
        }
        drop = [k for k in (skipped if dropped is None else dropped)
                if k not in frame["marks"]]
        if drop:
            frame["dropped"] = drop
        if win is not None:
            frame["window"] = list(win)
        if cur < state["prev_i"]:
            frame["backLabel"] = back or "外层遍历回到数组顺序上的下一个数"
        state["prev_i"] = cur
        return frame

    yield emit(
        "开局：把 %d 个数全丢进哈希集合，去重后剩 %d 个。集合只干一件事 —— "
        "把「某个数在不在」变成 O(1)。" % (n, len(pool)),
        "接下来按数组出现的顺序遍历（重复的数只看一次），而且只对「起点」动手。",
        "pool = set(nums)", 0, [], win=[0, n - 1])

    for x in order:
        here = pos[x]
        checked += 1

        if x - 1 in pool:
            skipped.extend(here)
            yield emit(
                "看 %d：%d 已经在集合里 → %d 不是起点，跳过。"
                "从它开始数只会把前面那段重数一遍。" % (x, x - 1, x),
                "虚线格 = 已经确认「不用从它开始数」的元素。"
                "这一行 continue 就是 O(n) 和 O(n²) 的分水岭。",
                "continue", here[0], [])
            continue

        seq = [x]
        marks = list(here)
        yield emit(
            "看 %d：%d 不在集合里 → %d 是一段连续序列的「起点」，从它开始往右数。"
            % (x, x - 1, x),
            "判断起点只花 O(1)：查一次 x-1 在不在。",
            "if x - 1 in pool:", here[0], marks)

        length = 1
        while x + length in pool:
            nxt = x + length
            marks.extend(pos[nxt])
            seq.append(nxt)
            walked += 1
            length += 1
            yield emit(
                "%d 在集合里 → 序列延长成 %s，当前长度 %d。" % (nxt, _fmt(seq), length),
                "注意高亮的格子在数组里是「跳着」亮的：连续说的是数值差 1，不是位置相邻。",
                "length += 1", pos[nxt][0], marks,
                back="值 +1，下标却往回跳 —— 连续跟位置无关")

        tail = x + length
        if length > best:
            best, best_vals = length, list(seq)
            note = "刷新纪录：目前最长的一段是 %s（长度 %d）。" % (_fmt(best_vals), best)
        else:
            note = "这一段长度 %d，没能超过当前最好的 %d。" % (length, best)
        seg = "只有 %d 一个数" % x if length == 1 else "是 %s" % _fmt(seq)
        yield emit(
            "%d 不在集合里 → 到头了。这一段%s，长度 %d。" % (tail, seg, length),
            note,
            "best = max(best, length)", pos[seq[-1]][0], marks)

    winner = []
    for v in best_vals:
        winner.extend(pos[v])
    yield emit(
        "扫完了：最长连续序列是 %s，长度 %d。外层只看了 %d 个数，while 一共只向右走了 "
        "%d 步 —— 加起来不超过 2n，所以是 O(n)。" % (_fmt(best_vals), best, checked, walked),
        "每个数最多被碰到两次：外层看它一次，它所在序列的起点踩它一次。",
        "return best", winner[0], winner,
        dropped=[k for k in range(n) if k not in winner],
        back="回到最长这段的开头")


def trace_sort(nums):
    """对照轨道：排序 + 一趟扫描。

    排序过程用**插入排序**摊开来画（结果和 `sorted()` 完全一致，同样是 O(n²)→O(n log n)
    那一档的比较排序）；`SolutionSort` 里写的是一句 `sorted(nums)`，
    动画只是把它内部做的事展开给你看。
    """
    a = list(nums)
    n = len(a)

    if n == 0:
        yield {
            "values": [],
            "label": "空数组：if not nums 直接返回 0，连排序都不用排。",
            "note": "这一版必须显式处理空数组 —— 因为 best 的初值是 1。",
            "vars": {"比较次数": 0, "length": 0, "best": 0},
            "codeLine": "if not nums:",
        }
        return

    cmps = 0
    prev_i = 0

    def emit(label, note, code_line, cur, win=None, marks=None, jump=None, back=None):
        nonlocal prev_i
        frame = {
            "values": list(a),
            "i": cur,
            "label": label,
            "note": note,
            "codeLine": code_line,
            "vars": {"比较次数": cmps, "best": best_holder[0]},
        }
        if win is not None:
            frame["window"] = list(win)
        if marks:
            frame["marks"] = list(marks)
        if jump is not None:
            frame["jump"] = jump
        if cur < prev_i:
            frame["backLabel"] = back or "回到数组左边继续插"
        prev_i = cur
        return frame

    best_holder = [0]     # emit 要读，但排序阶段还没有 best，先占个位

    yield emit(
        "排序之前：%s。这一版的第一步是 sorted(nums) —— 动画改用插入排序把过程摊开画，"
        "排出来的结果一模一样。" % _fmt(a),
        "排序是 O(n log n)，整个写法做不到 O(n) 的原因就在这一步。",
        "a = sorted(nums)", 0)

    for i in range(1, n):
        j = i
        moved = False
        while j > 0 and a[j - 1] > a[j]:
            cmps += 1
            yield emit(
                "%d 比前面的 %d 小 → 往前插一格。" % (a[j], a[j - 1]),
                "插入排序：每来一个新元素就往已排好的前缀里塞，最坏要一路塞到头。",
                "a = sorted(nums)", j,
                jump={"from": j, "to": j - 1,
                      "label": "%d ↔ %d" % (a[j], a[j - 1])})
            a[j - 1], a[j] = a[j], a[j - 1]
            j -= 1
            moved = True
        cmps += 1
        if not moved:
            yield emit(
                "%d 已经待在该待的位置上，不用动。" % a[i],
                "插入排序在「基本有序」的输入上很快，但最坏（完全逆序）是 O(n²)。",
                "a = sorted(nums)", i)

    yield emit(
        "排序结束：%s，一共比较了 %d 次。接下来一趟扫描数连续段。" % (_fmt(a), cmps),
        "排好之后同一段连续序列一定挨在一起，这是扫描法能成立的前提。",
        "a = sorted(nums)", n - 1)

    best_holder[0] = 1
    length = 1
    start = 0
    best_span = (0, 0)

    for i in range(1, n):
        if a[i] == a[i - 1]:
            cmps += 1
            yield emit(
                "a[%d] = a[%d] = %d，是重复值 → 既不打断也不延长，当前段还是 %s。"
                % (i, i - 1, a[i], _fmt(a[start:i + 1])),
                "这一支最容易漏：漏了会把 [1,2,2,3] 数成长度 4，正确答案是 3。",
                "continue", i, win=[start, i])
            continue

        cmps += 1
        if a[i] == a[i - 1] + 1:
            length += 1
            yield emit(
                "a[%d] = %d，正好比 a[%d] = %d 大 1 → 当前段延长到 %s，长度 %d。"
                % (i, a[i], i - 1, a[i - 1], _fmt(a[start:i + 1]), length),
                "托架就是当前这一段连续区间 [start, i]。",
                "length += 1", i, win=[start, i])
        else:
            length = 1
            start = i
            yield emit(
                "a[%d] = %d 和 a[%d] = %d 差得不止 1 → 段断了，托架从 %d 重新开始。"
                % (i, a[i], i - 1, a[i - 1], i),
                "断了之后 length 必须归 1，忘了归零是这版最常见的 bug。",
                "else:", i, win=[start, i])

        if length > best_holder[0]:
            best_holder[0] = length
            best_span = (start, i)

    lo, hi = best_span
    span = hi - lo + 1
    dup = ("" if span == best_holder[0] else
           "（这 %d 格里有重复值，不同的数只有 %d 个 —— 重复不额外计数）"
           % (span, best_holder[0]))
    yield {
        "values": list(a),
        "i": hi,
        "marks": list(range(lo, hi + 1)),
        "dropped": [k for k in range(n) if not lo <= k <= hi],
        "label": "扫完了：最长的一段是 %s，长度 %d。排序花了 %d 次比较，"
                 "扫描只花了 n-1 次。" % (_fmt(list(dict.fromkeys(a[lo:hi + 1]))),
                                          best_holder[0], cmps),
        "note": "描边格 = 最长连续序列%s；虚线格 = 其余元素。排好之后它必然是"
                "「连续的一整块」，而哈希集合那一版根本不需要把它们排到一起 —— "
                "代价是 O(n log n) 的排序，不满足题目要求。" % dup,
        "vars": {"比较次数": cmps, "best": best_holder[0]},
        "codeLine": "return best",
    }


def trace_expand_all(nums):
    """对照轨道：少了起点判断，每个数都往两边摸。逐帧如实画出重复劳动。"""
    pos = _positions(nums)
    n = len(nums)
    pool = set(nums)
    order = list(dict.fromkeys(nums))

    if n == 0:
        yield {
            "values": [],
            "label": "空数组：循环一次都不进，best = 0。",
            "note": "这一版在空数组上和推荐写法没有区别。",
            "vars": {"轮数": 0, "摸过的步数": 0, "best": 0},
            "codeLine": "pool = set(nums)",
        }
        return

    best = 0
    best_vals = []
    rounds = 0
    walked = 0
    state = {"prev_i": 0}

    def emit(label, note, code_line, cur, marks, back=None):
        frame = {
            "i": cur,
            "marks": list(marks),
            "label": label,
            "note": note,
            "codeLine": code_line,
            "vars": {
                "轮数": rounds,
                "摸过的步数": walked,
                "best": best,
            },
        }
        if cur < state["prev_i"]:
            frame["backLabel"] = back or "换下一个数继续摸"
        state["prev_i"] = cur
        return frame

    yield emit(
        "开局：集合建得一模一样，但这一版没有 if x - 1 in pool: continue 那两行 —— "
        "于是每个数都要往左右各摸一遍。",
        "答案不会错，错的是步数：一段长 L 的序列会被摸 L 遍。",
        "pool = set(nums)", 0, list(range(n)))

    for x in order:
        rounds += 1
        lo = hi = x
        marks = list(pos[x])
        round_walked = 0

        yield emit(
            "第 %d 轮：从 %d 出发，先往左摸到这段的头。" % (rounds, x),
            "推荐写法在这里会先问一句「%d 在不在集合里」，一句话就能跳过整轮。" % (x - 1),
            "lo = hi = x", pos[x][0], marks)

        while lo - 1 in pool:
            lo -= 1
            walked += 1
            round_walked += 1
            marks = list(pos[lo]) + marks
            yield emit(
                "%d 在集合里 → 左端点挪到 %d。" % (lo, lo),
                "这一段刚才已经被别的起点摸过了，现在又摸一遍 —— 纯粹的重复劳动。",
                "lo -= 1", pos[lo][0], marks,
                back="往左摸：值 -1")

        while hi + 1 in pool:
            hi += 1
            walked += 1
            round_walked += 1
            marks.extend(pos[hi])
            yield emit(
                "%d 在集合里 → 右端点挪到 %d。" % (hi, hi),
                "往右摸同样要把整段重走一遍。",
                "hi += 1", pos[hi][0], marks,
                back="往右摸：值 +1，下标却可能往回跳")

        length = hi - lo + 1
        if length > best:
            best = length
            best_vals = list(range(lo, hi + 1))
        yield emit(
            "%d 和 %d 都不在集合里 → 这一轮到头：完整区间 [%d, %d]，长度 %d，"
            "本轮摸了 %d 步，累计 %d 步。" % (lo - 1, hi + 1, lo, hi, length,
                                              round_walked, walked),
            "同样的 [%d, %d] 会被这段里的每一个数各摸一遍 —— 这就是 O(n²) 的来历。"
            % (lo, hi),
            "best = max(best, hi - lo + 1)", pos[hi][0], marks)

    winner = []
    for v in best_vals:
        winner.extend(pos.get(v, []))
    yield emit(
        "摸完了：答案是 %d（%s），但一共摸了 %d 步、跑了 %d 轮。"
        "推荐写法同样跑 %d 轮，内层却只走了 %d 步 —— %d 比 %d，"
        "这就是那两行起点判断的价值。"
        % (best, _fmt(best_vals), walked, rounds, rounds, best - 1, walked, best - 1),
        "数组里全是 1..n 这种大连续段时，这个差距会从「几倍」变成「几个数量级」。",
        "return best", winner[0] if winner else 0, winner,
        back="回到最长这段的开头")


def _self_test() -> None:
    import random
    random.seed(128)

    def brute(nums):
        """独立暴力解：直接拿 list 当查找表，从每个数往后一个个数。

        故意不复用上面任何一种写法的代码路径（用 `in list` 而不是 set），
        这样才真能对拍出 bug。O(n³)，只在小数据上跑。
        """
        best = 0
        for x in nums:
            length, cur = 0, x
            while cur in nums:
                length += 1
                cur += 1
            if length > best:
                best = length
        return best

    sols = (Solution(), SolutionSort(), SolutionExpandAll())

    edges = [
        [], [0], [7], [1, 1], [1, 1, 1, 1], [1, 2], [2, 1],
        [100, 4, 200, 1, 3, 2],                       # 官方样例 1 → 4
        [0, 3, 7, 2, 5, 8, 4, 6, 0, 1],               # 官方样例 2（带重复）→ 9
        [-1, 0, 1, 2, -2, -3],                        # 负数
        [10, 9, 8, 7, 6, 5],                          # 逆序
        [1, 3, 5, 7, 9],                              # 全不相邻 → 1
        [2, 2, 3, 3, 4, 4],                           # 成对重复 → 3
        [5, 1, 4, 2, 7, 6, 3, 2],                     # 一整段 + 一个重复 → 7
        [2147483646, 2147483647, -2147483648, -2147483647],   # 值域两端
    ]
    for nums in edges:
        want = brute(nums)
        for sol in sols:
            got = sol.longestConsecutive(list(nums))
            assert got == want, "nums=%r 期望 %r，%s 却得到 %r" % (
                nums, want, type(sol).__name__, got)
    print("[ok] %d 组边界用例全部通过（三种写法 + 独立暴力解）" % len(edges))

    for _ in range(3000):
        nums = [random.randint(-15, 15) for _ in range(random.randint(0, 12))]
        want = brute(nums)
        for sol in sols:
            got = sol.longestConsecutive(list(nums))
            assert got == want, "nums=%r 期望 %r，%s 却得到 %r" % (
                nums, want, type(sol).__name__, got)
    print("[ok] 3000 组随机用例，三种写法都与独立暴力解一致")

    # 题目没说要原地，输入数组不该被改动
    for nums in edges:
        snapshot = list(nums)
        for sol in sols:
            sol.longestConsecutive(nums)
            assert nums == snapshot, "%s 改动了输入数组" % type(sol).__name__
    print("[ok] 三种写法都没有改动传入的数组")

    # 动图终点必须 == 代码答案，而且帧里的下标一个都不能越界
    traces = (trace, trace_sort, trace_expand_all)
    samples = list(edges)
    for _ in range(400):
        samples.append([random.randint(-8, 8) for _ in range(random.randint(0, 10))])

    for nums in samples:
        want = Solution().longestConsecutive(list(nums))
        for fn in traces:
            frames = list(fn(list(nums)))
            assert frames, "%s 在 nums=%r 上一帧都没产出" % (fn.__name__, nums)
            got = frames[-1]["vars"]["best"]
            assert got == want, "%s 在 nums=%r 上动图终点是 %r，代码答案是 %r" % (
                fn.__name__, nums, got, want)
            for f in frames:
                for key in ("marks", "dropped"):
                    for k in f.get(key) or []:
                        assert 0 <= k < n_of(nums), "%s 帧里 %s 下标越界：%r" % (
                            fn.__name__, key, f)
                if f.get("window"):
                    lo, hi = f["window"]
                    assert 0 <= lo <= hi < n_of(nums), "%s 帧里 window 越界：%r" % (
                        fn.__name__, f)
                if f.get("i") is not None:
                    assert 0 <= f["i"] < n_of(nums), "%s 帧里 i 越界：%r" % (fn.__name__, f)
                if f.get("values") is not None:
                    assert len(f["values"]) == len(nums), "%s 帧里 values 长度不对" % fn.__name__
                if f.get("jump"):
                    for key in ("from", "to"):
                        assert 0 <= f["jump"][key] < n_of(nums), "%s 帧里 jump 越界" % fn.__name__
    print("[ok] %d 组输入 × 3 条轨道：动图终点都与代码答案一致，且没有越界下标" % len(samples))

    # 推荐写法的步数必须是线性的：总步数 ≤ 2n（外层 n 次 + 扩展至多 n 次）
    for m in (10, 50, 200):
        nums = list(range(m))
        random.shuffle(nums)
        frames = list(trace(nums))
        assert len(frames) <= 2 * m + 3, "n=%d 时推荐写法用了 %d 帧，不是线性" % (
            m, len(frames))
        naive = list(trace_expand_all(nums))
        assert len(naive) > len(frames) * 3, \
            "n=%d 时对照写法的步数优势不明显（%d vs %d）" % (m, len(naive), len(frames))
    print("[ok] 推荐写法的帧数始终 ≤ 2n+3，而无起点判断那版在长连续段上被拉开 3 倍以上")


def n_of(nums):
    """自测里用的小工具：帧下标的合法上界。空数组时返回 1，避免 0 <= k < 0 恒假。"""
    return len(nums) or 1


if __name__ == "__main__":
    _self_test()
