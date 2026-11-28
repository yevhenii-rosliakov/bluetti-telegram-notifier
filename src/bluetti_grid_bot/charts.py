"""/stats chart: hours without power by day and how often each hour of the day is out.

Rendering is CPU-bound (~100 ms), so callers run it in a thread.
"""

from __future__ import annotations

import io
from collections.abc import Callable, Sequence
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from matplotlib.figure import Figure

from . import stats
from .storage import Outage

# The by-day chart shows at most this many days; bars get unreadable past it.
CHART_DAYS = 31
COLOR = "#e8a33d"
GRID_COLOR = "#dddddd"


def stats_chart(
    outages: Sequence[Outage],
    now: datetime,
    days: int,
    tz: ZoneInfo,
    t: Callable[..., str],
) -> bytes:
    """PNG with two bar charts: hours without power per day, share of days out per hour."""
    shown = min(days, CHART_DAYS)
    per_day = stats.by_day(outages, now, shown, tz)
    per_hour = stats.by_hour(outages, now, days, tz)

    # Figure, not pyplot: no global state, safe to use from a worker thread.
    fig = Figure(figsize=(8, 6.5), dpi=120, layout="constrained")
    top, bottom = fig.subplots(2, 1)

    hours = [total / timedelta(hours=1) for _, total in per_day]
    top.bar(range(len(hours)), hours, color=COLOR)
    top.set_title(t("chart_by_day", days=shown), loc="left")
    top.set_ylabel(t("chart_hours"))
    top.set_ylim(0, max(4.0, max(hours, default=0) * 1.1))
    step = max(1, len(per_day) // 10)
    ticks = list(range(len(per_day) - 1, -1, -step))[::-1]
    top.set_xticks(ticks, [f"{per_day[i][0]:%d.%m}" for i in ticks])

    bottom.bar(range(24), [share * 100 for share in per_hour], color=COLOR, width=0.85)
    bottom.set_title(t("chart_by_hour", days=days), loc="left")
    bottom.set_ylabel("%")
    bottom.set_ylim(0, 100)
    bottom.set_xticks(range(0, 24, 3), [f"{h:02d}:00" for h in range(0, 24, 3)])
    bottom.set_xlim(-0.6, 23.6)

    for ax in (top, bottom):
        ax.grid(axis="y", color=GRID_COLOR)
        ax.set_axisbelow(True)
        ax.spines[["top", "right"]].set_visible(False)

    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    return buf.getvalue()
