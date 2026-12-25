"""Tests for smoothness.py: the 2026-12-24 study's smoothness score (scratch rim_study/rim_box_eval.py, rim_system.py) ported
into the repository, and the gate that compares the built head with the study's bar (spec section 9)."""
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
BAR = os.path.join(HERE, 'head_bem', 'q_bar.json')


def test_bar_reproduced():
    """the study's S180 on the box scores side 1.10, up 1.03, down 1.52 (spec section 9, the bar)"""
    import smoothness as sm
    q = json.load(open(BAR))['S180_box']
    p = np.array(q['p']['re']) + 1j * np.array(q['p']['im'])
    assert p.shape == (11, 6, 57)
    got = {d: sm.score(p, q['freq_hz'], sm.ANGLES, d) for d in ('side', 'up', 'down')}
    for d, want in (('side', 1.10), ('up', 1.03), ('down', 1.52)):
        s = got[d]
        assert {'window', 'spread', 'off', 'total'} <= set(s)
        assert s['total'] == pytest.approx(s['window'] + s['spread'] + s['off'], abs=1e-12)
        assert s['total'] == pytest.approx(want, abs=0.005), (d, s)


def _bem(up_ripple_db=0.0, step_db=0.0, step_at=None):
    """a head_bem.json made from the bar itself: the 'up' points' level rippled by +-up_ripple_db from one frequency to the next (the
    window's bumps grow upwards only), the woofer's step raised by step_db at 100 Hz, at every point or only at step_at, one
    (direction, angle) point"""
    import smoothness as sm
    q = json.load(open(BAR))
    mh, box = q['S180_box'], q['Q_boxW']
    p = sm.cpx(mh['p'])
    up = slice(len(sm.ANGLES), 2 * len(sm.ANGLES))
    ripple = up_ripple_db * (-1.0) ** np.arange(len(mh['freq_hz']))
    p[:, :, up] *= 10 ** (ripple / 20)[:, None, None]
    pw = sm.cpx(box['p'])
    at = slice(None) if step_at is None else sm.DIRS.index(step_at[0]) * len(sm.ANGLES) + sm.ANGLES.index(step_at[1])
    pw[box['freq_hz'].index(100), -1, at] *= 10 ** (step_db / 20)
    cx = lambda z: dict(re=z.real.tolist(), im=z.imag.tolist())
    return dict(angles_deg=list(sm.ANGLES), dirs=list(sm.DIRS),
                result=dict(head_box_mh=dict(mh, p=cx(p)), head_box=dict(box, p=cx(pw))))


def _check_on(tmp_path, **kw):
    """check() on _bem(**kw), written where check() writes its q_check.json beside it"""
    import smoothness as sm
    path = tmp_path / 'head_bem.json'
    json.dump(_bem(**kw), open(path, 'w'))
    res = sm.check(str(path), BAR)
    assert json.load(open(tmp_path / 'q_check.json'))['passed'] == res['passed']
    return res


def test_check_passes_the_bar_itself(tmp_path):
    r = _check_on(tmp_path)
    assert r['passed'] is True
    assert (r['side'], r['up'], r['down']) == pytest.approx((1.10, 1.03, 1.52), abs=0.005)
    assert all(r['dev'][d] == 0 for d in ('side', 'up', 'down')) and r['box_step_dev_db'] == 0


def test_check_holds_each_direction_within_0_2(tmp_path):
    """a ripple of +-0.3 dB moves 'up' by 0.165 (passes), +-0.4 dB by 0.248 (fails): the limit lies between, at 0.2 (run, recorded)"""
    small = _check_on(tmp_path, up_ripple_db=0.3)
    assert small['passed'] is True and small['dev']['up'] == pytest.approx(0.165, abs=0.002)
    big = _check_on(tmp_path, up_ripple_db=0.4)
    assert big['passed'] is False and big['dev']['up'] == pytest.approx(0.248, abs=0.002)
    assert big['dev']['side'] == 0 and big['dev']['down'] == 0 and big['box_step_dev_db'] == 0


def test_check_holds_the_box_step_within_0_5_db(tmp_path):
    assert _check_on(tmp_path, step_db=0.45)['passed'] is True
    r = _check_on(tmp_path, step_db=0.55)
    assert r['passed'] is False and r['box_step_dev_db'] == pytest.approx(0.55, abs=1e-3)
    assert all(r['dev'][d] == 0 for d in ('side', 'up', 'down'))


def test_check_compares_the_box_step_only_at_step_at(tmp_path):
    """ruling R35: the box step is compared at STEP_AT, on the axis and 30 degrees down, the two points the study compared. Raised by
    0.55 dB at 30 degrees down alone it fails; raised by 3 dB at 30 degrees up, a point not compared, it passes"""
    import smoothness as sm
    assert sm.STEP_AT == (('side', 0), ('down', 30)) and ('up', 30) not in sm.STEP_AT
    r = _check_on(tmp_path, step_db=0.55, step_at=('down', 30))
    assert r['passed'] is False and r['box_step_dev_db'] == pytest.approx(0.55, abs=1e-3)
    i = r['box_step_freq_hz'].index(100)
    assert r['box_step_db']['down 30'][i] - r['box_step_bar_db']['down 30'][i] == pytest.approx(0.55, abs=0.011)
    assert r['box_step_db']['side 0'] == r['box_step_bar_db']['side 0']
    r = _check_on(tmp_path, step_db=3.0, step_at=('up', 30))
    assert r['passed'] is True and r['box_step_dev_db'] == 0


@pytest.mark.parametrize('spoil, says', [
    (lambda b: b['result'].pop('head_box'), 'no case head_box:'),
    (lambda b: b['result'].pop('head_box_mh'), 'no case head_box_mh:'),
    (lambda b: b.update(angles_deg=b['angles_deg'][:-1]), r'\['),
    (lambda b: b.update(dirs=['up', 'side', 'down']), "'up', 'side', 'down'"),
    (lambda b: b['result']['head_box_mh'].update(freq_hz=b['result']['head_box_mh']['freq_hz'][:-1]), r'\['),
    (lambda b: b['result']['head_box'].update(freq_hz=b['result']['head_box']['freq_hz'][:-1]), r'\['),
])
def test_check_refuses_input_that_does_not_fit(tmp_path, spoil, says):
    """check()'s input checks raise ValueError, not assert, so that python -O keeps them (final review 2026-12-25)"""
    import smoothness as sm
    bem = _bem()
    spoil(bem)
    path = tmp_path / 'head_bem.json'
    json.dump(bem, open(path, 'w'))
    with pytest.raises(ValueError, match=says):
        sm.check(str(path), BAR)
    assert not (tmp_path / 'q_check.json').exists()
