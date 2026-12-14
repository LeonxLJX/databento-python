"""
时区边界 & 缺失 bar 检测测试 (skeleton)

覆盖：
  1. 正常无缺失 bar 应返回空集
  2. 中间缺 1 个 bar 能被检出
  3. DST spring-forward 日，不存在的时间槽应被标记为"伪缺失"
  4. DST fall-back 日，重复的时间槽应被标记
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from examples.missing_bar_detection import detect_missing_bars  # type: ignore


UTC = timezone.utc


class TestDetectMissingBars:
    def test_no_missing_when_complete(self):
        start = datetime(2024, 1, 1, 0, 0, tzinfo=UTC)
        end = start + timedelta(hours=4)
        interval = timedelta(hours=1)
        bars = [start + timedelta(hours=h) for h in range(4)]
        assert detect_missing_bars(bars, interval, start, end) == []

    def test_detect_single_gap(self):
        start = datetime(2024, 1, 1, 0, 0, tzinfo=UTC)
        end = start + timedelta(hours=6)
        interval = timedelta(hours=1)
        bars = [start + timedelta(hours=h) for h in range(6) if h != 2]
        missing = detect_missing_bars(bars, interval, start, end)
        assert missing == [start + timedelta(hours=2)]

    def test_empty_input_returns_all_missing(self):
        start = datetime(2024, 1, 1, 0, 0, tzinfo=UTC)
        end = start + timedelta(hours=3)
        interval = timedelta(hours=1)
        missing = detect_missing_bars([], interval, start, end)
        assert len(missing) == 3


class TestTimezoneBoundary:
    """skeleton: 等 detect_timezone_boundary_gaps 实现后补全断言。"""

    @pytest.mark.skip(reason="skeleton — waiting for zoneinfo wiring")
    def test_dst_spring_forward_no_false_positive(self):
        # 2024-03-10 US/Eastern spring forward: 02:00 不存在
        # 这一天 1h bar 不应该把 02:00 算作"缺失"
        raise NotImplementedError

    @pytest.mark.skip(reason="skeleton — waiting for zoneinfo wiring")
    def test_dst_fall_back_detects_duplicate(self):
        raise NotImplementedError
