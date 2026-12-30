"""Running costs for an AI agent. static/js/agent-cost.js repeats these formulas
so the page can update as people type; a test checks that both agree."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

PRICES = json.loads((Path(__file__).parent / "data" / "agent_prices.json").read_text())
PRICES_CHECKED = date.fromisoformat(PRICES["checked"])
MODELS = {model["id"]: model for model in PRICES["models"]}

# The example the page opens with: sorting customer emails and drafting replies.
EXAMPLE_MODEL = "claude-sonnet-5-6"
EXAMPLE = {
    "runs": 300,
    "steps": 12,
    "start": 15000,
    "added": 1500,
    "written": 400,
    "hand": 8,
    "check": 2,
    "redo": 5,
    "rate": 30,
    "fixed": 20,
}


def run_cost(model: dict, job: dict, cache: bool = True) -> float:
    """Dollars for one run. Each step sends everything so far back to the model."""
    grows = job["added"] + job["written"]
    total = 0.0
    for step in range(job["steps"]):
        context = job["start"] + step * grows
        prices = model["prices"]
        if model.get("long_over") and context > model["long_over"]:
            prices = model["long_prices"]
        if cache:
            new = grows if step else job["start"]
            total += (context - new) * prices["read"] + new * prices["write"]
        else:
            total += context * prices["input"]
        total += job["written"] * prices["output"]
    return total / 1_000_000


def month(run: float, job: dict) -> dict[str, float | None]:
    """Dollars a month for the agent and for the same work done by hand."""
    per_minute = job["rate"] / 60
    by_hand = job["runs"] * job["hand"] * per_minute
    model = run * job["runs"]
    check = job["runs"] * job["check"] * per_minute
    redo = by_hand * job["redo"] / 100
    left_for_checks = by_hand - model - redo - job["fixed"]
    paid_minutes = job["runs"] * per_minute
    return {
        "run": run,
        "model": model,
        "check": check,
        "redo": redo,
        "fixed": job["fixed"],
        "agent": model + check + redo + job["fixed"],
        "by_hand": by_hand,
        "break_even": left_for_checks / paid_minutes if paid_minutes else None,
    }


def example() -> dict[str, object]:
    """Numbers for the first page load and for the worked example in the text."""
    model = MODELS[EXAMPLE_MODEL]
    run = run_cost(model, EXAMPLE)
    result = month(run, EXAMPLE)
    double = {**EXAMPLE, "steps": EXAMPLE["steps"] * 2}
    return {
        "job": EXAMPLE,
        "model_id": EXAMPLE_MODEL,
        "model_name": model["name"],
        "result": result,
        "difference": result["by_hand"] - result["agent"],
        "people_share": 100 * (result["check"] + result["redo"]) / result["agent"],
        "uncached_run": run_cost(model, EXAMPLE, cache=False),
        "uncached_double": run_cost(model, double, cache=False),
        "cached_double": run_cost(model, double),
        "bars": [
            (key, label, result[key], 100 * result[key] / result["agent"])
            for key, label in (
                ("model", "AI model"),
                ("check", "Checking"),
                ("redo", "Redoing"),
                ("fixed", "Hosting and tools"),
            )
        ],
        "models": [
            {
                **entry,
                # Two decimals, or three when the price needs them ($0.125).
                "write_price": f"{entry['prices']['write']:.3f}".removesuffix("0"),
                "cached": run_cost(entry, EXAMPLE) * EXAMPLE["runs"],
                "uncached": run_cost(entry, EXAMPLE, cache=False) * EXAMPLE["runs"],
            }
            for entry in MODELS.values()
        ],
    }
