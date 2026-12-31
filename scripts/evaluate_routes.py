#!/usr/bin/env python3
"""
Evaluate multi-modal travel routes with full-chain accounting,
anti-negative-optimization (Pareto) pruning, and generalized cost scoring.

Usage:
  python evaluate_routes.py <routes_json_file>
  or import evaluate_routes() directly in Python.
"""

import json
import sys
from typing import Any, Dict, List, Optional


def recommended_max_transfers(distance_km: Optional[float]) -> int:
    """Return distance-based recommended maximum transfers."""
    if distance_km is None:
        return 2
    if distance_km < 1000:
        return 2
    if distance_km <= 2000:
        return 3
    return 4


def _parse_hhmm(value: Optional[str]) -> Optional[int]:
    """Parse 'HH:MM' string to minutes since midnight, returning None if invalid."""
    if not value or not isinstance(value, str) or ":" not in value:
        return None
    parts = value.strip().split(":", 1)
    if len(parts) != 2:
        return None
    try:
        hour, minute = int(parts[0]), int(parts[1])
    except ValueError:
        return None
    if 0 <= hour <= 23 and 0 <= minute <= 59:
        return hour * 60 + minute
    return None


def _is_low_cost_public_transit(leg: Dict[str, Any]) -> bool:
    """Heuristic check for daytime-style metro/bus legs that may not run overnight."""
    if leg.get("verified_open_transit", False):
        return False
    mode_text = f"{leg.get('mode', '')} {leg.get('name', '')}".lower()
    if any(
        k in mode_text
        for k in ("taxi", "cab", "didi", "网约车", "打车", "出租", "专车", "hotel", "住宿", "过夜", "夜班")
    ):
        return False
    cost = float(leg.get("price_cny", 0.0)) + float(leg.get("extra_fee_cny", 0.0))
    return cost <= 15.0 and any(
        k in mode_text for k in ("metro", "subway", "bus", "地铁", "公交", "巴士", "轻轨", "rail")
    )


def _detect_off_hours_warnings(legs: List[Dict[str, Any]]) -> List[str]:
    """Warn when early flights (<08:30) or late arrivals (>22:30 / 00:00-05:30) use cheap daytime transit."""
    warnings: List[str] = []
    for idx, leg in enumerate(legs):
        mode_text = f"{leg.get('mode', '')} {leg.get('name', '')}".lower()
        is_flight = any(k in mode_text for k in ("flight", "air", "航班", "机票", "飞"))
        is_rail = any(k in mode_text for k in ("train", "rail", "hsr", "emu", "高铁", "动车", "普速", "火车"))

        dep_min = _parse_hhmm(leg.get("depart_time"))
        arr_min = _parse_hhmm(leg.get("arrive_time"))

        if is_flight and dep_min is not None and dep_min < 8 * 60 + 30:
            if idx > 0 and _is_low_cost_public_transit(legs[idx - 1]):
                warnings.append(
                    f"Early-morning flight '{leg.get('name', 'flight')}' departs {leg.get('depart_time')} (<08:30): "
                    f"verify first metro/bus hours for '{legs[idx - 1].get('name', 'access leg')}', "
                    "or replace with night taxi / airport hotel cost."
                )

        if (is_flight or is_rail) and arr_min is not None and (arr_min >= 22 * 60 + 30 or arr_min < 5 * 60 + 30):
            if idx + 1 < len(legs) and _is_low_cost_public_transit(legs[idx + 1]):
                warnings.append(
                    f"Late-night arrival '{leg.get('name', 'leg')}' arrives {leg.get('arrive_time')} "
                    f"(outside standard metro hours): verify last-train/night-bus availability for "
                    f"'{legs[idx + 1].get('name', 'egress leg')}', or replace with night taxi / lodging cost."
                )

        if leg.get("off_hours_transit", False):
            warnings.append(
                f"Leg '{leg.get('name', 'unnamed')}' flagged off_hours_transit=true: confirm night taxi or lodging cost is included."
            )
    return warnings


def compute_route_metrics(
    route: Dict[str, Any],
    alpha: float = 30.0,
    transfer_penalty_cny: float = 40.0,
    cross_station_penalty_cny: float = 60.0,
    max_recommended_transfers: int = 2,
    extra_transfer_penalty_cny: float = 100.0,
    passengers: int = 1,
    stopover_mode: bool = False,
) -> Dict[str, Any]:
    """Compute door-to-door cost, lodging offset, duration, wait time, and generalized cost."""
    legs = route.get("legs", [])
    group_size = max(1, int(route.get("passengers", passengers) or 1))
    total_price = 0.0
    total_minutes = 0.0
    total_wait_minutes = 0.0
    max_single_wait_minutes = 0.0
    cross_station_transfers = 0

    for leg in legs:
        leg_cost = float(leg.get("price_cny", 0.0)) + float(
            leg.get("extra_fee_cny", 0.0)
        )
        if leg.get("shared_cost", False):
            leg_cost = leg_cost / group_size
        total_price += leg_cost
        total_minutes += float(leg.get("duration_min", 0.0))
        total_minutes += float(leg.get("buffer_min", 0.0))

        wait = float(leg.get("wait_before_min", 0.0))
        total_wait_minutes += wait
        total_minutes += wait
        if wait > max_single_wait_minutes:
            max_single_wait_minutes = wait

        if leg.get("cross_station_transfer", False):
            cross_station_transfers += 1

    lodging_saving = max(0.0, float(route.get("lodging_saving_cny", 0.0)))
    total_price_rounded = round(total_price, 2)
    effective_price = round(max(0.0, total_price - lodging_saving), 2)

    num_transfers = max(0, len(legs) - 1)
    excess_transfers = max(0, num_transfers - max_recommended_transfers)
    total_hours = round(total_minutes / 60.0, 2)
    total_wait_hours = round(total_wait_minutes / 60.0, 2)
    max_single_wait_hours = round(max_single_wait_minutes / 60.0, 2)

    penalty = (
        num_transfers * transfer_penalty_cny
        + excess_transfers * extra_transfer_penalty_cny
        + cross_station_transfers * cross_station_penalty_cny
    )
    generalized_cost = round(effective_price + alpha * total_hours + penalty, 2)

    transfer_warning: Optional[str] = None
    if excess_transfers > 0:
        transfer_warning = (
            f"High transfer count ({num_transfers} > recommended {max_recommended_transfers}): "
            "verify whether a direct coach, station bus, or through bus covers the middle or tail corridor."
        )

    off_hours_warnings = _detect_off_hours_warnings(legs)

    is_stopover = bool(route.get("allow_stopover", False))
    return {
        "id": route.get("id", "unnamed"),
        "name": route.get("name", "Unnamed Route"),
        "is_direct_baseline": bool(route.get("is_direct_baseline", False)),
        "is_stopover": is_stopover,
        "passengers": group_size,
        "total_price_cny": total_price_rounded,
        "lodging_saving_cny": round(lodging_saving, 2),
        "effective_price_cny": effective_price,
        "total_hours": total_hours,
        "total_wait_hours": total_wait_hours,
        "max_single_wait_hours": max_single_wait_hours,
        "num_transfers": num_transfers,
        "excess_transfers": excess_transfers,
        "cross_station_transfers": cross_station_transfers,
        "transfer_warning": transfer_warning,
        "off_hours_warnings": off_hours_warnings,
        "generalized_cost": generalized_cost,
        "legs": legs,
    }


def evaluate_routes(
    routes: List[Dict[str, Any]],
    alpha: float = 30.0,
    max_single_wait_hours: float = 3.0,
    min_savings_for_long_wait_cny: float = 150.0,
    transfer_penalty_cny: float = 40.0,
    cross_station_penalty_cny: float = 60.0,
    distance_km: Optional[float] = None,
    max_recommended_transfers: Optional[int] = None,
    extra_transfer_penalty_cny: float = 100.0,
    passengers: int = 1,
    stopover_mode: bool = False,
) -> Dict[str, Any]:
    """
    Filter out negative-optimization routes and return Pareto-optimal choices.
    Uses effective_price_cny (= max(0, total_price_cny - lodging_saving_cny)) for scoring & pruning.
    """
    transfer_limit = (
        max_recommended_transfers
        if max_recommended_transfers is not None
        else recommended_max_transfers(distance_km)
    )
    evaluated = [
        compute_route_metrics(
            r,
            alpha=alpha,
            transfer_penalty_cny=transfer_penalty_cny,
            cross_station_penalty_cny=cross_station_penalty_cny,
            max_recommended_transfers=transfer_limit,
            extra_transfer_penalty_cny=extra_transfer_penalty_cny,
            passengers=passengers,
        )
        for r in routes
    ]

    baselines = [r for r in evaluated if r["is_direct_baseline"]]
    kept = []
    pruned = []

    for r in evaluated:
        reasons = []

        if not r["is_direct_baseline"]:
            # 1. Check strict dominance against direct baselines
            for b in baselines:
                if (
                    r["effective_price_cny"] >= b["effective_price_cny"]
                    and r["total_hours"] >= b["total_hours"]
                ):
                    reasons.append(
                        f"Negative optimization: more expensive and slower than direct baseline '{b['name']}' "
                        f"({r['effective_price_cny']} CNY net / {r['total_hours']}h vs "
                        f"{b['effective_price_cny']} CNY net / {b['total_hours']}h)."
                    )
                    break

            # 2. Check excessive single-transfer wait time (skip for intentional stopovers)
            if (
                not stopover_mode
                and not r["is_stopover"]
                and r["max_single_wait_hours"] > max_single_wait_hours
            ):
                best_baseline_price = (
                    min(b["effective_price_cny"] for b in baselines)
                    if baselines
                    else None
                )
                savings = (
                    (best_baseline_price - r["effective_price_cny"])
                    if best_baseline_price is not None
                    else 0.0
                )
                if savings < min_savings_for_long_wait_cny:
                    reasons.append(
                        f"Excessive wait time ({r['max_single_wait_hours']}h > {max_single_wait_hours}h) "
                        f"without sufficient savings ({round(savings, 2)} CNY < {min_savings_for_long_wait_cny} CNY)."
                    )

        if reasons:
            pruned.append({"route": r, "reasons": reasons})
        else:
            kept.append(r)

    # 3. General Pareto pruning among remaining routes
    pareto_kept = []
    for r in kept:
        dominated_by = None
        for other in kept:
            if other["id"] == r["id"]:
                continue
            if (
                other["effective_price_cny"] <= r["effective_price_cny"]
                and other["total_hours"] <= r["total_hours"]
                and (
                    other["effective_price_cny"] < r["effective_price_cny"]
                    or other["total_hours"] < r["total_hours"]
                )
            ):
                dominated_by = other["name"]
                break
        if dominated_by and not r["is_direct_baseline"]:
            pruned.append(
                {
                    "route": r,
                    "reasons": [
                        f"Pareto-dominated by '{dominated_by}' (strictly cheaper net cost and faster)."
                    ],
                }
            )
        else:
            pareto_kept.append(r)

    if not pareto_kept:
        pareto_kept = kept if kept else evaluated

    cheapest = min(
        pareto_kept, key=lambda x: (x["effective_price_cny"], x["total_hours"])
    )
    fastest = min(
        pareto_kept, key=lambda x: (x["total_hours"], x["effective_price_cny"])
    )
    best_value = min(pareto_kept, key=lambda x: x["generalized_cost"])

    return {
        "parameters": {
            "alpha_cny_per_hour": alpha,
            "passengers": max(1, int(passengers or 1)),
            "stopover_mode": bool(stopover_mode),
            "distance_km": distance_km,
            "max_recommended_transfers": transfer_limit,
            "extra_transfer_penalty_cny": extra_transfer_penalty_cny,
            "max_single_wait_hours": max_single_wait_hours,
            "min_savings_for_long_wait_cny": min_savings_for_long_wait_cny,
        },
        "recommendations": {
            "cheapest": cheapest,
            "fastest": fastest,
            "best_value": best_value,
        },
        "pareto_frontier": sorted(pareto_kept, key=lambda x: x["generalized_cost"]),
        "pruned_routes": pruned,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python evaluate_routes.py <routes_json_file>")
        sys.exit(1)

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        payload = json.load(f)

    result = evaluate_routes(
        routes=payload.get("routes", []),
        alpha=float(payload.get("alpha", 30.0)),
        max_single_wait_hours=float(payload.get("max_single_wait_hours", 3.0)),
        min_savings_for_long_wait_cny=float(
            payload.get("min_savings_for_long_wait_cny", 150.0)
        ),
        distance_km=(
            float(payload["distance_km"])
            if payload.get("distance_km") is not None
            else None
        ),
        max_recommended_transfers=(
            int(payload["max_recommended_transfers"])
            if payload.get("max_recommended_transfers") is not None
            else None
        ),
        extra_transfer_penalty_cny=float(
            payload.get("extra_transfer_penalty_cny", 100.0)
        ),
        passengers=int(payload.get("passengers", 1)),
        stopover_mode=bool(payload.get("stopover_mode", False)),
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
