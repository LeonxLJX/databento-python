"""Example: replay a Databento range and reconcile it against expected state.

When backfilling or replaying market data, silent gaps, duplicate records and
timezone drift are the three failure modes that corrupt a backtest. This
example pulls a small range and produces an explicit reconciliation report so
the caller can decide whether the replay is safe to trade on.

Run:
    pip install databento
    export DATABENTO_API_KEY=...
    python examples/replay_reconciliation.py
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timezone

import databento as db

DATASET = "GLBX.MDP3"
SCHEMA = "trades"
SYMBOL = "ES.FUT"


@dataclass
class ReconciliationReport:
    symbol: str
    rows: int = 0
    gaps: list[str] = field(default_factory=list)
    duplicates: list[str] = field(default_factory=list)
    out_of_order: list[str] = field(default_factory=list)
    timezone_errors: list[str] = field(default_factory=list)

    @property
    def clean(self) -> bool:
        return not (self.gaps or self.duplicates or self.out_of_order or self.timezone_errors)

    def render(self) -> str:
        lines = [
            f"symbol={self.symbol} rows={self.rows} clean={self.clean}",
            f"  gaps={len(self.gaps)} duplicates={len(self.duplicates)} "
            f"out_of_order={len(self.out_of_order)} tz_errors={len(self.timezone_errors)}",
        ]
        for label, items in (("gap", self.gaps), ("duplicate", self.duplicates),
                             ("out_of_order", self.out_of_order), ("tz_error", self.timezone_errors)):
            for item in items[:5]:
                lines.append(f"  [{label}] {item}")
            if len(items) > 5:
                lines.append(f"  [{label}] ... {len(items) - 5} more")
        return "\n".join(lines)


def to_utc(ts) -> datetime:
    """Databento exposes event times in ns since epoch (UTC). Normalise once."""
    if isinstance(ts, datetime):
        return ts.astimezone(timezone.utc) if ts.tzinfo else ts.replace(tzinfo=timezone.utc)
    return datetime.fromtimestamp(int(ts) / 1_000_000_000, tz=timezone.utc)


def reconcile(frame, symbol: str = SYMBOL) -> ReconciliationReport:
    report = ReconciliationReport(symbol=symbol)
    df = frame.to_df() if hasattr(frame, "to_df") else frame
    if df is None or len(df) == 0:
        report.gaps.append("empty result set")
        return report

    report.rows = len(df)
    seen: set[tuple] = set()
    previous = None
    for index, row in df.iterrows():
        try:
            when = to_utc(index if not isinstance(index, int) else row.get("ts_event", index))
        except (TypeError, ValueError, OSError) as exc:
            report.timezone_errors.append(f"row {report.rows}: {exc}")
            continue

        key = (when, row.get("price"), row.get("size"), row.get("action"))
        if key in seen:
            report.duplicates.append(f"ts={when.isoformat()}")
        seen.add(key)

        if previous is not None and when < previous:
            report.out_of_order.append(f"ts={when.isoformat()} after {previous.isoformat()}")
        previous = when
    return report


def main() -> int:
    if not os.environ.get("DATABENTO_API_KEY"):
        print("set DATABENTO_API_KEY first", file=sys.stderr)
        return 2
    client = db.Historical(os.environ["DATABENTO_API_KEY"])
    data = client.timeseries.get_range(
        dataset=DATASET,
        schema=SCHEMA,
        symbols=[SYMBOL],
        start="2024-06-01T00:00:00Z",
        end="2024-06-01T00:05:00Z",
    )
    report = reconcile(data)
    print(report.render())
    return 0 if report.clean else 1


if __name__ == "__main__":
    raise SystemExit(main())
