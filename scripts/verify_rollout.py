"""Fail unless the live site answers only with the revision that was just deployed.

CapRover can report success while Docker pauses a rollout, which leaves the old
and new versions answering side by side. One request can't show that, so this
asks for a run of matching answers in a row.
"""

import argparse
import time
import urllib.error
import urllib.request


def live_revision(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "lvtd-deploy-check"})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.read(200).decode("utf-8", "replace").strip()
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        return f"error: {error}"


def wait_for_rollout(
    fetch, expected: str, matches: int = 30, timeout: float = 420, interval: float = 1
) -> bool:
    deadline = time.monotonic() + timeout
    streak = 0
    last_other = "nothing yet"
    while time.monotonic() < deadline:
        revision = fetch()
        if revision == expected:
            streak += 1
            if streak >= matches:
                return True
        else:
            streak = 0
            last_other = revision
        time.sleep(interval)
    print(f"Expected {expected}; the last different answer was: {last_other}")
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--expected-revision", required=True)
    args = parser.parse_args()
    if not wait_for_rollout(lambda: live_revision(args.url), args.expected_revision):
        raise SystemExit("The new version isn't answering every request.")
    print("Every request in the final run got the new version.")


if __name__ == "__main__":
    main()
