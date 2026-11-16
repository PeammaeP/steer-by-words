"""Plumbing dry run of a whole run queue against mock Ollama servers (no GPU, no model). Added 14 Nov 2026.

    python3 -I tools/dryrun_queue.py config/rtx5080 <scratch dir>      (Phase A: one RTX 5080)
    python3 -I tools/dryrun_queue.py config/gb10    <scratch dir>      (Phase B: two GB10 servers)

Copies every config of the queue into <scratch dir>, points each at a local mock server for its tag (whose
digest matches the pinned prefix), writes all outputs under <scratch dir>, and runs the queue in file order:
  00_* probes; 01_* run twice and compared with compare_runs (must be IDENTICAL: the mock is deterministic);
  02_* primary pilot (all shards) -> pilot_decision -> the gate must refuse Study 1 after a no-go;
  03_* descriptive pilots; then a DRY-RUN GO file; 04_* and later Study 1 runs; analyze_study1 on the result.
Pass = every step prints PASS and the script exits 0. The mock answers are fixed strings: every number it
writes is a plumbing check, not a result, and must never be reported.
"""
import collections
import glob
import json
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'harness'), os.path.join(ROOT, 'tools')]
import analyze_study1  # noqa: E402
import compare_runs    # noqa: E402
import pilot_decision  # noqa: E402
import run_config      # noqa: E402
from mock_ollama import MockOllama  # noqa: E402


def precision(c):
    return c['backend']['model'].split('instruct-')[-1]


def main(cfg_dir, scratch):
    names = sorted(n for n in os.listdir(cfg_dir) if n.endswith('.json'))
    servers, steps, t0 = {}, [], time.time()

    def copy_cfg(name):
        with open(os.path.join(cfg_dir, name)) as f:
            c = json.load(f)
        tag = c['backend']['model']
        if tag not in servers:
            s = MockOllama(model=tag).start()
            d = c['backend']['expected_digest'] or ''
            s.digest = 'sha256:' + d + '0' * (64 - len(d))
            servers[tag] = s
        c['backend']['host'] = servers[tag].url
        c['out'] = os.path.join(scratch, c['out'])
        if c.get('gate'):
            c['gate'] = os.path.join(scratch, c['gate'])
        p = os.path.join(scratch, 'config', name)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'w') as f:
            json.dump(c, f)
        return p, c

    def newest(c):
        return sorted(glob.glob(os.path.join(c['out'], '*.jsonl')))[-1]

    try:
        for n in [n for n in names if n.startswith('00_')]:
            run_config.main(copy_cfg(n)[0])
        steps.append(f"{sum(n.startswith('00_') for n in names)} probes ran")
        for n in [n for n in names if n.startswith('01_')]:
            p, c = copy_cfg(n)
            run_config.main(p)
            first = newest(c)
            time.sleep(1.1)                                   # run tags carry a timestamp to the second
            run_config.main(p)
            r = compare_runs.compare(compare_runs.load_run(first), compare_runs.load_run(newest(c)))
            assert r['exit'] == 0, (n, r)
        steps.append('determinism/calibration configs ran twice; compare_runs says IDENTICAL')
        pilot, gate, spg = [], None, None
        for n in [n for n in names if n.startswith('02_')]:
            p, c = copy_cfg(n)
            run_config.main(p)
            pilot.append(newest(c))
            spg, primary = run_config.resolve(c['spg']), precision(c)
        d = pilot_decision.decide([compare_runs.load_run(x) for x in pilot], spg, R=200)
        assert d['decision'] != 'INVALID', d['problems']
        steps.append(f"primary pilot ({primary}, {len(pilot)} shard(s)) -> decision {d['decision']} (mock; not a result)")
        study = [n for n in names if n[:2].isdigit() and int(n[:2]) >= 4]
        with open(os.path.join(cfg_dir, study[0])) as f:
            gate = os.path.join(scratch, json.load(f)['gate'])
        os.makedirs(os.path.dirname(gate), exist_ok=True)
        with open(gate, 'w') as f:
            json.dump(d, f)
        if d['decision'] != 'GO':
            try:
                run_config.main(copy_cfg(study[0])[0])
                raise AssertionError('the gate let Study 1 start after a no-go')
            except SystemExit as e:
                assert "not 'GO'" in str(e), e
            steps.append('the gate refused Study 1 after the no-go, as it must')
        for n in [n for n in names if n.startswith('03_')]:
            run_config.main(copy_cfg(n)[0])
        with open(gate, 'w') as f:
            json.dump({'decision': 'GO', 'rule': 'perp', 'note': 'DRY RUN ONLY (tools/dryrun_queue.py)'}, f)
        runs = collections.defaultdict(list)
        for n in study:
            p, c = copy_cfg(n)
            run_config.main(p)
            runs[precision(c)].append(newest(c))
        steps.append(f"Study 1 ran: {', '.join(f'{k} ({len(v)} shard(s))' for k, v in runs.items())} (dry-run GO file)")
        specs = [f'{k}={p}' for k, v in runs.items() for p in v]
        res = analyze_study1.analyse(analyze_study1.load_all(specs), primary, B=300, R=300)
        assert not res['subset'] and all(v['status'] == 'complete' for v in res['labels'].values()), res['labels']
        with open(os.path.join(scratch, 'analysis_dryrun.md'), 'w') as f:
            f.write(analyze_study1.markdown(res))
        steps.append(f"analysis ran on the complete set, primary {primary}; compared: {', '.join(res['precision'])}")
    finally:
        for s in servers.values():
            s.shutdown()
            s.server_close()
    for s in steps:
        print('PASS', s)
    print(f'dry run finished in {time.time() - t0:.0f} s; outputs under {scratch} (plumbing only, not results)')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]))
