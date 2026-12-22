"""Refresh (ROADMAP step 6): how a gap under way is tracking against what was pushed.

The Fill tab keeps the forecast fitness, fatigue and form for every filler day at push time.
Intervals' wellness history has what actually happened. This module lines the two up and turns
the difference into a suggestion (easier, harder or neither). The user makes the call: the Fill
gaps page has one "rest of the gap" setting, a percent of the planned load, that he sets himself.

Suggestion rules (agreed with the user 2026-12-22):
- easier: actual fitness 3 or more below the forecast, or form reached high risk
- harder: actual fitness 3 or more above the forecast, with form grey or better now
"""

from datetime import timedelta

from fitness import form_value, zone, zone_floor
from planlib import blank, to_date

POINTS = 3  # fitness points ahead or behind before suggesting a change
ADJUST_MIN, ADJUST_MAX, ADJUST_STEP = 70, 130, 5  # the "rest of the gap" setting, % of planned load


def tracking(fill_rows, wellness, tag, today):
    """Forecast beside actual for each past day of the fill tagged `tag`.

    fill_rows: the Fill tab's rows. wellness: Intervals wellness rows ({"id": "YYYY-MM-DD", "ctl",
    "atl"}), ctl/atl at the end of each day. Returns a list sorted by date of
    {"date", "fitness", "fatigue", "form", "actual_fitness", "actual_fatigue", "actual_form"}
    for the days before today where both exist. Form is going into the day, as on the Fill tab.
    """
    well = {str(w.get("id")): w for w in wellness if w.get("ctl") is not None and w.get("atl") is not None}
    out = []
    for r in fill_rows:
        if str(r.get("plan_tag") or "").strip() != tag or blank(r.get("date")) or blank(r.get("fitness")):
            continue
        d = to_date(r["date"])
        now, prev = well.get(d.isoformat()), well.get((d - timedelta(days=1)).isoformat())
        if d >= today or not now or not prev:
            continue
        out.append({"date": d, "fitness": float(r["fitness"]), "fatigue": float(r["fatigue"]),
                    "form": float(r["form"]), "actual_fitness": now["ctl"], "actual_fatigue": now["atl"],
                    "actual_form": prev["ctl"] - prev["atl"]})
    return sorted(out, key=lambda x: x["date"])


def summary(rows):
    """The numbers the page shows: days compared, fitness ahead (+) or behind (-) on the latest day,
    form now and the lowest form, each as the user judges it (absolute below fitness 60)."""
    if not rows:
        return None
    last = rows[-1]
    lows = [(form_value(r["actual_form"], r["actual_fitness"]), r) for r in rows]
    low_value, low_row = min(lows, key=lambda x: x[0])
    return {"days": len(rows), "first": rows[0]["date"], "last": last["date"],
            "fitness_diff": last["actual_fitness"] - last["fitness"],
            "fitness": last["actual_fitness"], "forecast_fitness": last["fitness"],
            "form": form_value(last["actual_form"], last["actual_fitness"]),
            "form_zone": zone(last["actual_form"], last["actual_fitness"]),
            "lowest_form": low_value, "lowest_form_date": low_row["date"],
            "high_risk": low_value <= zone_floor("optimal")}


def suggestion(s):
    """("easier" | "harder" | None, reason in plain words) from a summary."""
    if s is None:
        return None, "Nothing to compare yet."
    diff = s["fitness_diff"]
    if s["high_risk"]:
        return "easier", f"Form reached high risk ({s['lowest_form']:.0f}) on {s['lowest_form_date']:%b %d}."
    if diff <= -POINTS:
        return "easier", f"Fitness is {-diff:.1f} behind the forecast."
    if diff >= POINTS and s["form"] > zone_floor("grey"):
        return "harder", f"Fitness is {diff:.1f} ahead of the forecast and form is {s['form_zone']}."
    if diff >= POINTS:
        return None, (f"Fitness is {diff:.1f} ahead of the forecast, but form is {s['form_zone']}, "
                      "so there's no room to push harder yet.")
    return None, f"On track: fitness is within {POINTS} of the forecast ({diff:+.1f})."
