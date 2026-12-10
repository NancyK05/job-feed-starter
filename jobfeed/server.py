"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first.

Plain WSGI, no dependencies. Run locally:  python -m jobfeed.server
Deploy anywhere that runs WSGI:            gunicorn jobfeed.server:app
Optional query param: fresher_only=false to include experienced posts too.
"""
import json
from urllib.parse import parse_qs

from .feed import load, search

JOBS = load()


def app(environ, start_response):
    def reply(status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        start_response(status, [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Access-Control-Allow-Origin", "*"),
        ])
        return [body]

    if environ["REQUEST_METHOD"] != "GET":
        return reply("405 Method Not Allowed", {"error": "use GET"})
    if environ["PATH_INFO"].rstrip("/") != "/jobs":
        return reply("404 Not Found", {"error": "try GET /jobs?city=Pune&q=analyst"})

    qs = parse_qs(environ.get("QUERY_STRING", ""))
    first = lambda k: qs.get(k, [None])[0]
    fresher_only = (first("fresher_only") or "true").lower() not in ("false", "0", "no")
    return reply("200 OK", search(JOBS, city=first("city"), role_contains=first("q"), fresher_only=fresher_only))


if __name__ == "__main__":
    from wsgiref.simple_server import make_server
    print("http://127.0.0.1:8000/jobs?city=Pune&q=analyst")
    make_server("127.0.0.1", 8000, app).serve_forever()