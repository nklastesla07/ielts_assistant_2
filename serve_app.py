import json
import os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, 'data')
DB_PATH = os.path.join(DATA_DIR, 'db.json')

DEFAULT_DB = {
    'admins': [
        {
            'id': 'admin-1',
            'email': 'vanhpham8117@gmail.com',
            'password': 'Nikolatesla2007#',
            'name': 'Admin'
        }
    ],
    'students': [],
    'submissions': [],
    'bandTable': [
        {'min': 39, 'max': 40, 'band': 9.0},
        {'min': 37, 'max': 38, 'band': 8.5},
        {'min': 35, 'max': 36, 'band': 8.0},
        {'min': 32, 'max': 34, 'band': 7.5},
        {'min': 30, 'max': 31, 'band': 7.0},
        {'min': 26, 'max': 29, 'band': 6.5},
        {'min': 23, 'max': 25, 'band': 6.0},
        {'min': 18, 'max': 22, 'band': 5.5},
        {'min': 16, 'max': 17, 'band': 5.0},
        {'min': 13, 'max': 15, 'band': 4.5},
        {'min': 10, 'max': 12, 'band': 4.0},
        {'min': 0, 'max': 9, 'band': 3.5}
    ]
}


class AppHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/db':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(self._read_db().encode('utf-8'))
            return
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/db':
            length = int(self.headers.get('Content-Length', '0'))
            body = self.rfile.read(length).decode('utf-8')
            try:
                payload = json.loads(body) if body else DEFAULT_DB
            except json.JSONDecodeError:
                payload = DEFAULT_DB
            self._write_db(payload)
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'ok': True}).encode('utf-8'))
            return
        self.send_error(404)

    def _read_db(self):
        if not os.path.exists(DB_PATH):
            self._write_db(DEFAULT_DB)
        with open(DB_PATH, 'r', encoding='utf-8') as f:
            return f.read()

    def _write_db(self, payload):
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(DB_PATH, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
            f.write('\n')


if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8000'))
    host = '0.0.0.0'
    server = ThreadingHTTPServer((host, port), AppHandler)
    print(f'Serving IELTS Assistant at http://localhost:{port}/')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
