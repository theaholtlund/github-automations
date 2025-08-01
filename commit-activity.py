"""
Find all days in a specified year with the lowest non-zero GitHub profile
commit contributions, as shown in the GitHub contribution calendar overview.
"""

# Import required libraries
import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set the year for the contributions
YEAR = 2025

# Fetch GitHub token and login from environment variables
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

# Set the date range for the specified year
date_from = f"{YEAR}-01-01T00:00:00Z"
date_to = f"{YEAR}-12-31T23:59:59Z"

# Define the GraphQL query to fetch contribution calendar data
query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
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

# Prepare the request payload
payload = {
    "query": query,
    "variables": {"login": LOGIN, "from": date_from, "to": date_to}
}

# Set request headers
headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json"
}

# Send the request to GitHub GraphQL API
resp = requests.post(GQL_ENDPOINT, json=payload, headers=headers)

# Check for errors in the response
if resp.status_code != 200:
    print("GitHub HTTP error:", resp.status_code, resp.text, file=sys.stderr)
    sys.exit(1)

json_resp = resp.json()
if "errors" in json_resp:
    print("GraphQL errors:", json_resp["errors"], file=sys.stderr)
    sys.exit(1)

# Extract user data from the response
user = json_resp.get("data", {}).get("user")
if not user:
    print("Error: user not found — check login and token scopes", file=sys.stderr)
    sys.exit(1)

# Gather daily contribution counts
day_counts = {
    day["date"]: day["contributionCount"]
    for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]
    for day in week["contributionDays"]
}

# Filter out zero-contribution days
valid = {d: c for d, c in day_counts.items() if c > 0}
if not valid:
    print(f"No non-zero contributions in {YEAR}.")
    sys.exit(0)

# Find the minimum contribution count and the corresponding days
min_count = min(valid.values())
days_with_min = sorted(day for day, count in valid.items() if count == min_count)

# Output the results
if len(days_with_min) == 1:
    print(f"Lowest day: {days_with_min[0]}, contributions = {min_count}")
else:
    print(f"Lowest count = {min_count} on {len(days_with_min)} dates:")
    for date in days_with_min:
        print(f" • {date}")
