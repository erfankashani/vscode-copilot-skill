# confluence-publisher: Run Summary

**Run**: {run_ts}
**Status**: {overall_status}

## Results

| Step | Script | Status | Summary |
|------|--------|--------|---------|
| 01 | step_01_convert.py | {step_01_status} | {step_01_summary} |
| 02 | step_02_publish.py | {step_02_status} | {step_02_summary} |

## Page Details

| Field | Value |
|-------|-------|
| Title | `{title}` |
| Space Key | `{space_key}` |
| Mode | `{mode}` |
| Page ID | `{page_id}` |
| Page URL | {page_url} |

## Artifact

| Field | Value |
|-------|-------|
| HTML artifact | `{artifact_path}` |

## Errors

{errors_section}

<!-- If no errors: "No errors detected. Page published successfully." -->

## Work Log

Full execution trace (script outputs + agent decisions):

`work-logs/worklogs_{run_ts}.md`
