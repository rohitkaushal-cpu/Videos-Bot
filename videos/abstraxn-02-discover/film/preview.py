"""Serve this film folder so you can watch/scrub the film live, with NO render.
    python -I -X utf8 preview.py
Then open the printed URL. _preview.html drives film.html's init()/render() in real
time (scrub, play = space, arrows = step a frame, scene buttons jump). Nothing is
rendered, so review costs no render time and no tokens. Ctrl+C to stop.
"""
import http.server, socketserver, functools, sys
from pathlib import Path

HERE = Path(__file__).parent
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8088
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(HERE))

for p in range(PORT, PORT + 20):
    try:
        with socketserver.TCPServer(("127.0.0.1", p), Handler) as httpd:
            print(f"\n  Live preview  ->  http://localhost:{p}/_preview.html\n  (Ctrl+C to stop)\n", flush=True)
            httpd.serve_forever()
        break
    except OSError:
        continue
