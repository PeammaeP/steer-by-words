"""Ollama backend for the Steer-by-Words harness (added 13 Nov 2026 for the WSL2 + Ollama migration).

STATUS: tested only against tools/mock_ollama.py, a local mock shaped after Ollama's published API
(docs.ollama.com/openapi.yaml, read 13 Nov 2026). It has NOT been run against a real Ollama server.
The first real call must pass gate G4 in START_HERE.md before any result is trusted.

Same interface as the backends in models.py: backend(inp, edit, house) -> raw text.
The request is built from build.build_input(...) exactly as for the Anthropic client:
  system prompt            -> one 'system' message
  user / assistant / user  -> chat messages; the JPEG canvas goes in 'images' (base64) of the message
                              that carries it (the last user turn). Where the image sits inside that turn
                              is decided by Ollama's chat template, not by this code (a known difference
                              from SketchAgent's image-then-text order).
Sampling defaults copy SketchAgent's controlled mode (temperature 0, top_k 1); stop at '</answer>'.

Guards (each one stops the run instead of producing a silently wrong result):
  * the model must exist on the server and report the 'vision' capability (if capabilities are reported);
  * the model digest is read at start-up; if expected_digest is given it must match (pins the weights);
  * num_ctx is always sent explicitly (Ollama's documented default is 4096 tokens, too small here);
  * if prompt_eval_count >= max_prompt_frac * num_ctx the call is treated as possibly truncated and
    the run stops (nothing is cached);
  * any non-transient HTTP error stops the run and prints the server's message.
Every call (including cache hits) is appended to <cache_dir>/calls_log.jsonl with done_reason, token
counts, durations and whether a separate 'thinking' channel was returned.
"""
import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.request

RETRY = {408, 429, 500, 502, 503, 504}


def _norm_digest(d):
    """'sha256:abc…' or 'abc…' -> 'abc…' (lower case). `ollama list` shows the first 12 hex characters,
    so an expected digest may be that prefix or the full 64-character value."""
    return str(d or '').split(':', 1)[-1].strip().lower()


def _http(method, url, body=None, timeout=60):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method=method, headers={'content-type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


class Ollama:
    def __init__(self, model, cache_dir, host='http://127.0.0.1:11434', num_ctx=16384, num_predict=3000,
                 temperature=0.0, top_k=1, top_p=None, seed=20261104, extra_options=None, think=None,
                 keep_alive='30m', cache=True, expected_digest=None, max_prompt_frac=0.9, timeout=900):
        if not isinstance(num_ctx, int) or num_ctx < 2048:
            raise SystemExit('num_ctx must be an explicit integer >= 2048 (Ollama defaults to 4096).')
        self.model, self.host = model, host.rstrip('/')
        self.cache_dir, self.cache = cache_dir, cache
        self.num_ctx, self.max_prompt_frac, self.timeout = num_ctx, max_prompt_frac, timeout
        self.think, self.keep_alive = think, keep_alive
        opts = {'temperature': temperature, 'num_ctx': num_ctx, 'num_predict': num_predict, 'stop': ['</answer>']}
        if top_k is not None:
            opts['top_k'] = top_k
        if top_p is not None:
            opts['top_p'] = top_p
        if seed is not None:
            opts['seed'] = seed
        for k, v in (extra_options or {}).items():
            if k in opts:
                raise SystemExit(f'extra_options may not override {k!r}; set it in the backend config.')
            opts[k] = v
        self.options = opts
        os.makedirs(cache_dir, exist_ok=True)
        self.calls_log = os.path.join(cache_dir, 'calls_log.jsonl')
        self._n_calls = 0
        self._inspect_server(expected_digest)

    # ---------- start-up checks ----------
    def _inspect_server(self, expected_digest):
        try:
            self.server_version = _http('GET', self.host + '/api/version').get('version')
            tags = _http('GET', self.host + '/api/tags').get('models', [])
        except (urllib.error.URLError, TimeoutError) as ex:
            raise SystemExit(f'Cannot reach Ollama at {self.host}: {ex}. Is `ollama serve` running?')
        names = {self.model, self.model + ':latest'}
        hit = [m for m in tags if m.get('name') in names or m.get('model') in names]
        if not hit:
            raise SystemExit(f'Model {self.model!r} is not on the server. Run: ollama pull {self.model}')
        self.digest = hit[0].get('digest')
        if expected_digest:
            want, got = _norm_digest(expected_digest), _norm_digest(self.digest)
            if len(want) < 12 or not got.startswith(want):
                raise SystemExit(f'Model digest changed: server has {self.digest}, config expects {expected_digest}. '
                                 'The weights behind the tag are not the ones this experiment was frozen on.')
        try:
            show = _http('POST', self.host + '/api/show', {'model': self.model})
        except urllib.error.HTTPError as ex:
            raise SystemExit(f'/api/show failed for {self.model}: HTTP {ex.code} {ex.read().decode(errors="replace")[:500]}')
        self.capabilities = show.get('capabilities')
        if self.capabilities is not None and 'vision' not in self.capabilities:
            raise SystemExit(f'{self.model} does not report the vision capability: {self.capabilities}')
        self.details = show.get('details')
        info = show.get('model_info') or {}
        self.model_info = {k: v for k, v in info.items()
                           if any(s in k for s in ('architecture', 'context_length', 'block_count',
                                                   'head_count', 'embedding_length', 'parameter_count'))}

    def describe(self):
        """Everything needed to say exactly which model and settings produced a run (logged in config.json)."""
        return {'backend': 'ollama', 'host': self.host, 'model': self.model, 'digest': self.digest,
                'ollama_version': self.server_version, 'capabilities': self.capabilities,
                'details': self.details, 'model_info': self.model_info, 'options': self.options,
                'think': self.think, 'keep_alive': self.keep_alive, 'cache': self.cache,
                'max_prompt_frac': self.max_prompt_frac}

    # ---------- request ----------
    def payload(self, inp):
        msgs = [{'role': 'system', 'content': inp['system']}]
        for m in inp['messages']:
            text = '\n'.join(c['text'] for c in m['content'] if c['type'] == 'text')
            imgs = [base64.b64encode(c['data']).decode() for c in m['content'] if c['type'] == 'image']
            msg = {'role': m['role'], 'content': text}
            if imgs:
                msg['images'] = imgs
            msgs.append(msg)
        p = {'model': self.model, 'messages': msgs, 'stream': False, 'options': self.options,
             'keep_alive': self.keep_alive}
        if self.think is not None:
            p['think'] = self.think
        return p

    def _log(self, edit, inp, rec, cache_hit):
        r = rec.get('response', {})
        msg = r.get('message', {}) or {}
        line = {'edit_id': edit['edit_id'], 'cond': inp.get('cond'), 'cache_hit': cache_hit,
                'request_sha256': rec.get('request_sha256'), 'done_reason': r.get('done_reason'),
                'prompt_eval_count': r.get('prompt_eval_count'), 'eval_count': r.get('eval_count'),
                'load_duration_s': (r.get('load_duration') or 0) / 1e9,
                'total_duration_s': (r.get('total_duration') or 0) / 1e9,
                'thinking_chars': len(msg.get('thinking') or ''), 'appended_stop': rec.get('appended_stop'),
                'seconds': rec.get('seconds'), 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
        with open(self.calls_log, 'a') as f:
            f.write(json.dumps(line) + '\n')

    def __call__(self, inp, edit, h):
        body = self.payload(inp)
        key_src = json.dumps({'digest': self.digest, 'body': body}, sort_keys=True).encode()
        key = hashlib.sha256(key_src).hexdigest()
        path = os.path.join(self.cache_dir, key + '.json')
        if self.cache and os.path.exists(path):
            with open(path) as f:
                rec = json.load(f)
            self._log(edit, inp, rec, True)
            return rec['text']
        data = json.dumps(body).encode()
        for attempt in range(5):
            try:
                req = urllib.request.Request(self.host + '/api/chat', data=data,
                                             headers={'content-type': 'application/json'})
                t0 = time.time()
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    r = json.load(resp)
                break
            except urllib.error.HTTPError as ex:
                detail = ex.read().decode(errors='replace')[:2000]
                if ex.code not in RETRY or attempt == 4:
                    raise SystemExit(f'Ollama error {ex.code} on {edit["edit_id"]} {inp.get("cond")}: {detail}')
            except (urllib.error.URLError, TimeoutError, ConnectionError) as ex:
                if attempt == 4:
                    raise SystemExit(f'Network error on {edit["edit_id"]} {inp.get("cond")}: {ex}')
            time.sleep(2 ** attempt * 2)
        if 'error' in r:
            raise SystemExit(f'Ollama returned an error on {edit["edit_id"]} {inp.get("cond")}: {r["error"]}')
        pec = r.get('prompt_eval_count')
        if pec is not None and pec >= self.max_prompt_frac * self.num_ctx:
            raise SystemExit(f'prompt_eval_count={pec} is >= {self.max_prompt_frac} x num_ctx={self.num_ctx} on '
                             f'{edit["edit_id"]} {inp.get("cond")}: the prompt may have been truncated. '
                             'Raise num_ctx in the config (nothing was cached).')
        text = (r.get('message') or {}).get('content', '') or ''
        appended = False
        if r.get('done_reason') == 'stop' and '<answer>' in text and '</answer>' not in text:
            text += '</answer>'          # Ollama drops the stop string; the Anthropic client re-adds it too
            appended = True
        self._n_calls += 1
        rec = {'text': text, 'response': r, 'seconds': time.time() - t0, 'model': self.model,
               'model_digest': self.digest, 'ollama_version': self.server_version,
               'request_sha256': hashlib.sha256(data).hexdigest(), 'appended_stop': appended}
        if self.cache:
            with open(path, 'w') as f:
                json.dump(rec, f)
        self._log(edit, inp, rec, False)
        return text
