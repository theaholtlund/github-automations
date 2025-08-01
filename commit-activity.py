"""
Find all dates within a given year whose GitHub contribution-calendar commits are lowest,
considering all dates from the start of the year and until the current date.
"""

# Import required libraries
import os
import sys
import requests
from datetime import datetime, timezone
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set the year for the contributions
YEAR = 2025

# Fetch the GitHub token and login from environment variables
TOKEN = os.getenv("GENERAL_GITHUB_TOKEN") or os.getenv("GITHUB_TOKEN")
if not TOKEN:
    print("Error: Missing GENERAL_GITHUB_TOKEN or GITHUB_TOKEN", file=sys.stderr)
    sys.exit(1)

LOGIN = os.getenv("GENERAL_GITHUB_LOGIN") or os.getenv("GITHUB_LOGIN")
if not LOGIN:
    print("Error: Missing GENERAL_GITHUB_LOGIN or GITHUB_LOGIN", file=sys.stderr)
    sys.exit(1)

# Define the GitHub GraphQL endpoint
GQL_ENDPOINT = "https://api.github.com/graphql"

# Request entire year, but filter later
from_date = f"{YEAR}-01-01T00:00:00Z"
to_date = f"{YEAR}-12-31T23:59:59Z"
today = datetime.now(timezone.utc).date()

# Define the GraphQL query to fetch contribution calendar data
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

# Send the request to GitHub GraphQL API
resp = requests.post(
    GQL_ENDPOINT,
    json={"query": query, "variables": {"login": LOGIN, "from": from_date, "to": to_date}},
    headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/json"},
    timeout=15,
)

# Check for errors in the response
if resp.status_code != 200:
    print("GitHub HTTP error:", resp.status_code, resp.text, file=sys.stderr)
    sys.exit(1)

body = resp.json()
if "errors" in body:
    print("GraphQL errors:", body["errors"], file=sys.stderr)
    sys.exit(1)

# Extract user data from the response
user = body.get("data", {}).get("user")
if not user:
    print("Error: User not found.", file=sys.stderr)
    sys.exit(1)

weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
day_counts = {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}

# Keep only dates until today in UTC format
past = {
    date_str: count
    for date_str, count in day_counts.items()
    if datetime.fromisoformat(date_str).date() <= today
}

if not past:
    print(f"No contribution days up to {today}.")
    sys.exit(0)

min_count = min(past.values())
lowest = sorted(d for d, c in past.items() if c == min_count)

# Output the results
if len(lowest) == 1:
    print(f"Lowest count is {min_count}, on {lowest[0]}")
else:
    print(f"Lowest count is {min_count}, on the following {len(lowest)} dates:")
    for d in lowest:
        print(" •", d)
