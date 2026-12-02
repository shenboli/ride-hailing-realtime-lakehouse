"""Generate synthetic ride-hailing order events and compute bubble-to-call conversion rate."""

from __future__ import annotations

from collections import defaultdict
import random
from typing import Any


def generate_orders(count: int = 100, seed: int = 42) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    cities = ["合肥", "杭州", "南京", "上海"]
    orders = []
    for oid in range(1, count + 1):
        status = rng.choices([0, 1, 2, 5, 6, 8, 9], weights=[20, 10, 10, 35, 15, 5, 5])[0]
        orders.append(
            {
                "order_id": oid,
                "city": rng.choice(cities),
                "status": status,
                "estimated_amount": round(rng.uniform(15.0, 95.0), 2),
            }
        )
    return orders


def compute_call_conversion_rate(orders: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute platform-wide and per-city bubble-to-call rate (status >= 1 / total)."""
    if not orders:
        return {"platform_rate": 0.0, "by_city": {}}

    city_totals: dict[str, int] = defaultdict(int)
    city_calls: dict[str, int] = defaultdict(int)
    total_calls = 0

    for order in orders:
        city = str(order["city"])
        city_totals[city] += 1
        if int(order["status"]) >= 1:
            total_calls += 1
            city_calls[city] += 1

    by_city = {
        city: round(city_calls[city] / total, 4)
        for city, total in sorted(city_totals.items())
    }
    return {
        "platform_rate": round(total_calls / len(orders), 4),
        "by_city": by_city,
    }


if __name__ == "__main__":
    sample_orders = generate_orders(count=200)
    metrics = compute_call_conversion_rate(sample_orders)
    print(f"Generated {len(sample_orders)} mock orders -> metrics: {metrics}")
