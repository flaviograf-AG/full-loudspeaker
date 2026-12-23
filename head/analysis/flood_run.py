"""Run the shape audit's flood step and read its result, or stop.

Final review 2026-12-19 (Important): audit_shape.py read flood.json whenever the file existed, so a crashed flood step
passed on the previous run's result. Plain Python (no bpy), so the rule is tested outside Blender.
"""
import json
import os
import subprocess


def run_flood(cmd, res_path):
    """delete the old result, run cmd, and return (the finished process, the fresh result); raise on any failure"""
    if os.path.exists(res_path):
        os.remove(res_path)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError('flood step failed (exit %d): %s' % (r.returncode, (r.stderr or r.stdout)[-2000:]))
    if not os.path.exists(res_path):
        raise RuntimeError('flood step wrote no result at %s' % res_path)
    with open(res_path, encoding='utf-8') as fh:
        return r, json.load(fh)
