"""
缺失 Bar 检测示例 (Missing Bar Detection Example)

用途：
  在 K 线流中检测缺失的时间槽（gap / missing bar），帮助做回测时补全数据质量校验。

思路：
  1. 按 bar interval 计算理论上应有的时间槽列表；
  2. 把收到的 bars 按 ts_open 对齐，与理论槽做集合差；
  3. 输出缺失的时间槽 + 跨时区边界的疑似异常。

依赖：pandas, pytz (可选)

TODO(后续补全):
  - 接入 databento live/historical 订阅
  - 处理非整点 bar (例如 crypto 市场)
  - 输出 JSON / CSV 报告
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Iterable


def detect_missing_bars(
    bars: list[datetime],
    interval: timedelta,
    start: datetime,
    end: datetime,
) -> list[datetime]:
    """返回 [start, end) 区间内缺失的 bar 开盘时间。"""
    if not bars:
        return []

    expected: set[datetime] = set()
    t = start
    while t < end:
        expected.add(t)
        t += interval

    received = set(bars)
    return sorted(expected - received)


def detect_timezone_boundary_gaps(
    bars: list[datetime],
    tz_name: str = "US/Eastern",
) -> list[datetime]:
    """
    检测 DST / 时区切换边界处的"伪缺失" bar。

    DST 切换那天，某些时间槽根本不存在（spring forward）或重复（fall back），
    单纯用 detect_missing_bars 会把它们误判为缺失。
    这里标记出来让用户做二次判断。
    """
    # skeleton: 占位实现，后续接入 pytz / zoneinfo 后补全
    _ = tz_name
    _ = bars
    return []


# ---------- demo ----------
if __name__ == "__main__":
    from datetime import timezone

    utc = timezone.utc
    start = datetime(2024, 1, 1, 0, 0, tzinfo=utc)
    end = start + timedelta(hours=12)
    interval = timedelta(hours=1)

    # 模拟收到的 bars（故意漏了 03:00 和 07:00）
    received = [start + timedelta(hours=h) for h in range(12) if h not in (3, 7)]

    missing = detect_missing_bars(received, interval, start, end)
    print("缺失 bars:", missing)
