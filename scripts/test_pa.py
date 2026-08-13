"""
Automated test runner for the PA AI backend. Runs a full test sequence
against a live server (local or Railway) with proper spacing between
calls to avoid rate limits, and prints color-coded results.

Usage:
    python scripts/test_pa.py                  # tests localhost:8000
    python scripts/test_pa.py --url https://pa-ai-production.up.railway.app
"""
import argparse
import time
import sys
import httpx

GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"

BANNER = f"""{CYAN}
██████╗  █████╗       ████████╗███████╗███████╗████████╗
██╔══██╗██╔══██╗      ╚══██╔══╝██╔════╝██╔════╝╚══██╔══╝
██████╔╝███████║         ██║   █████╗  ███████╗   ██║
██╔═══╝ ██╔══██║         ██║   ██╔══╝  ╚════██║   ██║
██║     ██║  ██║         ██║   ███████╗███████║   ██║
╚═╝     ╚═╝  ╚═╝         ╚═╝   ╚══════╝╚══════╝   ╚═╝
{RESET}"""


def run_step(client: httpx.Client, base_url: str, label: str, message: str, wait_after: int = 8) -> None:
    print(f"{YELLOW}▶ {label}{RESET}")
    print(f"  → {message}")
    try:
        resp = client.post(f"{base_url}/chat", json={"message": message}, timeout=30.0)
        if resp.status_code == 200:
            reply = resp.json().get("reply", "")
            print(f"  {GREEN}✓ 200 OK{RESET}")
            print(f"  ← {reply[:300]}")
        else:
            print(f"  {RED}✗ {resp.status_code}{RESET}")
            print(f"  ← {resp.text[:300]}")
    except Exception as e:  # noqa: BLE001
        print(f"  {RED}✗ Request failed: {e}{RESET}")

    print()
    if wait_after:
        time.sleep(wait_after)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="Base URL of the PA AI server")
    parser.add_argument("--wait", type=int, default=8, help="Seconds to wait between steps (avoids rate limits)")
    args = parser.parse_args()

    print(BANNER)
    print(f"{CYAN}Testing: {args.url}{RESET}\n")

    steps = [
        ("Health check", None, None),
        ("Add todo #1", "add a todo to buy guitar strings", args.wait),
        ("Add todo #2", "add a todo to revise DSA topics", args.wait),
        ("List todos", "what's on my todo list", args.wait),
        ("Complete a todo", "mark buy guitar strings as done", args.wait),
        ("Web search", "search the web for the latest iPhone price in India", args.wait),
        ("Memory recall", "summarize everything you know about me right now", 0),
    ]

    with httpx.Client() as client:
        for label, message, wait in steps:
            if message is None:
                print(f"{YELLOW}▶ {label}{RESET}")
                try:
                    resp = client.get(f"{args.url}/health", timeout=10.0)
                    if resp.status_code == 200:
                        print(f"  {GREEN}✓ {resp.json()}{RESET}\n")
                    else:
                        print(f"  {RED}✗ {resp.status_code}{RESET}\n")
                        sys.exit(1)
                except Exception as e:  # noqa: BLE001
                    print(f"  {RED}✗ Server unreachable: {e}{RESET}\n")
                    sys.exit(1)
                continue
            run_step(client, args.url, label, message, wait)

    print(f"{GREEN}All steps completed.{RESET}")


if __name__ == "__main__":
    main()