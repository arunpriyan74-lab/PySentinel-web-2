"""Website uptime checks for PySentinel (Week 3)."""
import csv
import os
import time
from collections import defaultdict
from datetime import datetime

import requests

CSV_FILE = "uptime.csv"
CSV_HEADER = ["time", "url", "status_code", "response_ms", "status"]


class WebsiteCheck:
    """Sends a GET request and reports OK / WARN / FAIL."""

    def __init__(self, url, timeout=5, slow_ms=1500, expected_text=None):
        self.url = url
        self.name = f"Website {url}"
        self.timeout = timeout          # always set, so we never hang
        self.slow_ms = slow_ms
        self.expected_text = expected_text  # stretch goal
        self.status = None
        self.detail = ""
        self.status_code = ""
        self.response_ms = ""

    def run(self):
        start = time.perf_counter()
        try:
            response = requests.get(self.url, timeout=self.timeout)
            self.response_ms = round((time.perf_counter() - start) * 1000)
            self.status_code = response.status_code

            if not response.ok:  # requests does NOT raise for 404/500
                self.status = "FAIL"
                self.detail = f"Bad status code {response.status_code}"
            elif (self.expected_text
                  and self.expected_text.lower() not in response.text.lower()):
                self.status = "FAIL"
                self.detail = f"Page loaded but '{self.expected_text}' not found"
            elif self.response_ms > self.slow_ms:
                self.status = "WARN"
                self.detail = f"Slow response: {self.response_ms} ms"
            else:
                self.status = "OK"
                self.detail = f"HTTP {response.status_code} in {self.response_ms} ms"

        except requests.exceptions.Timeout:
            self.status = "FAIL"
            self.detail = f"Timed out after {self.timeout}s"
        except requests.exceptions.ConnectionError:
            self.status = "FAIL"
            self.detail = "Connection failed (DNS error, server down, or no internet)"
        except requests.exceptions.RequestException as e:
            self.status = "FAIL"
            self.detail = f"Request error: {e}"

        self.log_to_csv()
        return self

    def log_to_csv(self):
        new_file = not os.path.exists(CSV_FILE) or os.path.getsize(CSV_FILE) == 0
        with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if new_file:
                writer.writerow(CSV_HEADER)
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                self.url, self.status_code, self.response_ms, self.status,
            ])

    def __str__(self):
        return f"[{self.status}] {self.name} - {self.detail}"


def load_website_checks(config):
    """Build WebsiteCheck objects from config['sites'].

    Each entry can be a plain URL string or a dict like
    {"url": "https://example.com", "expected_text": "Example"}.
    """
    checks = []
    for site in config.get("sites", []):
        if isinstance(site, str):
            checks.append(WebsiteCheck(site))
        else:
            checks.append(WebsiteCheck(
                site["url"],
                expected_text=site.get("expected_text"),
            ))
    return checks


def uptime_report(csv_file=CSV_FILE):
    """Print uptime % (OK or WARN = up) and average response time per site."""
    if not os.path.exists(csv_file):
        print("No uptime.csv yet - run the monitor first.")
        return

    stats = defaultdict(lambda: {"total": 0, "up": 0, "ms": []})
    with open(csv_file, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            s = stats[row["url"]]
            s["total"] += 1
            if row["status"] in ("OK", "WARN"):
                s["up"] += 1
            if row["response_ms"]:
                s["ms"].append(float(row["response_ms"]))

    print(f"{'URL':<40} {'Checks':>6} {'Uptime':>8} {'Avg ms':>8}")
    print("-" * 66)
    for url, s in stats.items():
        pct = s["up"] / s["total"] * 100
        avg = f"{sum(s['ms']) / len(s['ms']):.0f}" if s["ms"] else "n/a"
        print(f"{url:<40} {s['total']:>6} {pct:>7.1f}% {avg:>8}")
