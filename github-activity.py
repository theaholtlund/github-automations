"""
Find all days in 2025 with the lowest non-zero GitHub profile
contributions, as shown in your GitHub contribution calendar.
Matches the counts displayed on GitHub.
"""

# Import required libraries
import os
import sys
import requests
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("GENERAL_GITHUB_TOKEN") or os.getenv("GITHUB_TOKEN")
if not TOKEN:
    print("Error: missing GENERAL_GITHUB_TOKEN or GITHUB_TOKEN", file=sys.stderr)
    sys.exit(1)

LOGIN = os.getenv("GENERAL_GITHUB_LOGIN") or os.getenv("GITHUB_LOGIN")
if not LOGIN:
    print("Error: missing GENERAL_GITHUB_LOGIN or GITHUB_LOGIN", file=sys.stderr)
    sys.exit(1)

GQL_ENDPOINT = "https://api.github.com/graphql"
date_from = "2025-01-01T00:00:00Z"
date_to   = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

query = """
query($login:String!,$from:DateTime!,$to:DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

resp = requests.post(GQL_ENDPOINT, json={"query": query, "variables": {
    "login": LOGIN,
    "from": date_from,
    "to":   date_to
}}, headers={
    "Authorization": f"Bearer {TOKEN}",
    "Accept":        "application/json"
})

if resp.status_code != 200:
    print("GitHub HTTP error:", resp.status_code, resp.text, file=sys.stderr)
    sys.exit(1)

json_resp = resp.json()
if "errors" in json_resp:
    print("GraphQL errors:", json_resp["errors"], file=sys.stderr)
    sys.exit(1)

user = json_resp.get("data", {}).get("user")
if not user:
    print("Error: user not found — check login and token scopes", file=sys.stderr)
    sys.exit(1)

# Gather daily counts
day_counts = {
    day["date"]: day["contributionCount"]
    for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]
    for day in week["contributionDays"]
}

# Filter out zero-contribution days
valid = {d: c for d, c in day_counts.items() if c > 0}
if not valid:
    print("No non-zero contributions in 2025.")
    sys.exit(0)

min_count = min(valid.values())
days_with_min = sorted(day for day, count in valid.items() if count == min_count)

if len(days_with_min) == 1:
    print(f"Lowest day: {days_with_min[0]}, contributions = {min_count}")
else:
    print(f"Lowest count = {min_count} on {len(days_with_min)} dates:")
    for date in days_with_min:
        print(f" • {date}")
