"""Use a loopback-only temporary origin so tests also work in managed browsers."""
import contextlib
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread


class LocalHandler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        if args[1:2] != ('200',):
            super().log_message(fmt, *args)


@contextlib.contextmanager
def serve(path):
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(LocalHandler, directory=str(path.resolve()))) as httpd:
        worker = Thread(target=httpd.serve_forever, daemon=True)
        worker.start()
        try:
            yield 'http://127.0.0.1:%s/' % httpd.server_port
        finally:
            httpd.shutdown()
            worker.join()
