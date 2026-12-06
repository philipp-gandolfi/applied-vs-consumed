"""Two water quantities that must not be merged.

Applied water: what was put on the field (meters, district deliveries, pump records).
Consumed water: what the crop evapotranspired (ET), as OpenET estimates it per field.
Part of ET is met by rain; the rest, ET of applied water (ETaw), comes from irrigation.
Applied water minus ETaw left the root zone some other way (deep percolation, runoff,
storage change, measurement error). This table cannot tell which, and says so.
"""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

MM_PER_FOOT = 304.8


def acre_feet(mm: float, acres: float) -> float:
    """Depth in millimetres over an area in acres, as a volume in acre-feet."""
    return mm / MM_PER_FOOT * acres


@dataclass(frozen=True)
class Month:
    field: str
    month: str  # YYYY-MM
    acres: float
    applied_af: float  # metered or delivered irrigation water
    et_mm: float  # OpenET-style ensemble ET for the field
    precip_mm: float


@dataclass(frozen=True)
class Field:
    field: str
    acres: float
    applied_af: float
    et_af: float
    rain_used_af: float  # simplification: rain counts up to that month's ET
    etaw_af: float  # ET of applied water = ET minus rain used, never below zero

    @property
    def not_consumed_af(self) -> float:
        """Applied water the crop did not evapotranspire; where it went is not in the table."""
        return self.applied_af - self.etaw_af

    @property
    def consumed_share(self) -> float | None:
        return self.etaw_af / self.applied_af if self.applied_af else None


def read(path: Path) -> list[Month]:
    with path.open(newline="") as handle:
        return [
            Month(
                r["field"],
                r["month"],
                float(r["acres"]),
                float(r["applied_af"]),
                float(r["et_mm"]),
                float(r["precip_mm"]),
            )
            for r in csv.DictReader(handle)
        ]


def by_field(months: list[Month]) -> list[Field]:
    acc: dict[str, list[Month]] = defaultdict(list)
    for m in months:
        acc[m.field].append(m)
    out = []
    for name, rows in sorted(acc.items()):
        acres = rows[0].acres
        if any(r.acres != acres for r in rows):
            raise ValueError(f"field {name}: acreage changes between months")
        et = sum(acre_feet(r.et_mm, acres) for r in rows)
        rain = sum(acre_feet(min(r.precip_mm, r.et_mm), acres) for r in rows)
        etaw = sum(acre_feet(max(r.et_mm - min(r.precip_mm, r.et_mm), 0.0), acres) for r in rows)
        out.append(Field(name, acres, sum(r.applied_af for r in rows), et, rain, etaw))
    return out


def region(fields: list[Field]) -> Field:
    return Field(
        "region",
        sum(f.acres for f in fields),
        sum(f.applied_af for f in fields),
        sum(f.et_af for f in fields),
        sum(f.rain_used_af for f in fields),
        sum(f.etaw_af for f in fields),
    )


def table(fields: list[Field]) -> str:
    head = (
        f"{'Field':<8}{'Acres':>7}{'Applied':>9}{'ET':>8}{'Rain':>7}{'ETaw':>8}"
        f"{'Not consumed':>14}{'ETaw/applied':>14}"
    )
    lines = [head, "acre-feet" + " " * (len(head) - 9)]
    for f in [*fields, region(fields)]:
        share = f"{f.consumed_share:.0%}" if f.consumed_share is not None else "-"
        lines.append(
            f"{f.field:<8}{f.acres:>7,.0f}{f.applied_af:>9,.0f}{f.et_af:>8,.0f}"
            f"{f.rain_used_af:>7,.0f}{f.etaw_af:>8,.0f}{f.not_consumed_af:>14,.0f}{share:>14}"
        )
    return "\n".join(lines)
