"""Step 01: Convert markdown string to Confluence storage-format XHTML and save as artifact."""
import argparse
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import markdown
from bs4 import BeautifulSoup


def log_and_print(message: str, log_file: Path) -> None:
    """Write message to stdout and append to the work-log file."""
    print(message)
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(message + "\n")


def resolve_work_log(skill_name: str, run_ts: str) -> Path:
    skill_dir = Path(__file__).resolve().parents[1]
    return skill_dir / "work-logs" / f"worklogs_{run_ts}.md"


def resolve_artifacts_dir() -> Path:
    skill_dir = Path(__file__).resolve().parents[1]
    return skill_dir / "artifacts"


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
        f"## Step 01: convert\n"
        f"**Script**: `script/step_01_convert.py`\n"
        f"**Started**: {now}\n\n"
        f"### Script Output\n"
        f"```\n"
    )
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(step_header)


def write_step_footer(log_file: Path) -> None:
    with open(log_file, "a", encoding="utf-8") as f:
        f.write("```\n\n---\n\n")


def _convert_code_blocks_to_confluence(html: str) -> str:
    """Convert HTML <pre><code> blocks to Confluence code macro format.

    Transforms:
      <pre><code class="language-python">...</code></pre>
    Into:
      <ac:structured-macro ac:name="code">
        <ac:parameter ac:name="language">python</ac:parameter>
        <ac:plain-text-body><![CDATA[...]]></ac:plain-text-body>
      </ac:structured-macro>
    """
    soup = BeautifulSoup(html, "html.parser")

    for pre_tag in soup.find_all("pre"):
        code_tag = pre_tag.find("code")
        if not code_tag:
            continue

        # Extract language from class="language-xxx"
        language = None
        if code_tag.get("class"):
            for cls in code_tag["class"]:
                if cls.startswith("language-"):
                    language = cls[len("language-"):]
                    break

        code_content = code_tag.get_text()

        # Build Confluence code macro
        macro_parts = ['<ac:structured-macro ac:name="code">']
        if language:
            macro_parts.append(
                f'<ac:parameter ac:name="language">{language}</ac:parameter>'
            )
        macro_parts.append(
            f"<ac:plain-text-body><![CDATA[{code_content}]]></ac:plain-text-body>"
        )
        macro_parts.append("</ac:structured-macro>")
        macro_html = "".join(macro_parts)

        # Replace the <pre> tag with the macro
        new_tag = BeautifulSoup(macro_html, "html.parser")
        pre_tag.replace_with(new_tag)

    return str(soup)


def _convert_tables_to_confluence(html: str) -> str:
    """Convert plain HTML tables to Confluence-styled tables with borders and header highlighting."""
    soup = BeautifulSoup(html, "html.parser")

    for table_tag in soup.find_all("table"):
        # Add Confluence table styling
        table_tag["class"] = table_tag.get("class", []) + ["wrapped", "confluenceTable"]
        table_tag["style"] = "border-collapse: collapse; width: 100%;"

        # Style header cells
        for th in table_tag.find_all("th"):
            th["class"] = th.get("class", []) + ["confluenceTh"]
            th["style"] = (
                "border: 1px solid #ddd; padding: 8px 10px; "
                "background-color: #f2f2f2; font-weight: bold; text-align: left;"
            )

        # Style body cells
        for td in table_tag.find_all("td"):
            td["class"] = td.get("class", []) + ["confluenceTd"]
            td["style"] = "border: 1px solid #ddd; padding: 8px 10px; text-align: left;"

    return str(soup)


def _sanitize_filename(title: str) -> str:
    """Convert page title to a safe filename component."""
    sanitized = re.sub(r'[^\w\s-]', '', title)
    sanitized = re.sub(r'[\s]+', '_', sanitized)
    return sanitized.strip('_')[:80]


def markdown_to_confluence_xhtml(md_content: str) -> str:
    """Convert markdown string to Confluence storage-format XHTML."""
    html = markdown.markdown(
        md_content,
        extensions=["fenced_code", "tables", "toc"],
        output_format="html"
    )
    html = _convert_code_blocks_to_confluence(html)
    xhtml = _convert_tables_to_confluence(html)
    return xhtml


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Step 01: convert — markdown to Confluence XHTML"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--markdown-page-content",
        help="Raw markdown string to convert"
    )
    group.add_argument(
        "--markdown-file",
        help="Path to a markdown file to convert (alternative to --markdown-page-content)"
    )
    parser.add_argument("--title", required=True, help="Page title")
    parser.add_argument("--run-ts", required=True, help="Run timestamp YYYYMMDD_HHMMSS")
    parser.add_argument("--skill-name", required=True, help="Kebab-case skill name")
    args = parser.parse_args()

    log_file = resolve_work_log(args.skill_name, args.run_ts)
    write_step_header(log_file, args.skill_name, args.run_ts)

    try:
        # Load markdown content from string or file
        if args.markdown_file:
            md_path = Path(args.markdown_file)
            if not md_path.exists():
                log_and_print(f"ERROR: Markdown file not found: {md_path}", log_file)
                write_step_footer(log_file)
                sys.exit(1)
            md_content = md_path.read_text(encoding="utf-8")
            log_and_print(f"Loaded markdown from file: {md_path}", log_file)
        else:
            md_content = args.markdown_page_content

        log_and_print(f"Title: {args.title}", log_file)
        log_and_print(f"Markdown length: {len(md_content)} chars", log_file)

        # Convert
        xhtml = markdown_to_confluence_xhtml(md_content)
        log_and_print(f"Converted XHTML length: {len(xhtml)} chars", log_file)

        # Save artifact
        artifacts_dir = resolve_artifacts_dir()
        artifacts_dir.mkdir(parents=True, exist_ok=True)
        safe_title = _sanitize_filename(args.title)
        artifact_name = f"{safe_title}_{args.run_ts}.html"
        artifact_path = artifacts_dir / artifact_name

        with open(artifact_path, "w", encoding="utf-8") as f:
            f.write(xhtml)

        log_and_print(f"Artifact saved: {artifact_path}", log_file)
        log_and_print(f"ARTIFACT_PATH={artifact_path}", log_file)
        write_step_footer(log_file)
        sys.exit(0)

    except Exception as e:
        log_and_print(f"ERROR: Conversion failed: {e}", log_file)
        write_step_footer(log_file)
        sys.exit(1)


if __name__ == "__main__":
    main()
