import json
import pathlib
import pytest
from roi.model import compute, load_inputs, sensitivity

PRACTICE = str(pathlib.Path(__file__).parent.parent / "inputs" / "practice_inputs.json")


def test_practice_numbers():
    r = compute(load_inputs(PRACTICE))
    assert r["total_cost"] == pytest.approx(6_192_000)
    assert r["value"] == pytest.approx(14_720_000)
    assert r["roi"] == pytest.approx(1.377, abs=0.001)
    assert r["break_even_hours_per_week"] == pytest.approx(0.84, abs=0.01)


def test_no_overage_when_usage_below_allowance():
    i = load_inputs(PRACTICE)
    i["credits_used_per_active_user_month"] = 300
    assert compute(i)["cost_lines"]["AI credit overage"] == 0


def test_sensitivity_corners():
    _, _, grid = sensitivity(load_inputs(PRACTICE))
    assert grid[0][0] == pytest.approx(-0.042, abs=0.001)      # low hours, low adoption -> loss
    assert grid[-1][-1] == pytest.approx(4.235, abs=0.001)


def test_template_refuses_blank_inputs(tmp_path):
    t = json.loads(pathlib.Path(PRACTICE).read_text())
    t["seat_price_per_month"] = None
    p = tmp_path / "t.json"
    p.write_text(json.dumps(t))
    with pytest.raises(ValueError, match="seat_price_per_month"):
        load_inputs(str(p))


def test_percent_must_be_fraction(tmp_path):
    t = json.loads(pathlib.Path(PRACTICE).read_text())
    t["active_share"] = 80
    p = tmp_path / "t.json"
    p.write_text(json.dumps(t))
    with pytest.raises(ValueError, match="fraction"):
        load_inputs(str(p))
