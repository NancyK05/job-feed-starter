"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path="data/jobs.json"):
    # Works from any working directory: fall back to the repo root for relative paths.
    if not os.path.isabs(path) and not os.path.exists(path):
        path = os.path.join(_ROOT, path)
    with open(path) as f:
        return json.load(f)


def _squash(text):
    """Trim and collapse inner whitespace."""
    return " ".join(text.split())


def normalize_city(city):
    c = _squash(city)
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # "0-2 yrs" accepts 0 years, "1-3 years" accepts 1: the LOWEST number counts, not the last.
    return min(int(n) for n in nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1


def _dedupe_key(job):
    # Case-insensitive; city goes through normalize_city so "bangalore" == "Bengaluru".
    # The URL is deliberately NOT part of the key (tracking params like ?utm_source change it).
    return (
        _squash(job["company"]).lower(),
        _squash(job["title"]).lower(),
        normalize_city(job["city"]).lower(),
    )


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city, ignoring case)."""
    seen, out = set(), []
    for j in jobs:
        k = _dedupe_key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def _clean(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]


def fresher_feed(jobs):
    return [j for j in _clean(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned, de-duplicated jobs, optionally filtered, newest first.

    city           matched after normalising, so 'bangalore', 'Bangalore' and 'Bengaluru' all work.
    role_contains  case-insensitive substring of the job title.
    fresher_only   True (default) keeps only fresher posts.
    """
    rows = fresher_feed(jobs) if fresher_only else _clean(jobs)
    if city and city.strip():
        want = normalize_city(city).lower()
        rows = [j for j in rows if j["city"].lower() == want]
    if role_contains and role_contains.strip():
        needle = _squash(role_contains).lower()
        rows = [j for j in rows if needle in _squash(j["title"]).lower()]
    rows.sort(key=lambda j: j["id"])                         # stable tie-break
    rows.sort(key=lambda j: j["posted_on"], reverse=True)    # newest first (ISO dates sort as text)
    return rows