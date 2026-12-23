"""Fixtures: the JSON files the build and the audits write next to the build script (head/), and Blender for the tests that build."""
import json, os
import pytest

HEAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(name):
    path = os.path.join(HEAD, name)
    if not os.path.exists(path):
        pytest.fail('%s is missing: run the build and audits first' % name)
    with open(path, encoding='utf-8') as f:
        return json.load(f)


@pytest.fixture(scope='session')
def report():
    return _load('closed_head_report.json')


@pytest.fixture(scope='session')
def shape():
    return _load('closed_head_shape_audit.json')


@pytest.fixture(scope='session')
def printing():
    return _load('closed_head_print_check.json')


@pytest.fixture(scope='session')
def blender():
    """the Blender executable, for the tests that run the build (they skip where Blender is missing)"""
    import shutil
    for p in (os.environ.get('BLENDER'), shutil.which('blender'),
              r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'):
        if p and os.path.exists(p):
            return p
    pytest.skip('Blender not found')
