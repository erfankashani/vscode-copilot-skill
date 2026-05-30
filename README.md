# Confluence Publisher – GitHub Copilot Skill

A GitHub Copilot skill that converts a markdown file into Confluence-compatible XHTML and publishes it as a page to Confluence Cloud. Supports **create**, **upsert**, and **update** modes.

---

## Setup

### 1. Install Dependencies

Create and activate a virtual environment, then install the required packages:

**Using conda:**

```bash
conda create -n confluence-publisher python=3.10 -y
conda activate confluence-publisher
pip install -r .github/skills/confluence-publisher/script/requirements.txt
```

**Using venv:**

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r .github/skills/confluence-publisher/script/requirements.txt
```

### 2. Create a `.env` File

Create a `.env` file in the skill directory (`.github/skills/confluence-publisher/.env`) with the following structure (see `.template-env` for reference):

```
CONFLUENCE_URL=https://your-company.atlassian.net
CONFLUENCE_EMAIL=user-email
CONFLUENCE_API_TOKEN=developer-api-token-get-from-confluence-site
```

> Generate your API token at https://id.atlassian.com/manage/api-tokens

---

## Usage

### 1. Write Your Documentation

Create a markdown file in your repo, e.g. `sample_documentation.md`:

```markdown
# Sprint 12 Release Notes

## Summary

This release includes performance improvements and bug fixes for the checkout flow.

## Changes

- Reduced API response time by 40%
- Fixed cart total rounding issue
- Added retry logic for payment gateway timeouts

## Known Issues

- Dark mode toggle may flicker on first load (fix scheduled for Sprint 13)
```

### 2. Ask Copilot to Publish

Use the slash command in VS Code chat:

```
/confluence-publisher Publish sample_documentation.md to Confluence space "ENG" under parent page ID 123456 with title "Sprint 12 Release Notes" using upsert mode.

or:

/confluence-publisher Publish sample_documentation.md to confluence under the parent page url:  `https://COMPANY.atlassian.net/wiki/spaces/SPACENAME/pages/4238049123/PARENTPAGETITLE` use create mode.
```

Copilot will:

1. Convert the markdown to Confluence storage-format XHTML.
2. Publish the page to your Confluence Cloud instance.
3. Return the published page URL.

---

## Modes

| Mode | Behavior |
|------|----------|
| `create` | Creates a new page. Fails if the title already exists under the same parent. |
| `upsert` | Creates the page if it doesn't exist; updates it if it does. |
| `update` | Updates an existing page by page ID. |
