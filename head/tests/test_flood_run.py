"""The shape audit's flood step: a crash or a missing result must stop the audit, never hand back the last run's file.

Final review 2026-12-19 (Important): audit_shape.py read flood.json whenever it existed, so a crashed flood step
passed on the previous run's result.
"""
import json, os, sys
import pytest

HEAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HEAD, 'analysis'))
from flood_run import run_flood                                      # noqa: E402


def test_a_crash_stops_the_audit_and_the_old_result_is_gone(tmp_path):
    res = tmp_path / 'flood.json'
    res.write_text(json.dumps(dict(stale=True)))
    with pytest.raises(RuntimeError, match='exit 1'):
        run_flood([sys.executable, '-c', 'import sys; sys.exit(1)'], str(res))
    assert not res.exists()


def test_no_result_written_stops_the_audit(tmp_path):
    with pytest.raises(RuntimeError, match='no result'):
        run_flood([sys.executable, '-c', 'pass'], str(tmp_path / 'flood.json'))


def test_a_fresh_result_is_returned(tmp_path):
    res = tmp_path / 'flood.json'
    code = 'import json, sys; json.dump(dict(fresh=1), open(sys.argv[1], "w"))'
    out, data = run_flood([sys.executable, '-c', code, str(res)], str(res))
    assert data == dict(fresh=1) and out.returncode == 0
