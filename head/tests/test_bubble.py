"""Checks on bubble.py: the 0.75 teardrop, its rounded tip and the rib's foot. The values are those of the approved drawing,
analysis/revision_2026_12_22.json."""
import math, os, sys
import numpy as np
import pytest

HEAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HEAD)
import bubble as B                                              # noqa: E402


def test_teardrop_and_tip_a():
    t = B.tip()
    assert t['outer_tip_y'] == pytest.approx(230.8, abs=0.1)
    assert t['inner_end_y'] == pytest.approx(t['outer_tip_y'] - 6.0, abs=1e-9)
    assert B.outer_r(t['tangent_y']) == pytest.approx(20.0 * math.cos(math.atan(-B.SLOPE)), abs=0.05)   # dome base 35.2
    ys = np.arange(-60.0, 120.0, 0.5); y_max = ys[np.argmax([B.outer_r(y) for y in ys])]
    assert 2 * B.outer_r(y_max) == pytest.approx(250.7, abs=0.3) and abs(y_max) <= 2.0
    assert 2 * B.inner_r(110.0) == pytest.approx(141.1, abs=0.1) and 2 * B.outer_r(110.0) == pytest.approx(154.8, abs=0.2)
    assert B.inner_r(-60.0) >= 75.0 and B.inner_r(t['inner_end_y'] + 0.1) == 0.0


def test_inside_prints_tip_up():            # nowhere does the inner radius grow faster than 45 deg behind the belly
    ys = np.arange(1.0, B.tip()['inner_end_y'], 0.25)           # the inner belly is at Y 0.3, so 1.0 is behind it
    d = np.diff([B.inner_r(y) for y in ys]) / 0.25
    assert d.max() <= 1e-9 and d.min() >= -1.0 - 1e-6


def test_rib_foot_slides_onto_the_smaller_bulb():
    y, r = B.rib_foot()
    assert (y, r) == pytest.approx((-12.0, 123.8), abs=0.3) and y + r == pytest.approx(-14.1 + 125.9, abs=1e-6)


def test_profile_at_scale_one_is_todays_bubble():
    rin, rout, end_in, tip_out = B.profile(1.0, keep=False)
    assert rin(33.3) == pytest.approx(159.1, abs=1e-9)           # a knot of the bulb, unscaled
    assert B.bulb_r(-100.0) == 87.5 and B.bulb_r(300.0) == 87.5
    assert end_in == pytest.approx(tip_out - 6.0, abs=1e-9)
