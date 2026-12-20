"""PySentinel Week 3 - Website Uptime Monitor."""
import argparse
import json
import sys

from website_check import WebsiteCheck, uptime_report


def load_config(path="config.json"):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"Config file '{path}' not found.")
    except json.JSONDecodeError as e:
        sys.exit(f"Config file '{path}' is not valid JSON: {e}")


def build_checks(config):
    timeout = config.get("timeout", 5)
    slow_ms = config.get("slow_ms", 1500)
    checks = []
    for site in config.get("sites", []):
        if isinstance(site, str):
            checks.append(WebsiteCheck(site, timeout=timeout, slow_ms=slow_ms))
        else:
            checks.append(WebsiteCheck(
                site["url"], timeout=timeout, slow_ms=slow_ms,
                expected_text=site.get("expected_text"),
            ))
    return checks


def main():
    parser = argparse.ArgumentParser(description="Website uptime monitor")
    parser.add_argument("--report", action="store_true",
                        help="show uptime %% and average response time from uptime.csv")
    args = parser.parse_args()

    if args.report:
        uptime_report()
        return

    config = load_config()
    checks = build_checks(config)
    print(f"Checking {len(checks)} websites...\n")

    counts = {"OK": 0, "WARN": 0, "FAIL": 0}
    for check in checks:
        result = check.run()
        print(result)
        counts[result.status] += 1

    print(f"\nDone: {counts['OK']} OK, {counts['WARN']} WARN, {counts['FAIL']} FAIL")


if __name__ == "__main__":
    main()
