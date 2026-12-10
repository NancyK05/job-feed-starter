import io, json
from jobfeed.feed import load, search, fresher_feed
from jobfeed.server import app

JOBS = load()

def test_search_defaults_to_freshers_newest_first():
    rows = search(JOBS)
    assert rows and all(r["experience"] for r in rows)
    dates = [r["posted_on"] for r in rows]
    assert dates == sorted(dates, reverse=True)
    assert len(rows) == len(fresher_feed(JOBS))

def test_city_filter_uses_aliases_and_case():
    a, b = search(JOBS, city="bangalore"), search(JOBS, city="BENGALURU")
    assert a and a == b and all(r["city"] == "Bengaluru" for r in a)

def test_role_filter_is_case_insensitive():
    rows = search(JOBS, role_contains="ANALYST")
    assert rows and all("analyst" in r["title"].lower() for r in rows)

def test_fresher_only_false_returns_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))

def test_no_duplicates_in_feed():
    keys = [(r["company"].lower(), r["title"].lower(), r["city"]) for r in search(JOBS, fresher_only=False)]
    assert len(keys) == len(set(keys))

def _get(path, qs="", method="GET"):
    out = {}
    env = {"REQUEST_METHOD": method, "PATH_INFO": path, "QUERY_STRING": qs, "wsgi.input": io.BytesIO()}
    body = b"".join(app(env, lambda s, h: out.update(status=s)))
    return out["status"], json.loads(body)

def test_endpoint():
    status, rows = _get("/jobs", "city=Pune&q=analyst")
    assert status.startswith("200") and rows == search(JOBS, city="Pune", role_contains="analyst")
    assert _get("/nope")[0].startswith("404")
    assert _get("/jobs", method="POST")[0].startswith("405")