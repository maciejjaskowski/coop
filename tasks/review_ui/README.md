# UI review output

Result of the UI review against the principles in `agents/REVIEW_UI.md`.

## Files

- `findings.jsonl` - merged findings, one JSON object per line. Source of truth.
- `findings-*.jsonl` - partial files written by parallel reviewers.
- `index.html` - static viewer (Tailwind CDN, no build). Reads `findings.jsonl`.
- `screenshots/` - evidence images. Paths in `evidence` are relative to this directory.

Regenerate the merged file:

    cd tasks/review_ui && cat findings-*.jsonl > findings.jsonl

## Schema (one object per line)

| key | type | notes |
|---|---|---|
| `id` | string | unique, e.g. `no-ghosting-2` |
| `principle` | string | principle title |
| `question` | string | the checked question from the principle |
| `verdict` | `holds` \| `partial` \| `violated` \| `unverifiable` | |
| `severity` | `high` \| `medium` \| `low` \| `null` | `null` when it holds |
| `summary` | string | one sentence |
| `reasoning` | string | why this verdict |
| `evidence` | `[{path, caption}]` | `path` relative to this directory |
| `repro` | `[string]` | steps to reproduce |
| `viewport` | string | e.g. `1440x900` |
| `suggested_fix` | string | |

Optional keys may be missing. The viewer tolerates that, and shows invalid lines in a "bad lines" panel.

## View

    python3 -m http.server 8140 --directory tasks/review_ui

Open http://localhost:8140/. Opening `index.html` through `file://` fails (Chromium blocks `fetch`). The page then shows a file picker and drag-drop; screenshots resolve only over http.

## Agents: read findings.jsonl

    jq -r 'select(.verdict=="violated") | .id' tasks/review_ui/findings.jsonl
    jq -c 'select(.principle=="No ghosting principle")' tasks/review_ui/findings.jsonl
    jq -r 'select(.severity=="high") | "\(.id)\t\(.summary)"' tasks/review_ui/findings.jsonl
    jq -s 'group_by(.verdict) | map({verdict: .[0].verdict, n: length})' tasks/review_ui/findings.jsonl
