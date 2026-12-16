import json
import sys

import requests


PING_URL = "http://127.0.0.1:5000/ping"


def main() -> int:
    try:
        response = requests.post(PING_URL, timeout=(3, 45))
    except requests.ReadTimeout:
        print("Flask did not respond to /ping within 45 seconds. Check the Flask terminal for errors.", file=sys.stderr)
        return 1
    except requests.RequestException as error:
        print(f"Flask ping request failed: {error}", file=sys.stderr)
        return 1

    print(f"HTTP status: {response.status_code}")
    try:
        result = response.json()
    except requests.exceptions.JSONDecodeError:
        print("Flask returned a response that could not be decoded as JSON.", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    success = response.status_code == 200 and isinstance(result, dict) and result.get("status") == "ok"
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
