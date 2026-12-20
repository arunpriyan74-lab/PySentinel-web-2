# PySentinel - Week 3: Website Uptime Monitor

A Python tool that checks whether websites are up, how fast they respond,
and why they fail. Results are saved to `uptime.csv` and summarized in a report.

## Features
- GET requests with the `requests` library (every request has a timeout)
- Status: **OK** (2xx), **WARN** (slow response), **FAIL** (error or bad status code)
- Separate handling of `Timeout`, `ConnectionError` and other `RequestException`s
- Never crashes when the network is down - it reports FAIL and continues
- Optional expected-text check to catch pages that load but show an error
- CSV logging and a per-site uptime report

## Setup
```
pip install -r requirements.txt
```

## Usage
Run the checks:
```
python main.py
```
Show the report:
```
python main.py --report
```

## Configuration (`config.json`)
- `timeout` - seconds before a request gives up
- `slow_ms` - response time above this gives WARN
- `sites` - a URL string, or `{"url": "...", "expected_text": "..."}`

## Uptime definition
Uptime % = (OK + WARN checks) / total checks. WARN counts as up because the site responded.
Average response time uses only checks that got a response.

## Files
- `main.py` - command-line entry point
- `website_check.py` - `WebsiteCheck` class, CSV logging, report
- `config.json` - settings and site list
- `uptime.csv` - created automatically (git-ignored)

## Demo
(Add screenshots here)
