from datetime import date, datetime, timedelta

from refresh import suggestion, summary, tracking

TODAY = date(2027, 1, 3)
START = date(2026, 12, 18)


def fill_rows(tag="fill-2026-11-27", fitness=40.0, form=-5.0):
    return [{"plan_tag": tag, "date": datetime.combine(START + timedelta(days=k), datetime.min.time()),
             "workout_id": "EASY-3MI", "load": 40, "note": "easy", "fitness": fitness + 0.2 * k,
             "fatigue": 45.0, "form": form} for k in range(30)]


def wellness(fitness=40.0, fatigue=45.0, step=0.2):
    return [{"id": (START - timedelta(days=1) + timedelta(days=k)).isoformat(),
             "ctl": fitness + step * (k - 1), "atl": fatigue} for k in range(18)]


def test_tracking_lines_up_past_days_only():
    rows = tracking(fill_rows() + fill_rows(tag="fill-other"), wellness(), "fill-2026-11-27", TODAY)
    assert rows[0]["date"] == START and rows[-1]["date"] == TODAY - timedelta(days=1)  # nothing from today on
    assert len(rows) == (TODAY - START).days
    assert rows[0]["actual_form"] == wellness()[0]["ctl"] - wellness()[0]["atl"]  # form going into the day


def test_on_track_suggests_nothing():
    s = summary(tracking(fill_rows(), wellness(), "fill-2026-11-27", TODAY))
    assert abs(s["fitness_diff"]) < 0.01
    assert suggestion(s)[0] is None and "On track" in suggestion(s)[1]


def test_behind_by_three_suggests_easier():
    s = summary(tracking(fill_rows(), wellness(step=0.0), "fill-2026-11-27", TODAY))
    assert s["fitness_diff"] <= -3
    assert suggestion(s)[0] == "easier"


def test_high_risk_form_suggests_easier_even_on_track():
    s = summary(tracking(fill_rows(), wellness(fatigue=75.0), "fill-2026-11-27", TODAY))
    assert s["high_risk"] and suggestion(s)[0] == "easier"


def test_ahead_with_good_form_suggests_harder():
    s = summary(tracking(fill_rows(), wellness(fatigue=38.0, step=0.4), "fill-2026-11-27", TODAY))
    assert s["fitness_diff"] >= 3 and s["form"] > -10
    assert suggestion(s)[0] == "harder"


def test_ahead_but_tired_suggests_nothing():
    s = summary(tracking(fill_rows(), wellness(fatigue=60.0, step=0.4), "fill-2026-11-27", TODAY))
    assert s["fitness_diff"] >= 3 and s["form"] <= -10 and not s["high_risk"]
    assert suggestion(s)[0] is None


def test_no_saved_forecast():
    assert summary(tracking([], wellness(), "fill-2026-11-27", TODAY)) is None
    assert suggestion(None)[0] is None
