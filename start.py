from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from build import DIST, ROOT, build


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path.split('?')[0] == '/data/valve.zip':
            return str(ROOT / 'data/valve.zip')
        return super().translate_path(path)


if __name__ == '__main__':
    if not (DIST / 'index.html').is_file():
        build()
    with ThreadingHTTPServer(('127.0.0.1', 8082), partial(Handler, directory=DIST)) as server:
        print('Half-Life: http://127.0.0.1:8082/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
