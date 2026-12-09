# Adding a programme source

A source is one function in `scripts/scan.py` that returns a list of
programme records. Add one when a database or national portal lists master's
programmes on public pages or a public API that scripts may read.

## Before you write it

- Check the site's terms and robots.txt. Skip anything behind a login, a bot
  check or a "no automated access" clause: those belong in the watchlist (one
  programme page at a time) or in `scripts/import_programs.py` (a list the
  candidate collected in their browser).
- Prefer a JSON API the site's own search page calls. Open the browser's
  network tab on the search page and look for a request returning JSON.
- Note the page size and how paging works.

## The function

```python
def src_example(query, pages):
    out = []
    for page in range(pages):
        raw = fetch("https://programmes.example/api?" + urllib.parse.urlencode({"q": query, "page": page}))
        for item in json.loads(raw or "{}").get("results", []):
            out.append(program(
                "example", item["url"], text(item["name"]),
                org=text(item.get("university", "")), country="Exampleland", city=text(item.get("city", "")),
                deadline=parse_date(item.get("deadline", "")), degree="Master",
                languages=", ".join(item.get("languages", [])), tuition=text(item.get("fees", "")),
                duration=text(item.get("duration", "")), field=text(item.get("subject", ""))))
        if len(...) < page_size:
            break
    return out
```

- Use `fetch()` (curl, paced, one retry), `text()` (strip HTML), `parse_date()`.
- Put the programme's own page in `url` when the source links to it; the
  database page is fine when it does not, `evaluate` follows through.
- A source that lists everything regardless of the query is a feed: accept
  `query == "__all__"` only, cache the result, and add its name to `FEEDS`.
- Never let one bad item raise: skip it.

## Wire it up

1. Add it to `SOURCES` (and `FEEDS` if it is one).
2. Add a block for it under `sources` in `templates/search.example.json`
   (a test checks every source is there).
3. Add a parsing test in `tests/test_core.py` with a small saved sample, so a
   layout change shows up as a failing test rather than silent zeros.
4. Run `python3 scripts/doctor.py --online` and `python3 scripts/scan.py --source <name> --top 10`.
