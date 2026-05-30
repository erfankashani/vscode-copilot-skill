"""Diagnostic: test Confluence connectivity and permissions for the service account."""
"""input your confluence credentials in the .env file and run this script to verify connectivity and permissions."""
"""run via `python .github/skills/confluence-publisher/script/diagnose_permissions.py` from the root of the repo."""
from atlassian import Confluence
from pathlib import Path
import os

# Load .env
env_path = Path(".github/skills/confluence-publisher/.env")
for line in env_path.read_text().strip().splitlines():
    if "=" in line and not line.startswith("#"):
        k, _, v = line.partition("=")
        os.environ.setdefault(k.strip(), v.strip())

url = os.environ["CONFLUENCE_URL"]
email = os.environ["CONFLUENCE_EMAIL"]
token = os.environ["CONFLUENCE_API_TOKEN"]

print(f"URL: {url}")
print(f"Email: {email}")
print(f"Token (first 10 chars): {token[:10]}...")
print()

c = Confluence(url=url, username=email, password=token)

# Test 1: Can user access Confluence at all?
print("--- Test 1: Get current user ---")
try:
    user = c.get_current_user()
    print(f"SUCCESS - User: {user}")
except Exception as e:
    print(f"FAILED: {type(e).__name__}: {e}")

# Test 2: Can user list any spaces?
print("\n--- Test 2: List spaces (limit 1) ---")
try:
    spaces = c.get_all_spaces(start=0, limit=1)
    print(f"SUCCESS - Got {len(spaces.get('results', []))} space(s)")
    if spaces.get("results"):
        print(f"  First space: {spaces['results'][0].get('key')} - {spaces['results'][0].get('name')}")
except Exception as e:
    print(f"FAILED: {type(e).__name__}: {e}")

# Test 3: Can user read the LCA space?
print("\n--- Test 3: Get space 'LCA' ---")
try:
    space = c.get_space("LCA")
    print(f"SUCCESS - Space name: {space.get('name')}")
except Exception as e:
    print(f"FAILED: {type(e).__name__}: {e}")

# Test 4: Can user read the parent page?
print("\n--- Test 4: Get parent page 4180803775 ---")
try:
    page = c.get_page_by_id("4180803775")
    print(f"SUCCESS - Page title: {page.get('title')}")
except Exception as e:
    print(f"FAILED: {type(e).__name__}: {e}")
