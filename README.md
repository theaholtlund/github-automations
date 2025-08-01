# GitHub Automation Jobs

Various scripts to perform analysis and operations on GitHub content.

## Running the Project

### Create a Virtual Environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

### Install the Requirements

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a .env file in the project root with the following content:

```bash
GENERAL_GITHUB_TOKEN="YOUR-GITHUB-TOKEN"
GENERAL_GITHUB_LOGIN="YOUR-GITHUB-USERNAME"
```

### Run the Project Files

```bash
python commit-activity.py
```
