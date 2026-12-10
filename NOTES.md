What broke: min_years used the last number (so "0-2 yrs" counted as 2), city aliases were case-sensitive, and dedupe compared raw text.
What I changed: min_years takes the lowest number, normalize_city lowercases before lookup, dedupe uses a lowercase key with a normalised city.
What I added: search() in feed.py and a /jobs endpoint in server.py (backend track).
Threw away: the frontend track (I did only one track), and a first dedupe that included the URL.
Limits: not deployed.