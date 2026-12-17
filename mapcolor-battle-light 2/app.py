import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import csp_solver

ROOT = Path(__file__).resolve().parent

ROUTES = {
    '/api/solve': lambda d: csp_solver.solve(
        csp_solver.create_problem(d['adjacency'], d['board'], d['colors']),
        d.get('method', 'fc'), bool(d.get('trace'))),
    '/api/hint': lambda d: csp_solver.hint(d['adjacency'], d['board'], d['colors'], d.get('region')),
    '/api/compare': lambda d: csp_solver.compare(d['adjacency'], d['board'], d['colors']),
}


class GameHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        route = ROUTES.get(self.path)
        if not route:
            self.send_error(404, 'Unknown API endpoint')
            return
        try:
            request = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))))
            body = json.dumps(route(request)).encode()
        except (ValueError, KeyError, TypeError) as error:
            self.send_error(400, f'Bad request: {error}')
            return
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = ThreadingHTTPServer(('127.0.0.1', port), partial(GameHandler, directory=str(ROOT)))
    print(f'MapColor Battle running at http://localhost:{port}  (AI solver: Python) — press Ctrl+C to stop')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.')
