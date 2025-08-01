#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Find the lowest non-zero daily count of contributions
on your GitHub profile (as shown in the calendar)
during the 2025 calendar year.
"""

import os
import sys
import requests
from datetime import datetime, timezone
from collections import defaultdict
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Retrieve GitHub token and login from environment variables
TOKEN = os.getenv("GENERAL_GITHUB_TOKEN") or os.getenv("GITHUB_TOKEN")
if not TOKEN:
    print("Error: must set GENERAL_GITHUB_TOKEN or GITHUB_TOKEN.", file=sys.stderr)
    sys.exit(1)

LOGIN = os.getenv("GENERAL_GITHUB_LOGIN") or os.getenv("GITHUB_LOGIN")
if not LOGIN:
    print("Error: must set GENERAL_GITHUB_LOGIN or GITHUB_LOGIN.", file=sys.stderr)
    sys.exit(1)

# Define GraphQL endpoint and date range
GQL_ENDPOINT = "https://api.github.com/graphql"
date_from = "2025-01-01T00:00:00Z"
date_to = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# Define GraphQL query
query = """
query($login:String!,$from:DateTime!,$to:DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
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

# Prepare headers and payload for the request
headers = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json"
}

payload = {"query": query, "variables": {"login": LOGIN, "from": date_from, "to": date_to}}

# Send POST request to GitHub GraphQL API
print("Sending request to GitHub GraphQL API...")
try:
    resp = requests.post(GQL_ENDPOINT, json=payload, headers=headers, timeout=10)
    resp.raise_for_status()
    print("Request successful.")
except requests.exceptions.Timeout:
    print("Error: The request timed out.", file=sys.stderr)
    sys.exit(1)
except requests.exceptions.RequestException as e:
    print(f"Error: An error occurred during the request: {e}", file=sys.stderr)
    sys.exit(1)

# Parse the response JSON
try:
    rc = resp.json()
    if "errors" in rc:
        print("GraphQL errors:", rc["errors"], file=sys.stderr)
        sys.exit(1)
except ValueError:
    print("Error: Failed to parse JSON response.", file=sys.stderr)
    sys.exit(1)

# Extract user data from the response
user = rc.get("data", {}).get("user")
if not user:
    print("Error: User not found — check login name and token scopes.", file=sys.stderr)
    sys.exit(1)

# Extract contribution calendar data
cal = user["contributionsCollection"]["contributionCalendar"]
weeks = cal.get("weeks", [])

# Initialize dictionary to store daily contribution counts
day_counts = {}
for week in weeks:
    for day in week.get("contributionDays", []):
        date = day["date"]
        count = day["contributionCount"]
        day_counts[date] = count

# Filter out days with zero contributions
valid = {d: c for d, c in day_counts.items() if c > 0}
if not valid:
    print("No non-zero contributions found during 2025.")
    sys.exit(0)

# Find the day with the lowest non-zero contribution count
date_min = min(valid, key=lambda d: (valid[d], d))
commits_min = valid[date_min]

# Output the result
print(f"Lowest day on GitHub profile calendar in 2025: {date_min}, contributions = {commits_min}")
