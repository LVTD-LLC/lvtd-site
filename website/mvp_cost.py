"""Cost of a first version and its first year. static/js/mvp-cost.js repeats
these formulas so the page can update as people type; a test checks that both
agree."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

RATES = json.loads((Path(__file__).parent / "data" / "mvp_rates.json").read_text())
RATES_CHECKED = date.fromisoformat(RATES["checked"])

# The example the page opens with. The days are made up, and the page says so.
ITEMS = [
    {"name": "Accounts and sign-in", "days": 3, "first": True},
    {"name": "Class timetable", "days": 3, "first": True},
    {"name": "Book or cancel a place", "days": 5, "first": True},
    {"name": "Confirmation emails", "days": 2, "first": True},
    {"name": "Page for the owner to edit classes", "days": 4, "first": True},
    {"name": "Online payment", "days": 5, "first": True},
    {"name": "Server, domain, and backups", "days": 2, "first": True},
    {"name": "Waiting lists", "days": 3, "first": False},
    {"name": "Attendance reports", "days": 4, "first": False},
    {"name": "Phone app", "days": 20, "first": False},
]
EXAMPLE = {
    "first_days": sum(item["days"] for item in ITEMS if item["first"]),
    "later_days": sum(item["days"] for item in ITEMS if not item["first"]),
    "rate": 137,
    "hours": 8,
    "extra": 25,
    "changes": 2,
    "fixed": 41,
}


def estimate(job: dict) -> dict[str, float]:
    """Dollars for the first version, the year after it, and the "later" list."""
    day = job["rate"] * job["hours"]
    with_extra = 1 + job["extra"] / 100
    build = job["first_days"] * day
    extra = build * job["extra"] / 100
    changes = job["changes"] * 12 * day
    running = job["fixed"] * 12
    return {
        "build": build,
        "extra": extra,
        "changes": changes,
        "running": running,
        "first_version": build + extra,
        "total": build + extra + changes + running,
        "later": job["later_days"] * day * with_extra,
        "days": job["first_days"] * with_extra,
    }


def example() -> dict[str, object]:
    """Numbers for the first page load and for the worked example in the text."""
    result = estimate(EXAMPLE)
    no_payment = {**EXAMPLE, "first_days": EXAMPLE["first_days"] - 5}
    return {
        "items": ITEMS,
        "job": EXAMPLE,
        "result": result,
        "weeks": result["days"] / 5,
        "after_share": 100 * (result["changes"] + result["running"]) / result["total"],
        "payment_saving": result["first_version"]
        - estimate(no_payment)["first_version"],
        "bars": [
            (key, label, result[key], 100 * result[key] / result["total"])
            for key, label in (
                ("build", "Building the first version"),
                ("extra", "Extra for surprises"),
                ("changes", "Changes after launch"),
                ("running", "Hosting and tools"),
            )
        ],
        "rates": [
            {**entry, **estimate({**EXAMPLE, "rate": entry["hourly"]})}
            for entry in RATES["rates"]
        ],
    }
