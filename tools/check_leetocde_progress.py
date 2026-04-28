#!/usr/bin/env python3

import argparse
import json
import sys
from pathlib import Path

import requests


LEETCODE_GRAPHQL_URL = "https://leetcode.com/graphql"


QUERY = """
query getUserProfile($username: String!) {
  matchedUser(username: $username) {
    username
    submitStats: submitStatsGlobal {
      acSubmissionNum {
        difficulty
        count
      }
    }
  }
}
"""


def fetch_leetcode_stats(username: str) -> dict:
    payload = {
        "query": QUERY,
        "variables": {"username": username},
    }

    headers = {
        "Content-Type": "application/json",
        "Referer": f"https://leetcode.com/{username}/",
        "User-Agent": "Mozilla/5.0",
    }

    response = requests.post(
        LEETCODE_GRAPHQL_URL,
        json=payload,
        headers=headers,
        timeout=20,
    )

    response.raise_for_status()
    data = response.json()

    if data.get("errors"):
        raise RuntimeError(data["errors"])

    user = data.get("data", {}).get("matchedUser")
    if user is None:
        raise ValueError(f"No LeetCode user found for username: {username}")

    counts = {
        item["difficulty"]: item["count"]
        for item in user["submitStats"]["acSubmissionNum"]
    }

    return {
        "username": user["username"],
        "total_solved": counts.get("All", 0),
        "easy_solved": counts.get("Easy", 0),
        "medium_solved": counts.get("Medium", 0),
        "hard_solved": counts.get("Hard", 0),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check how many LeetCode problems a user has solved."
    )

    parser.add_argument(
        "username",
        help="LeetCode username, for example: leetcode_user123",
    )

    parser.add_argument(
        "--output-json",
        default="leetcode_progress.json",
        help="Path to save JSON report.",
    )

    args = parser.parse_args()

    try:
        stats = fetch_leetcode_stats(args.username)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print("\nLeetCode Progress")
    print("=" * 40)
    print(f"Username: {stats['username']}")
    print(f"Total solved:  {stats['total_solved']}")
    print(f"Easy solved:   {stats['easy_solved']}")
    print(f"Medium solved: {stats['medium_solved']}")
    print(f"Hard solved:   {stats['hard_solved']}")

    output_path = Path(args.output_json)
    output_path.write_text(json.dumps(stats, indent=2))

    print(f"\nSaved JSON report to: {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())