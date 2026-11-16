"""A tiny local stand-in for an Ollama server, used only to test harness/ollama_backend.py.

Shaped after Ollama's published API (docs.ollama.com/openapi.yaml, read 13 Nov 2026): GET /api/version,
GET /api/tags, POST /api/show, POST /api/chat (stream false). It is NOT Ollama: its answers are fixed
strings, and passing tests against it says nothing about how a real model behaves.

Standalone: python3 tools/mock_ollama.py --port 11435   (then point a config's backend.host at it)
Fault switches (tests set them on the server object): fail_503_once, fail_400, no_vision,
prompt_eval_override, digest, strip_stop.
"""
import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ANSWER = ("<thinking>mock: place a small mark.</thinking>\n<answer>\n<concept>House</concept>\n<strokes>\n"
          "    <s1>\n        <points>'x10y10', 'x12y12'</points>\n        <t_values>0.00,1.00</t_values>\n"
          "        <id>added object</id>\n    </s1>\n</strokes>\n")


class MockOllama(ThreadingHTTPServer):
    def __init__(self, port=0, model='qwen3-vl:8b'):
        super().__init__(('127.0.0.1', port), Handler)
        self.model = model
        self.digest = 'sha256:' + 'ab' * 32
        self.requests = []                 # (method, path, body) for every request
        self.fail_503_once = False
        self.fail_400 = False
        self.no_vision = False
        self.prompt_eval_override = None
        self.strip_stop = True             # Ollama does not return the stop string itself
        self.lock = threading.Lock()

    @property
    def url(self):
        return f'http://127.0.0.1:{self.server_address[1]}'

    def start(self):
        threading.Thread(target=self.serve_forever, daemon=True).start()
        return self

    def chat_requests(self):
        return [b for m, p, b in self.requests if p == '/api/chat']


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        raw = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('content-type', 'application/json')
        self.send_header('content-length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        s = self.server
        with s.lock:
            s.requests.append(('GET', self.path, None))
        if self.path == '/api/version':
            return self._send(200, {'version': '0.0.0-mock'})
        if self.path == '/api/tags':
            return self._send(200, {'models': [{'name': s.model, 'model': s.model, 'digest': s.digest,
                                                'size': 6200000000, 'modified_at': '2026-11-13T00:00:00Z',
                                                'details': {'format': 'gguf', 'family': 'qwen3vl',
                                                            'parameter_size': '8.8B',
                                                            'quantization_level': 'Q4_K_M'}}]})
        return self._send(404, {'error': 'not found'})

    def do_POST(self):
        s = self.server
        body = json.loads(self.rfile.read(int(self.headers.get('content-length', 0))) or b'{}')
        with s.lock:
            s.requests.append(('POST', self.path, body))
        if self.path == '/api/show':
            if body.get('model') not in (s.model, s.model + ':latest'):
                return self._send(404, {'error': f"model '{body.get('model')}' not found"})
            caps = ['completion', 'tools'] if s.no_vision else ['completion', 'vision', 'tools']
            return self._send(200, {'capabilities': caps,
                                    'details': {'family': 'qwen3vl', 'parameter_size': '8.8B',
                                                'quantization_level': 'Q4_K_M'},
                                    'model_info': {'general.architecture': 'qwen3vl',
                                                   'qwen3vl.context_length': 262144,
                                                   'tokenizer.ggml.tokens': ['(omitted)']}})
        if self.path == '/api/chat':
            if s.fail_400:
                return self._send(400, {'error': 'mock: invalid request'})
            if s.fail_503_once:
                s.fail_503_once = False
                return self._send(503, {'error': 'mock: server busy'})
            if body.get('model') not in (s.model, s.model + ':latest'):
                return self._send(404, {'error': f"model '{body.get('model')}' not found"})
            chars = sum(len(m.get('content', '')) for m in body.get('messages', []))
            n_img = sum(len(m.get('images', [])) for m in body.get('messages', []))
            pec = s.prompt_eval_override if s.prompt_eval_override is not None else chars // 3 + 400 * n_img
            text = ANSWER if s.strip_stop else ANSWER + '</answer>'
            return self._send(200, {'model': s.model, 'created_at': '2026-11-13T00:00:00Z',
                                    'message': {'role': 'assistant', 'content': text},
                                    'done': True, 'done_reason': 'stop', 'prompt_eval_count': pec,
                                    'eval_count': 60, 'total_duration': 1_000_000_000,
                                    'load_duration': 0, 'prompt_eval_duration': 500_000_000,
                                    'eval_duration': 400_000_000})
        return self._send(404, {'error': 'not found'})


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, default=11435)
    ap.add_argument('--model', default='qwen3-vl:8b')
    a = ap.parse_args()
    srv = MockOllama(a.port, a.model)
    print(f'mock Ollama on {srv.url} serving {a.model} (NOT a real model)')
    srv.serve_forever()
