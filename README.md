# STRIDE Threat Model

This skill has two modes:

- **Model a design.** Use STRIDE to review a feature design at each trust boundary.
- **Reconcile reviews.** Combine two frozen threat reviews of the same design into one ledger. An optional offline checker verifies the ledger.

## Install on claude.ai or in the Claude Desktop app

1. In **Settings → Capabilities**, turn on code execution if it is off.
2. [Download stride-threat-model.zip from the latest release](https://github.com/run-true-decision/stride-threat-model/releases/latest/download/stride-threat-model.zip).
3. Go to **Plugins → Add → Upload plugin** and choose the ZIP file.

## Install in Claude Code

Unzip the release so the folder is `~/.claude/skills/stride-threat-model/`. Then type `/stride-threat-model` in Claude Code.

## Try the example

The `example/` folder contains a fully fictional two-tenant design, two review drafts and a ledger. One author simulated both drafts. They are not independent reviews.

`example/THREAT-MODEL.md` is a worked example of the design-modelling mode, and `example/MAPPING.md` shows how each finding from the two frozen reviews was mapped to a ledger item or rejected. The `tests/` folder holds three broken ledgers that the checker must reject.

The ZIP holds the skill only. Clone this repository and run the checks from its root. They require Python 3.9 or later and no network access.

| Command | Exit code | Last line |
| --- | ---: | --- |
| `python3 stride-threat-model/scripts/validate_ledger.py example/DESIGN.md example/REVIEW-A.json example/REVIEW-B.json example/LEDGER.json` | 0 | `VALID: baseline, frozen reviews and source mappings are consistent` |
| `python3 stride-threat-model/scripts/validate_ledger.py example/DESIGN.md example/REVIEW-A.json example/REVIEW-B.json tests/omitted-id.json` | 1 | `INVALID: 1 problem(s)` |
| `python3 stride-threat-model/scripts/validate_ledger.py example/DESIGN.md example/REVIEW-A.json example/REVIEW-B.json tests/repeated-id.json` | 1 | `INVALID: 1 problem(s)` |
| `python3 stride-threat-model/scripts/validate_ledger.py example/DESIGN.md example/REVIEW-A.json example/REVIEW-B.json tests/wrong-baseline.json` | 1 | `INVALID: 1 problem(s)` |

Exit code 2 means the checker could not run. A missing or misspelled file path ends with `COULD NOT EVALUATE`. A wrong number of arguments prints a usage message instead.

## Status and limits

This is a pilot release. It has been tested only on the fictional example. The checker verifies file identity and ledger structure. It does not judge the reasoning or verify security controls. The skill is a passive design review. It does not scan, probe, provide exploit steps or run live tests.

STRIDE was created by Loren Kohnfelder and Praerit Garg at Microsoft in 1999. This skill applies it. The skill text, templates, checker and example are original.

License: MIT.
