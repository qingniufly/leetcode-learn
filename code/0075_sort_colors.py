"""
LeetCode 75. 颜色分类
Sort Colors

时间复杂度 O(n)，空间复杂度 O(1)，只扫一趟。

题意：数组里只有 0 / 1 / 2 三种值（红、白、蓝），要求**原地**排好序，
      不能调用库的 sort。进阶要求「只扫描一趟 + 常数空间」。

思路（荷兰国旗 Dutch National Flag）
    三个指针把数组切成四段，扫描全程都维持这个不变式：

        [0, low)      全是 0   —— 已归位
        [low, i)      全是 1   —— 已归位
        [i, high]     未知区   —— 还没看过
        (high, n-1]   全是 2   —— 已归位

    i 从左往右一口一口吃掉未知区，每看一格只有三种情况：
    · nums[i] == 0 → 和 low 交换，low += 1、i += 1
    · nums[i] == 1 → 就地留下，i += 1
    · nums[i] == 2 → 和 high 交换，high -= 1，**i 不动**

    「i 到底动不动」是这题唯一的难点：
    · 和 low 换过来的元素来自 [low, i) 这段「已经看过的 1」（i == low 时就是它自己），
      不用再检查，所以 i 可以跟着前进；
    · 和 high 换过来的元素来自未知区的最右端，可能是 0、1、2 里的任何一个，
      必须留在原地再看一遍 —— i 一旦跨过去，这个元素就永远没人管了。

    循环条件也必须是 `i <= high`：high 右边全是归位的 2，
    写成 `i < len(nums)` 会把已经排好的 2 再拿去和 high 交换，把中间的 1 又打乱。

三种写法
    · Solution              —— 荷兰国旗三指针，一趟 + 原地交换，O(n) / O(1)，推荐提交
    · SolutionCounting      —— 对照：计数排序，先数个数再覆写。能过，但要扫两趟，
                               而且是「重写」不是「交换」，不满足进阶要求
    · SolutionAlwaysAdvance —— ❌ 经典错误：和 high 交换之后也让 i 前进。
                               在官方样例 [2,0,2,1,1,0] 上侥幸能过，
                               换成 [2,0,2,1,0,1] 立刻排错 —— 动画里能看见那个 0 被跨过去
"""


class Solution:
    """荷兰国旗三指针：一趟扫描 + 原地交换，O(n) 时间、O(1) 空间。"""

    def sortColors(self, nums: list[int]) -> None:
        low, i, high = 0, 0, len(nums) - 1
        while i <= high:
            if nums[i] == 0:
                nums[i], nums[low] = nums[low], nums[i]
                low += 1
                i += 1
            elif nums[i] == 2:
                nums[i], nums[high] = nums[high], nums[i]
                high -= 1          # i 不动：从 high 换过来的还没检查过
            else:
                i += 1             # 1 就地留在中间


class SolutionCounting:
    """对照写法：计数排序（两趟）。能过，但不是「一趟」，而且是覆写而非交换。

    只有 3 种取值时计数排序非常划算：第一趟数出 0/1/2 各有多少个，
    第二趟按 0…0、1…1、2…2 的顺序把数组重写一遍。时间 O(n)、空间 O(1)
    （计数数组长度固定为 3，与 n 无关）。

    它的短板：
    · 要扫**两**趟，不满足题目的进阶要求
    · 是「按值覆写」而不是「移动元素」——元素本身的身份丢了，
      如果格子里放的是对象（比如带编号的球），同色之间的相对顺序会被抹平
    · 取值种类一多（k 种颜色），计数数组就要 O(k)，
      而荷兰国旗那套「三路 partition」只能处理 3 种，得换成 k-1 次 partition
    """

    def sortColors(self, nums: list[int]) -> None:
        counts = [0, 0, 0]
        for v in nums:
            counts[v] += 1
        k = 0
        for color in range(3):
            for _ in range(counts[color]):
                nums[k] = color
                k += 1


class SolutionAlwaysAdvance:
    """❌ 经典错误：三种情况都让 i 前进（和 high 交换完也 ++）。

    错在哪：
        与 low 交换过来的元素来自 [low, i) —— 那段是**已经检查过**的 1，
        所以 i 跟着前进是安全的；
        与 high 交换过来的元素来自 (high, n-1] 的**左邻**，属于未知区，
        可能是 0、1、2 里的任何一个，必须留在 i 上再看一遍。
        i 一旦跨过去，那个元素就再也没人管了：一个 0 被永久留在了中段。

    最阴的地方是它**能通过官方样例**：[2,0,2,1,1,0] 上从 high 换过来的恰好都是 1，
    看不出错；把最后两位换成 [2,0,2,1,0,1]，换过来的是个 0，结果立刻排错。
    """

    def sortColors(self, nums: list[int]) -> None:
        low, i, high = 0, 0, len(nums) - 1
        while i <= high:
            if nums[i] == 0:
                nums[i], nums[low] = nums[low], nums[i]
                low += 1
            elif nums[i] == 2:
                nums[i], nums[high] = nums[high], nums[i]
                high -= 1
            i += 1                 # ← bug：和 high 换完不该前进


# ======================================================================
# 动画轨迹：tools/build.py 会把它序列化成前端可播放的帧
# ======================================================================


def trace(nums):
    """荷兰国旗：逐帧展示三个指针、四段区间和每一次原地交换。

    帧里带的 `values` 是「这一时刻数组的真实内容」——格子文字会跟着交换一起变，
    所以看到的每一步都是 sortColors 真跑出来的状态。
    """
    a = list(nums)
    n = len(a)
    low, i, high = 0, 0, n - 1
    swaps = 0

    if n == 0:
        yield {
            "values": [],
            "label": "空数组：`while i <= high` 一次都不进，直接返回。",
            "note": "low = 0、i = 0、high = -1，循环条件 0 <= -1 不成立。",
            "vars": {"low": 0, "i": 0, "high": -1, "swaps": 0},
            "codeLine": "while i <= high:",
        }
        return

    def emit(label, note, code_line, cur, win, jump=None):
        """拼一帧。cur = 高亮的格子；win = 未知区 [i, high]，未知区空了传 None。

        已归位的格子（marks）由 win 推出来：i 左边全是排好的 0/1，
        high 右边全是排好的 2 —— 正好是四段区间里的「已知」部分。
        """
        # cur 可能等于 n（最后一个元素刚好归位、i 走出数组），
        # 但渲染器会用 frame.i 去索引格子，所以钳到最后一格，真实值看 vars 面板
        frame = {
            "values": list(a),
            "i": min(cur, n - 1),
            "label": label,
            "note": note,
            "codeLine": code_line,
            "vars": {"low": low, "i": i, "high": high, "swaps": swaps},
        }
        if win is None:
            frame["marks"] = list(range(n))
        else:
            frame["window"] = list(win)
            frame["bracketLabels"] = ["i = %d" % win[0], "high = %d" % win[1]]
            frame["marks"] = list(range(0, win[0])) + list(range(win[1] + 1, n))
        if jump is not None:
            frame["jump"] = jump
        return frame

    yield emit(
        "开局：low = i = 0、high = %d，整段 [0, %d] 都是未知区，还没有格子归位。" % (high, high),
        "不变式：[0,low) 全是 0，[low,i) 全是 1，[i,high] 未知，(high,n-1] 全是 2。",
        "low, i, high = 0, 0, len(nums) - 1", i, [i, high])

    while i <= high:
        v = a[i]
        win_after = lambda: [i, high] if i <= high else None   # noqa: E731  每帧现算未知区

        if v == 0:
            old_i, old_low = i, low
            if old_i == old_low:
                # 自己跟自己换：数组不动，只是两个指针一起往前走
                low += 1
                i += 1
                yield emit(
                    "nums[%d] = 0（红），而此刻 i == low == %d：交换是自己跟自己换，数组一动不动。"
                    "low 和 i 一起前进到 %d，0 区变成 [0, %d)。" % (old_i, old_low, i, low),
                    "换过来的就是它自己，不用再检查，所以 i 前进是安全的。",
                    "nums[i], nums[low] = nums[low], nums[i]", i, win_after())
                continue

            yield emit(
                "nums[%d] = 0（红）→ 和 low = %d 交换，把这个 0 甩到 0 区的末尾。" % (old_i, old_low),
                "从 low 换过来的一定是已经看过的 1（[low, i) 那段），所以交换完 i 可以放心前进。",
                "if nums[i] == 0:", old_i, [old_i, high],
                {"from": old_i, "to": old_low, "label": "交换 %d ↔ %d" % (old_i, old_low)})
            a[old_i], a[old_low] = a[old_low], a[old_i]
            swaps += 1
            low += 1
            i += 1
            yield emit(
                "交换完成：0 区变成 [0, %d)，1 区变成 [%d, %d)，i 前进到 %d。" % (low, low, i, i),
                "和 high 交换不一样 —— 这里 i 是**可以**前进的。",
                "low += 1", i, win_after())

        elif v == 2:
            old_i, old_high = i, high
            if old_i == old_high:
                high -= 1
                yield emit(
                    "nums[%d] = 2（蓝）：此时 i == high，交换是自己跟自己换，"
                    "2 区直接长大到 (%d, %d]。" % (old_i, high, n - 1),
                    "high -= 1，i 保持不动 —— 但未知区已经空了，循环下一轮就结束。",
                    "nums[i], nums[high] = nums[high], nums[i]", old_i, win_after())
                continue

            yield emit(
                "nums[%d] = 2（蓝）→ 和 high = %d 交换，把这个 2 甩到 2 区的开头。" % (old_i, old_high),
                "high 那边是未知区的最右端，换过来的东西还没检查过。",
                "elif nums[i] == 2:", old_i, [old_i, high],
                {"from": old_i, "to": old_high, "label": "交换 %d ↔ %d" % (old_i, old_high)})
            a[old_i], a[old_high] = a[old_high], a[old_i]
            swaps += 1
            high -= 1
            nxt = a[old_i]
            yield emit(
                "交换完成：high 退到 %d，**i 仍停在 %d** —— 换过来的是个 %d，还得再看一遍。"
                % (high, old_i, nxt) if nxt != 1 else
                "交换完成：high 退到 %d，**i 仍停在 %d** —— 换过来的是个 1，下一轮会就地留下。"
                % (high, old_i),
                "i 不动是这题的命门：换过来的可能是 0、1、2 里的任何一个。",
                "high -= 1", old_i, win_after())

        else:
            old_i = i
            i += 1
            yield emit(
                "nums[%d] = 1（白）：正好属于中间那段，就地留下，i 前进到 %d，1 区变成 [%d, %d)。"
                % (old_i, i, low, i),
                "不用交换 —— 1 区是靠 i 前进「顺带」长大的。",
                "1 就地留在中间", i, win_after())

    yield emit(
        "循环结束（i = %d > high = %d，未知区已空）：数组排成 %s，一共交换 %d 次。"
        % (i, high, "".join(str(x) for x in a), swaps),
        "整趟只扫了一遍：每个格子最多被 i 看一次、被 high 看一次。",
        "while i <= high:", i, None)


def trace_always_advance(nums):
    """错误写法的轨迹：每帧都如实画出「i 又前进了一格」，最后一帧给出对拍结论。"""
    a = list(nums)
    n = len(a)
    low, i, high = 0, 0, n - 1
    skipped = []          # 被 i 跨过去、再也没人检查的下标

    if n == 0:
        yield {
            "values": [],
            "label": "空数组：循环一次都不进。",
            "note": "这种写法在空数组上和正确写法没区别。",
            "vars": {"low": 0, "i": 0, "high": -1},
            "codeLine": "while i <= high:",
        }
        return

    def emit(label, note, code_line, cur, win, jump=None, dropped=None):
        frame = {
            "values": list(a),
            "i": min(cur, n - 1),
            "label": label,
            "note": note,
            "codeLine": code_line,
            "vars": {"low": low, "i": i, "high": high},
        }
        if win is None:
            marks = list(range(n))
        else:
            frame["window"] = list(win)
            frame["bracketLabels"] = ["i = %d" % win[0], "high = %d" % win[1]]
            marks = list(range(0, win[0])) + list(range(win[1] + 1, n))
        if dropped:
            # dropped 要画成虚线，就不能同时出现在 marks 里（前端 marks 的优先级更高）
            marks = [x for x in marks if x not in dropped]
            frame["dropped"] = list(dropped)
        frame["marks"] = marks
        if jump is not None:
            frame["jump"] = jump
        return frame

    yield emit(
        "开局和正确写法一样：low = i = 0、high = %d。区别只有一处 —— 三种情况都会让 i 前进。" % high,
        "盯着看：和 high 交换之后，换过来的那个元素有没有被再检查一次。",
        "low, i, high = 0, 0, len(nums) - 1", i, [i, high])

    while i <= high:
        v = a[i]
        win_after = lambda: [i, high] if i <= high else None   # noqa: E731

        if v == 0:
            old_i, old_low = i, low
            jump = None if old_i == old_low else {
                "from": old_i, "to": old_low, "label": "交换 %d ↔ %d" % (old_i, old_low)}
            if jump:
                yield emit("nums[%d] = 0 → 和 low = %d 交换。" % (old_i, old_low),
                           "这一步和正确写法完全一样。",
                           "if nums[i] == 0:", old_i, [old_i, high], jump)
            a[old_i], a[old_low] = a[old_low], a[old_i]
            low += 1
            i += 1
            yield emit("low = %d、i = %d：0 交换完 i 前进是**安全**的（换过来的是已检查过的 1）。"
                       % (low, i), "问题只出在 2 那一支。", "i += 1", i, win_after(),
                       dropped=skipped or None)

        elif v == 2:
            old_i, old_high = i, high
            jump = None if old_i == old_high else {
                "from": old_i, "to": old_high, "label": "交换 %d ↔ %d" % (old_i, old_high)}
            yield emit("nums[%d] = 2 → 和 high = %d 交换。" % (old_i, old_high),
                       "high 那边是未知区，换过来的元素还没人看过。",
                       "elif nums[i] == 2:", old_i, [old_i, high], jump,
                       dropped=skipped or None)
            a[old_i], a[old_high] = a[old_high], a[old_i]
            high -= 1
            nxt = a[old_i]
            still_unseen = old_i <= high
            if still_unseen and nxt != 1:
                skipped.append(old_i)
            i += 1
            yield emit(
                "💥 high 退到 %d，可 i 也跟着前进到 %d —— 刚换到下标 %d 的那个 %d 被跨过去了。"
                % (high, i, old_i, nxt) if still_unseen and nxt != 1 else
                "high 退到 %d、i 前进到 %d。这次换过来的是 %d，侥幸没出事。"
                % (high, i, nxt),
                "正确写法在这里必须让 i 停在原地再看一遍。" if still_unseen and nxt != 1
                else "换过来的是 1（或者未知区已空），跨过去也不影响结果 —— bug 被藏住了。",
                "bug：和 high 换完不该前进", i, win_after(), dropped=skipped or None)

        else:
            old_i = i
            i += 1
            yield emit("nums[%d] = 1 → 就地留下，i 前进到 %d。" % (old_i, i),
                       "这一支两种写法一样。", "i += 1", i, win_after(),
                       dropped=skipped or None)

    ok = a == sorted(nums)
    yield emit(
        ("✅ 这次侥幸排对了：%s。" % "".join(map(str, a))) if ok else
        ("❌ 排错了：结果是 %s，正确答案是 %s —— 下标 %s 被 i 跨过去，永远留在了错误的位置。"
         % ("".join(map(str, a)), "".join(map(str, sorted(nums))),
            "、".join(str(x) for x in skipped) or "—")),
        "同一个 bug，官方样例 [2,0,2,1,1,0] 测不出来，换成 [2,0,2,1,0,1] 当场露馅。",
        "while i <= high:", i, None, dropped=skipped or None)


def _self_test() -> None:
    import inspect

    # 独立的暴力解：手写插入排序，不调用 sorted，也不碰被测函数
    def brute(nums):
        out = list(nums)
        for k in range(1, len(out)):
            cur = out[k]
            p = k - 1
            while p >= 0 and out[p] > cur:
                out[p + 1] = out[p]
                p -= 1
            out[p + 1] = cur
        return out

    s = Solution()

    # 1) 边界用例
    cases = [
        [], [0], [2], [1, 0], [2, 1], [0, 0, 0], [1, 1, 1], [2, 2, 2],
        [0, 1, 2], [2, 1, 0], [2, 0, 2, 1, 1, 0], [2, 0, 2, 1, 0, 1],
        [1, 2, 0], [0, 0, 1, 1, 2, 2], [2, 2, 1, 1, 0, 0],
    ]
    for src in cases:
        got = list(src)
        assert s.sortColors(got) is None, "LeetCode 上这个方法不返回值"
        assert got == brute(src), "nums=%r 得到 %r，期望 %r" % (src, got, brute(src))
    print("[ok] 边界用例：空数组 / 单元素 / 全同色 / 已排好 / 完全逆序，全部正确")

    # 2) 与暴力解对拍：穷举长度 0..7 的全部 3 色组合（3^7 = 2187，够密了）
    total = 0
    for n in range(0, 8):
        for mask in range(3 ** n):
            nums, x = [], mask
            for _ in range(n):
                nums.append(x % 3)
                x //= 3
            got = list(nums)
            s.sortColors(got)
            assert got == brute(nums), "nums=%r 得到 %r" % (nums, got)
            total += 1
    print("[ok] 穷举 %d 组 0/1/2 数组，与手写插入排序结果一致" % total)

    # 3) 对照写法：计数排序也是对的
    for src in ([2, 0, 2, 1, 1, 0], [2, 0, 2, 1, 0, 1], [], [1], [2, 2, 0]):
        got = list(src)
        SolutionCounting().sortColors(got)
        assert got == brute(src), "计数排序在 %r 上得到 %r" % (src, got)
    print("[ok] 计数排序（两趟）在所有用例上结果正确")

    # 4) 错误写法：官方样例侥幸过关，换个输入立刻排错
    official = [2, 0, 2, 1, 1, 0]
    got = list(official)
    SolutionAlwaysAdvance().sortColors(got)
    assert got == brute(official), "错误写法在官方样例上居然没蒙对？%r" % got

    variant = [2, 0, 2, 1, 0, 1]
    got = list(variant)
    SolutionAlwaysAdvance().sortColors(got)
    assert got != brute(variant), "错误写法在 %r 上居然对了？" % variant
    assert got == [0, 1, 0, 1, 2, 2], "错误写法的结果和动画里画的不一致：%r" % got
    print("[ok] 错误写法：官方样例 [2,0,2,1,1,0] 蒙对，[2,0,2,1,0,1] 得 %s（正确 %s）"
          % ("".join(map(str, got)), "".join(map(str, brute(variant)))))

    # 5) 动图终点 == 代码答案；且每一帧的下标都不越界
    def check_frames(frames, src, fn_name):
        n = len(src)
        for k, fr in enumerate(frames):
            vals = fr.get("values")
            assert vals is not None and len(vals) == n, "%s 第 %d 帧 values 长度不对" % (fn_name, k)
            assert sorted(vals) == sorted(src), "%s 第 %d 帧把元素弄丢/弄多了：%r" % (fn_name, k, vals)
            if n == 0:
                continue
            assert 0 <= fr["i"] < n, "%s 第 %d 帧 i 越界：%r" % (fn_name, k, fr["i"])
            win = fr.get("window")
            if win is not None:
                assert 0 <= win[0] <= win[1] < n, "%s 第 %d 帧 window 非法：%r" % (fn_name, k, win)
                assert len(fr["bracketLabels"]) == 2, "%s 第 %d 帧缺 bracketLabels" % (fn_name, k)
            for key in ("marks", "dropped"):
                for idx in fr.get(key) or []:
                    assert 0 <= idx < n, "%s 第 %d 帧 %s 越界：%d" % (fn_name, k, key, idx)
            jump = fr.get("jump")
            if jump is not None:
                assert 0 <= jump["from"] < n and 0 <= jump["to"] < n, \
                    "%s 第 %d 帧 jump 越界：%r" % (fn_name, k, jump)
            for v in fr["vars"].values():
                assert isinstance(v, (int, float, str, bool)), \
                    "%s 第 %d 帧 vars 里有非标量：%r" % (fn_name, k, v)

    for src in ([2, 0, 2, 1, 1, 0], [2, 0, 2, 1, 0, 1], [], [0], [2, 1], [1, 2, 0],
                [2, 2, 1, 1, 0, 0], [0, 1, 2, 0, 1, 2], [2, 0, 0, 2, 1, 1]):
        expect = list(src)
        s.sortColors(expect)
        frames = list(trace(src))
        check_frames(frames, src, "trace(%r)" % src)
        assert frames[-1]["values"] == expect, \
            "动图终点 %r 与代码答案 %r 不一致（nums=%r）" % (frames[-1]["values"], expect, src)
        assert len(frames) >= (1 if not src else 2), "nums=%r 的轨迹太短" % src

        wrong = list(src)
        SolutionAlwaysAdvance().sortColors(wrong)
        bad = list(trace_always_advance(src))
        check_frames(bad, src, "trace_always_advance(%r)" % src)
        assert bad[-1]["values"] == wrong, \
            "错误写法动图终点 %r 与它自己的输出 %r 不一致（nums=%r）" % (bad[-1]["values"], wrong, src)
        assert ("排错" in bad[-1]["label"]) == (wrong != expect), \
            "错误写法的结论帧和实际结果对不上（nums=%r）" % src
    print("[ok] 9 组用例：两条轨迹的每一帧下标合法，终点都与代码答案一致")

    # 官方样例上，错误写法的结论帧必须承认自己「侥幸对了」
    lucky = list(trace_always_advance([2, 0, 2, 1, 1, 0]))
    assert "侥幸" in lucky[-1]["label"], "官方样例上应该报告「侥幸排对」"
    busted = list(trace_always_advance([2, 0, 2, 1, 0, 1]))
    assert "排错" in busted[-1]["label"], "变体样例上应该报告「排错了」"
    print("[ok] 错误写法的结论帧：官方样例报「侥幸排对」，变体样例报「排错了」")

    # 6) codeLine 必须能在对应 class 的源码里逐行匹配上，否则页面上不会高亮
    sources = {
        "trace": inspect.getsource(Solution),
        "trace_always_advance": inspect.getsource(SolutionAlwaysAdvance),
    }
    for fn_name, src in ((k, v) for k, v in sources.items()):
        lines = src.splitlines()
        for probe in ([2, 0, 2, 1, 1, 0], [2, 0, 2, 1, 0, 1], [1, 2, 0], [], [0]):
            fn = trace if fn_name == "trace" else trace_always_advance
            for k, fr in enumerate(fn(probe)):
                needle = fr["codeLine"]
                assert any(needle in ln for ln in lines), \
                    "%s(%r) 第 %d 帧的 codeLine 匹配不上源码：%r" % (fn_name, probe, k, needle)
    print("[ok] 两条轨迹的每个 codeLine 都能在对应 class 里找到原文（高亮不会失效）")


if __name__ == "__main__":
    _self_test()
