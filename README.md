# STRIDE Threat Model

Version 1.1.0 has three modes:

- **Model a design.** Use STRIDE to review a feature design at each trust boundary.
- **Reconcile reviews.** Combine two frozen threat reviews of the same design into one ledger. An optional offline checker verifies the ledger.
- **Run a dual review.** Two reviewers independently model the same pinned design. A fresh third session reconciles their frozen reviews.

## Install on claude.ai or in the Claude Desktop app

1. In **Settings → Capabilities**, turn on code execution if it is off.
2. [Download stride-threat-model.zip from the latest release](https://github.com/run-true-decision/stride-threat-model/releases/latest/download/stride-threat-model.zip).
3. Go to **Plugins → Add → Upload plugin** and choose the ZIP file.

## Install in Claude Code

Unzip the release so the folder is `~/.claude/skills/stride-threat-model/`. Then type `/stride-threat-model` in Claude Code.

## Run a dual review

Freeze the design with one baseline ID and record its SHA-256. Fill the
[reviewer brief](stride-threat-model/references/reviewer-brief.md) twice.
Use the same inputs and instructions in both copies. Change only the reviewer
letter, finding ID prefix and model. Keep each reviewer blind to the other's work.

The runner is your choice. For example, open two separate sessions and give each
its own brief. You can also use separate workers or CLI runs. The skill does not
launch models. Sending a design to an external model provider is your decision.

Use `check_review.py` as soon as each review is written, before freezing it.
For example, from the repository root:

```sh
python3 -I stride-threat-model/scripts/check_review.py example/DESIGN.md example/REVIEW-A.json --expected-prefix A --expected-review-id A
```

Both checkers work with plain `python3` or isolated mode (`python3 -I`).
The single-review checker verifies JSON structure, IDs, required text fields
and the exact design baseline. Use `--expected-prefix` with a single segment
that starts with an uppercase letter and contains only uppercase letters and
digits. For example, `--expected-prefix A` requires each finding ID to start
with `A-`. Use `--expected-review-id` to require the exact review ID.
The fictional example uses `A`; the dual-review brief uses `REVIEW-A` for
the first review. When either optional flag is omitted, a successful run
states which check was skipped.

Exit 0 means the input passed. Exit 1 means it was invalid. Exit 2 means
the checker could not evaluate the input or the command was used incorrectly.

After both reviews pass, hash their JSON files and give the
[reconciler brief](stride-threat-model/references/reconciler-brief.md) to a fresh
third session. Run the ledger checker and have a person check the mapping table.

## Try the example

The `example/` folder contains a fully fictional two-tenant design, two review drafts and a ledger. One author simulated both drafts. They are not independent reviews.

`example/THREAT-MODEL.md` is a worked example of the design-modelling mode, and `example/MAPPING.md` shows how each finding from the two frozen reviews was mapped to a ledger item or rejected. The `tests/` folder holds three broken ledgers and the single-review checker tests.

The ZIP holds the skill only. Clone this repository and run the checks from its root. They require Python 3.9 or later and no network access.

| Command | Exit code | Last line |
| --- | ---: | --- |
| `python3 stride-threat-model/scripts/validate_ledger.py example/DESIGN.md example/REVIEW-A.json example/REVIEW-B.json example/LEDGER.json` | 0 | `VALID: baseline, frozen reviews and source mappings are consistent` |
| `python3 stride-threat-model/scripts/validate_ledger.py example/DESIGN.md example/REVIEW-A.json example/REVIEW-B.json tests/omitted-id.json` | 1 | `INVALID: 1 problem(s)` |
| `python3 stride-threat-model/scripts/validate_ledger.py example/DESIGN.md example/REVIEW-A.json example/REVIEW-B.json tests/repeated-id.json` | 1 | `INVALID: 1 problem(s)` |
| `python3 stride-threat-model/scripts/validate_ledger.py example/DESIGN.md example/REVIEW-A.json example/REVIEW-B.json tests/wrong-baseline.json` | 1 | `INVALID: 1 problem(s)` |

Run the single-review checker tests with `python3 -B -m unittest discover -s tests -v`.

Exit code 2 means the checker could not run. A missing or misspelled file path ends with `COULD NOT EVALUATE`. A wrong number of arguments prints a usage message instead.

## Status and limits

This is a pilot release. It has been tested only on the fictional example. The checkers verify the baseline and the structure of the supplied files. They do not judge the reasoning or verify security controls. The skill is a passive design review. It does not scan, probe, provide exploit steps or run live tests.

STRIDE was created by Loren Kohnfelder and Praerit Garg at Microsoft in 1999. This skill applies it. The skill text, templates, checker and example are original.

License: MIT.
