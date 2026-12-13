import argparse
import time
from concurrent.futures import ThreadPoolExecutor

import requests


def send_request(target: str, inject_errors: bool, index: int) -> int:
    """Send a single HTTP GET request, optionally injecting a 500 error."""
    params = {"inject_error": "true"} if (inject_errors and index % 5 == 0) else {}
    try:
        response = requests.get(target, params=params, timeout=5)
        return response.status_code
    except requests.RequestException:
        return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Automated Load Simulator for EventManager")
    parser.add_argument("--target", default="http://localhost/events/", help="Target URL")
    parser.add_argument("--rate", type=int, default=20, help="Requests per second")
    parser.add_argument("--inject-errors", action="store_true", help="Inject periodic 5xx errors")
    parser.add_argument("--duration", type=int, default=0, help="Optional duration in seconds (0 = infinite)")
    args = parser.parse_args()

    print(f"Starting load simulation -> target={args.target}, rate={args.rate} req/s, inject_errors={args.inject_errors}")
    start_time = time.monotonic()
    counter = 0

    with ThreadPoolExecutor(max_workers=min(32, max(4, args.rate))) as executor:
        try:
            while True:
                batch_start = time.monotonic()
                futures = [
                    executor.submit(send_request, args.target, args.inject_errors, counter + i)
                    for i in range(args.rate)
                ]
                statuses = [f.result() for f in futures]
                counter += len(statuses)
                errors = sum(1 for s in statuses if s >= 500 or s == 0)
                print(f"Sent {len(statuses)} requests (total={counter}, errors={errors})")

                if args.duration and (time.monotonic() - start_time) >= args.duration:
                    break

                elapsed = time.monotonic() - batch_start
                if elapsed < 1.0:
                    time.sleep(1.0 - elapsed)
        except KeyboardInterrupt:
            print("\nLoad simulation stopped.")


if __name__ == "__main__":
    main()
