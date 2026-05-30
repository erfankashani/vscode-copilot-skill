"""Step 02: Read HTML artifact and publish to Confluence Cloud."""
import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from atlassian import Confluence


def log_and_print(message: str, log_file: Path) -> None:
    """Write message to stdout and append to the work-log file."""
    print(message)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(message + "\n")


def resolve_work_log(skill_name: str, run_ts: str) -> Path:
    skill_dir = Path(__file__).resolve().parents[1]
    return skill_dir / "work-logs" / f"worklogs_{run_ts}.md"


def write_step_header(log_file: Path, skill_name: str, run_ts: str) -> None:
    if not log_file.exists():
        workspace = Path(__file__).resolve().parents[4]
        header = (
            f"# Work Log: {skill_name}\n"
            f"**Run**: {run_ts}\n"
            f"**Workspace**: {workspace}\n\n"
            f"---\n\n"
        )
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(log_file, "w", encoding="utf-8") as f:
            f.write(header)

    now = datetime.now(timezone.utc).isoformat()
    step_header = (
        f"## Step 02: publish\n"
        f"**Script**: `script/step_02_publish.py`\n"
        f"**Started**: {now}\n\n"
        f"### Script Output\n"
        f"```\n"
    )
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(step_header)


def write_step_footer(log_file: Path) -> None:
    with open(log_file, "a", encoding="utf-8") as f:
        f.write("```\n\n---\n\n")


def _load_env_file() -> None:
    """Load variables from the skill's .env file into os.environ (does not override existing)."""
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key, value = key.strip(), value.strip()
            if key and key not in os.environ:
                os.environ[key] = value


def _load_credentials() -> dict:
    """Load Confluence credentials from environment variables (with .env fallback)."""
    _load_env_file()

    url = os.environ.get("CONFLUENCE_URL")
    email = os.environ.get("CONFLUENCE_EMAIL")
    token = os.environ.get("CONFLUENCE_API_TOKEN")

    missing = []
    if not url:
        missing.append("CONFLUENCE_URL")
    if not email:
        missing.append("CONFLUENCE_EMAIL")
    if not token:
        missing.append("CONFLUENCE_API_TOKEN")

    if missing:
        raise EnvironmentError(
            f"Missing environment variables: {', '.join(missing)}"
        )

    return {"url": url, "username": email, "password": token}


def _connect(credentials: dict) -> Confluence:
    """Create a Confluence client connection."""
    return Confluence(
        url=credentials["url"],
        username=credentials["username"],
        password=credentials["password"]
    )


def _build_page_url(base_url: str, page_id) -> str:
    """Build the web URL for a Confluence page."""
    base = base_url.rstrip("/")
    if base.endswith("/wiki"):
        return f"{base}/pages/viewpage.action?pageId={page_id}"
    return f"{base}/wiki/pages/viewpage.action?pageId={page_id}"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Step 02: publish — read HTML artifact and publish to Confluence Cloud"
    )
    parser.add_argument(
        "--html-file", required=True,
        help="Path to the HTML artifact from step 01"
    )
    parser.add_argument("--title", required=True, help="Confluence page title")
    parser.add_argument("--space-key", required=True, help="Confluence space key")
    parser.add_argument("--page-id", default=None, help="Existing page ID (required for update mode)")
    parser.add_argument("--parent-page-id", default=None, help="Parent page ID (required for create/upsert)")
    parser.add_argument(
        "--mode", required=True, choices=["create", "upsert", "update"],
        help="Publish mode: create, upsert, or update"
    )
    parser.add_argument("--run-ts", required=True, help="Run timestamp YYYYMMDD_HHMMSS")
    parser.add_argument("--skill-name", required=True, help="Kebab-case skill name")
    args = parser.parse_args()

    log_file = resolve_work_log(args.skill_name, args.run_ts)
    write_step_header(log_file, args.skill_name, args.run_ts)

    try:
        # Validate mode-specific requirements
        if args.mode == "update" and not args.page_id:
            log_and_print("ERROR: --page-id is required for update mode.", log_file)
            write_step_footer(log_file)
            sys.exit(2)
        if args.mode in ("create", "upsert") and not args.parent_page_id:
            log_and_print("ERROR: --parent-page-id is required for create/upsert mode.", log_file)
            write_step_footer(log_file)
            sys.exit(2)

        # Read HTML artifact
        html_path = Path(args.html_file)
        if not html_path.exists():
            log_and_print(f"ERROR: HTML artifact not found: {html_path}", log_file)
            write_step_footer(log_file)
            sys.exit(2)

        body = html_path.read_text(encoding="utf-8")
        log_and_print(f"HTML artifact loaded: {html_path} ({len(body)} chars)", log_file)
        log_and_print(f"Title: {args.title}", log_file)
        log_and_print(f"Space: {args.space_key}", log_file)
        log_and_print(f"Mode: {args.mode}", log_file)

        # Connect
        credentials = _load_credentials()
        confluence = _connect(credentials)
        log_and_print("Confluence connection established.", log_file)

        result = None

        if args.mode == "create":
            log_and_print(f"Creating page under parent {args.parent_page_id}...", log_file)
            result = confluence.create_page(
                space=args.space_key,
                title=args.title,
                body=body,
                parent_id=args.parent_page_id,
                type="page",
                representation="storage",
                full_width=True
            )

        elif args.mode == "upsert":
            log_and_print(f"Upserting page under parent {args.parent_page_id}...", log_file)
            result = confluence.update_or_create(
                parent_id=args.parent_page_id,
                title=args.title,
                body=body,
                representation="storage",
                full_width=True
            )

        elif args.mode == "update":
            log_and_print(f"Updating existing page {args.page_id}...", log_file)
            result = confluence.update_page(
                page_id=args.page_id,
                title=args.title,
                body=body,
                representation="storage",
                full_width=True
            )

        # Extract page ID from result
        page_id = result.get("id") if isinstance(result, dict) else args.page_id
        page_url = _build_page_url(credentials["url"], page_id)

        log_and_print(f"Page published successfully.", log_file)
        log_and_print(f"PAGE_ID={page_id}", log_file)
        log_and_print(f"PAGE_URL={page_url}", log_file)

        # Print structured output for agent consumption
        output = json.dumps({
            "status": "success",
            "page_id": str(page_id),
            "page_url": page_url,
            "title": args.title,
            "space_key": args.space_key,
            "mode": args.mode
        })
        log_and_print(output, log_file)

        write_step_footer(log_file)
        sys.exit(0)

    except EnvironmentError as e:
        log_and_print(f"ERROR: {e}", log_file)
        write_step_footer(log_file)
        sys.exit(2)

    except Exception as e:
        log_and_print(f"ERROR: Confluence API call failed: {e}", log_file)
        write_step_footer(log_file)
        sys.exit(2)


if __name__ == "__main__":
    main()
