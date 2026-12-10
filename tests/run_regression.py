#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Regression test: draw every reaction template and every input in tests/specs/, and fail unless each drawing passes
all checks.

    python tests/run_regression.py [-j JOBS] [--out DIR] [NAME ...]

NAME limits the run to inputs whose file name (without .json) contains it.  Each drawing goes to DIR/NAME with its log
in DIR/NAME.log.  Each line also gives whether the first drawing passed before any automatic fix ("first ok" or the
checks it failed) and the candidates the automatic fixes drew.  Exit status 0 when every drawing passes, 1 otherwise.
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DRAW = ROOT / 'skills' / 'reaction-draw' / 'scripts' / 'draw_figure.py'
INPUTS = sorted((ROOT / 'skills' / 'reaction-draw' / 'templates').glob('*.json')) + sorted((ROOT / 'tests' / 'specs').glob('*.json'))


def run(spec, out):
    name = spec.stem if spec.parent.name == 'specs' else 'template_' + spec.stem
    log = out / (name + '.log')
    start = time.time()
    with open(log, 'w') as fh:
        rc = subprocess.call([sys.executable, str(DRAW), str(spec), '--out', str(out / name)], stdout=fh, stderr=subprocess.STDOUT)
    text = log.read_text(errors='replace')
    result = next((l for l in text.splitlines() if l.startswith('RESULT:')), 'RESULT: (none)')
    ok = rc == 0 and result == 'RESULT: all checks pass'
    why = '' if ok else result
    if ok and {p.name for p in (out / name).iterdir()} != {
            'figure.cdxml', 'figure.svg', 'figure.png', 'figure_small.png', '.state.json', '.draw.lock'}:
        ok, why = False, 'unexpected output files'
    return name, ok, time.time() - start, why, _first(out / name)


def _first(dest):
    """(first drawing's failed checks or None when unknown, candidates drawn by the automatic fixes) from DIR/.state.json."""
    try:
        checks = json.loads((dest / '.state.json').read_text(encoding='utf-8'))['checks']
    except (OSError, ValueError, KeyError):
        return None, 0
    draws = sum(c.get('draws', 0) for c in checks.get('retry_counts', {}).values())
    return checks.get('first_drawing', {}).get('failed'), draws


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('-j', '--jobs', type=int, default=os.cpu_count() or 2)
    ap.add_argument('--out', default='regression-out')
    ap.add_argument('names', nargs='*')
    args = ap.parse_args()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    specs = [s for s in INPUTS if not args.names or any(n in s.stem for n in args.names)]
    failed, first_ok, draws = [], 0, 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for name, ok, seconds, why, (first, drawn) in pool.map(lambda s: run(s, out), specs):
            first_text = 'first ?' if first is None else 'first ok' if not first else 'first ' + ','.join(first)
            print('%-4s %-28s %6.1f s  %-3d %s %s' % ('ok' if ok else 'FAIL', name, seconds, drawn, first_text, why), flush=True)
            if not ok:
                failed.append(name)
            first_ok += first == []
            draws += drawn
    print('%d of %d drawings pass; %d pass at the first drawing; %d candidates drawn by the automatic fixes' % (
        len(specs) - len(failed), len(specs), first_ok, draws))
    if failed:
        print('failed: ' + ', '.join(failed) + ' (logs in %s)' % out)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
