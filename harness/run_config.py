"""Config-driven entry point (added 13 Nov 2026 for OpenResearch-style runs).

    python3 -I harness/run_config.py config/<experiment>.json

Every setting comes from the committed JSON file, so the run command is the same for every experiment
node and only committed config differs (OpenResearch's "fixed run contract"). Nothing is read from
environment variables except secrets (ANTHROPIC_API_KEY for the anthropic backend), which never go in a
config or a log. Unknown keys and placeholder values are rejected, so a typo cannot silently change a run.

It calls run.run(...) unchanged; the backend's full description (model, digest, options) is written into
the run's <tag>.config.json under "sampling", and the experiment JSON is copied next to the outputs.

Added 14 Nov 2026 (two GB10 servers):
- "shard": {"count": 2, "index": 0} runs only one share of the houses. The split is fixed (seeded hash),
  stratified by each house's edit types, and identical for every config, so each house is always on the same
  server and all its precisions and inputs come from that server. run.py is not modified: run.prepare is
  wrapped for the duration of the call.
- "gate": path to the pilot decision file (tools/pilot_decision.py). The run refuses to start unless the
  file says GO for the same scoring rule. A real-model run on the test set (Study 1) must have a gate.
"""
import collections
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build   # noqa: E402
import models  # noqa: E402
import run     # noqa: E402
import score   # noqa: E402

TOP_KEYS = {'spg', 'spg_sha256', 'set', 'conds', 'limit', 'rule', 'out', 'backend', 'notes', 'shard', 'gate'}
REQUIRED = {'spg', 'spg_sha256', 'set', 'conds', 'rule', 'out', 'backend'}
BACKEND_KEYS = {
    'mock': {'type', 'kind'},
    'anthropic': {'type', 'model_id', 'top_k'},
    'ollama': {'type', 'model', 'host', 'num_ctx', 'num_predict', 'temperature', 'top_k', 'top_p', 'seed',
               'extra_options', 'think', 'keep_alive', 'cache', 'expected_digest', 'max_prompt_frac'},
}
MOCKS = {'oracle', 'name_follower', 'random', 'opposite', 'other_part', 'garbage'}


def fail(msg):
    raise SystemExit(f'config error: {msg}')


def resolve(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def load(path):
    with open(path) as f:
        cfg = json.load(f)
    extra = set(cfg) - TOP_KEYS
    if extra:
        fail(f'unknown keys {sorted(extra)}')
    missing = REQUIRED - set(cfg)
    if missing:
        fail(f'missing keys {sorted(missing)}')
    for k, v in cfg.items():                       # templates carry 'DECIDE...' / 'FILL...' placeholders
        if isinstance(v, str) and re.match(r'^(DECIDE|FILL)', v):
            fail(f'{k} is still a placeholder ({v!r}); get the decision from the user and commit it first')
    if cfg['set'] not in ('feasibility', 'test'):
        fail('set must be feasibility or test')
    if not cfg['conds'] or any(c not in ('C0', 'C1', 'C2', 'C3') for c in cfg['conds']):
        fail('conds must be a non-empty list drawn from C0..C3')
    if cfg['rule'] not in ('deck', 'perp'):
        fail('rule must be deck or perp')
    if cfg.get('limit') is not None and (not isinstance(cfg['limit'], int) or cfg['limit'] < 1):
        fail('limit must be a positive integer or null')
    sh = cfg.get('shard')
    if sh is not None:
        if not isinstance(sh, dict) or set(sh) != {'count', 'index'}:
            fail('shard must be {"count": n, "index": i}')
        ok = all(isinstance(sh[k], int) and not isinstance(sh[k], bool) for k in sh)
        if not ok or sh['count'] < 2 or not 0 <= sh['index'] < sh['count']:
            fail('shard needs integers with count >= 2 and 0 <= index < count')
    if cfg.get('gate') is not None and not isinstance(cfg['gate'], str):
        fail('gate must be a path to the pilot decision file, or null')
    if not re.fullmatch(r'[0-9a-f]{64}', str(cfg['spg_sha256'])):
        fail('spg_sha256 must be the full 64-hex sha256 of house.ndjson')
    b = cfg['backend']
    t = b.get('type')
    if t not in BACKEND_KEYS:
        fail(f'backend.type must be one of {sorted(BACKEND_KEYS)}')
    extra = set(b) - BACKEND_KEYS[t]
    if extra:
        fail(f'unknown backend keys for {t}: {sorted(extra)}')
    for k, v in b.items():
        if isinstance(v, str) and re.match(r'^(DECIDE|FILL)', v):
            fail(f'backend.{k} is still a placeholder ({v!r})')
    if t == 'mock' and b.get('kind') not in MOCKS:
        fail(f'backend.kind must be one of {sorted(MOCKS)}')
    if t == 'ollama':
        if not b.get('model'):
            fail('backend.model (an Ollama tag) is required')
        if not isinstance(b.get('num_ctx'), int):
            fail('backend.num_ctx must be set explicitly (Ollama defaults to 4096 tokens)')
        d = b.get('expected_digest')
        if d is not None and not re.fullmatch(r'sha256:[0-9a-f]{64}|[0-9a-f]{12,64}', str(d)):
            fail('backend.expected_digest must look like an Ollama digest (or be null)')
    if t == 'anthropic' and not b.get('model_id'):
        fail('backend.model_id (a pinned model ID) is required')
    if cfg['set'] == 'test' and t in ('ollama', 'anthropic') and not cfg.get('gate'):
        fail('a real-model run on the test set (Study 1) needs "gate": the pilot decision file written by '
             'tools/pilot_decision.py (see handoff/08_plan_to_18Nov.md)')
    return cfg


def shard_houses(edits, which, count, seed=build.SEED):
    """Fixed split of the houses of one set into `count` shards: {house: shard index}.

    Houses are grouped by their edits' (relation, anchor) signature (test set: door houses vs window houses;
    feasibility set: the single edit's type), ordered by a seeded hash within each group, and dealt in turn,
    so shard sizes differ by at most one overall and within each group."""
    sig = collections.defaultdict(list)
    for e in edits:
        if e['set'] == which:
            sig[e['house']].append((e['relation'], e['anchor']))
    strata = collections.defaultdict(list)
    for h, s in sig.items():
        strata[tuple(sorted(s))].append(h)
    order = []
    for key in sorted(strata):
        order += sorted(strata[key], key=lambda h: hashlib.sha256(f'{seed}|shard|{h}'.encode()).hexdigest())
    return {h: i % count for i, h in enumerate(order)}


def check_gate(cfg):
    """Refuse to run unless the pilot decision file says GO under the same rule. Returns a record for the log."""
    if not cfg.get('gate'):
        return None
    gp = resolve(cfg['gate'])
    if not os.path.exists(gp):
        fail(f'gate file not found: {gp}. Run tools/pilot_decision.py on the complete pilot first '
             '(handoff/08_plan_to_18Nov.md), then copy the file to this path on every server.')
    with open(gp, 'rb') as f:
        raw = f.read()
    g = json.loads(raw)
    if g.get('decision') != 'GO':
        fail(f"the pilot decision is {g.get('decision')!r}, not 'GO': Study 1 must not start. "
             'Report the pilot to the owner (handoff/08_plan_to_18Nov.md, section 4).')
    if g.get('rule') != cfg['rule']:
        fail(f"the pilot decision used rule {g.get('rule')!r} but this config uses {cfg['rule']!r}")
    return {'gate_file': cfg['gate'], 'gate_sha256': hashlib.sha256(raw).hexdigest(), 'decision': g['decision']}


def make_backend(cfg, out_dir):
    b = cfg['backend']
    if b['type'] == 'mock':
        return models.mock(b['kind']), f"mock:{b['kind']}", None
    if b['type'] == 'anthropic':
        tk = b.get('top_k', 1)
        return (models.Anthropic(b['model_id'], os.path.join(out_dir, 'cache'), top_k=tk), b['model_id'],
                {'backend': 'anthropic', 'model_id': b['model_id'], 'temperature': 0.0, 'top_k': tk or None})
    import ollama_backend
    kw = {k: v for k, v in b.items() if k not in ('type', 'model')}
    be = ollama_backend.Ollama(b['model'], os.path.join(out_dir, 'cache_ollama'), **kw)
    return be, f"ollama-{b['model']}", be.describe()


def main(path):
    cfg = load(path)
    spg_path = resolve(cfg['spg'])
    if not os.path.exists(spg_path):
        fail(f'SPG file not found: {spg_path} (see data/README.md)')
    got = sha256_file(spg_path)
    if got != cfg['spg_sha256']:
        fail(f'SPG sha256 mismatch: file {got}, config {cfg["spg_sha256"]}')
    gate_info = check_gate(cfg)
    score.PERP = cfg['rule'] == 'perp'
    out_dir = resolve(cfg['out'])
    os.makedirs(out_dir, exist_ok=True)
    orig_prepare = run.prepare
    shard_info = None
    if cfg.get('shard'):
        count, index = cfg['shard']['count'], cfg['shard']['index']
        assign = shard_houses(orig_prepare(spg_path)[3], cfg['set'], count)
        shard_info = {'count': count, 'index': index, 'set': cfg['set'],
                      'houses': sorted(h for h, i in assign.items() if i == index)}

        def prepare_shard(p):
            data, qual, sp, edits = orig_prepare(p)
            return data, qual, sp, [e for e in edits if e['set'] != cfg['set'] or assign[e['house']] == index]
    backend, name, sampling = make_backend(cfg, out_dir)
    if shard_info:
        run.prepare = prepare_shard
    try:
        tag, tally, n = run.run(spg_path, cfg['set'], cfg['conds'], backend, name, out_dir, cfg.get('limit'), sampling)
    finally:
        run.prepare = orig_prepare
    with open(path, 'rb') as f:
        raw = f.read()
    with open(os.path.join(out_dir, tag + '.experiment.json'), 'w') as f:
        json.dump({'experiment_file': os.path.relpath(os.path.abspath(path), ROOT),
                   'experiment_sha256': hashlib.sha256(raw).hexdigest(), 'experiment': cfg,
                   'shard': shard_info, 'gate': gate_info}, f, indent=1)
    print(tag, f'edits={n}', f'rule={cfg["rule"]}')
    print(run.table(tally, n, cfg['conds']))
    return tag, tally, n


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python3 -I harness/run_config.py config/<experiment>.json')
    main(sys.argv[1])
