"""Tests for head_gain.py (the head's boundary-element results turned into gains) and for the switch that puts them in the
crossover model (system.USE_HEAD: on since the refit of 2026-12-25)."""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
HG_JSON = os.path.join(HERE, 'head_gain.json')


def test_import_writes_nothing():
    before = os.path.getmtime(HG_JSON)
    import head_gain
    assert callable(head_gain.main)
    assert os.path.getmtime(HG_JSON) == before


def test_head_switched_on(monkeypatch):
    """on: the head's gains and the box's simulated step are in the model; off (for comparison): the model before it"""
    import system as sy
    assert sy.USE_HEAD is True and sy.HEAD is not None
    assert not np.allclose(sy.head_gain('woofer', 30, 'up'), 1.0)
    assert not np.allclose(sy.box_step('side', 0), sy.baffle_step(sy.WIDTH_M))
    monkeypatch.setattr(sy, 'USE_HEAD', False)
    assert np.allclose(sy.head_gain('woofer', 30, 'up'), 1.0)
    assert np.allclose(sy.box_step('side', 0), sy.baffle_step(sy.WIDTH_M))


def test_head_gain_json_shape():
    g = json.load(open(HG_JSON, encoding='utf-8'))
    assert {'angles_deg', 'dirs', 'woofer', 'tweeter', 'woofer_box'} <= set(g)
    assert set(g['dirs']) == {'side', 'up', 'down'} and len(g['angles_deg']) == 19
