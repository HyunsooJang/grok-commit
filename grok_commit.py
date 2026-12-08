#!/usr/bin/env python3
"""grok-commit: write a git commit message from your staged diff using the Grok (xAI) API.

Zero dependencies (Python 3.8+ standard library only).

Usage:
    export XAI_API_KEY=...        # https://console.x.ai
    git add -p
    grok-commit                   # print a suggested message
    grok-commit --commit          # print it and run `git commit -m ...`
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

API_URL = os.environ.get("XAI_BASE_URL", "https://api.x.ai/v1") + "/chat/completions"
DEFAULT_MODEL = os.environ.get("GROK_MODEL", "grok-4")
MAX_DIFF_CHARS = 30000

SYSTEM_PROMPT = (
    "You write git commit messages in the Conventional Commits style. "
    "Reply with ONLY the commit message: a subject line of at most 72 characters "
    "(type(scope): summary, imperative mood), then optionally a blank line and a short "
    "body explaining what changed and why. No code fences, no commentary."
)


def staged_diff():
    result = subprocess.run(
        ["git", "diff", "--staged", "--no-color"],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        sys.exit(f"git error: {result.stderr.strip()}")
    return result.stdout


def ask_grok(diff, model, api_key):
    if len(diff) > MAX_DIFF_CHARS:
        diff = diff[:MAX_DIFF_CHARS] + "\n...[diff truncated]"
    payload = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Write a commit message for this diff:\n\n" + diff},
        ],
    }
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        sys.exit(f"Grok API error {e.code}: {e.read().decode('utf-8', 'replace')}")
    except urllib.error.URLError as e:
        sys.exit(f"Network error: {e.reason}")
    return data["choices"][0]["message"]["content"].strip()


def main():
    parser = argparse.ArgumentParser(description="Generate a commit message with Grok.")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Grok model (default: %(default)s)")
    parser.add_argument("--commit", action="store_true", help="run git commit with the message")
    args = parser.parse_args()

    api_key = os.environ.get("XAI_API_KEY")
    if not api_key:
        sys.exit("Set XAI_API_KEY first (get one at https://console.x.ai).")

    diff = staged_diff()
    if not diff.strip():
        sys.exit("Nothing staged. Run `git add` first.")

    message = ask_grok(diff, args.model, api_key)
    print(message)

    if args.commit:
        subprocess.run(["git", "commit", "-m", message], check=True)


if __name__ == "__main__":
    main()
