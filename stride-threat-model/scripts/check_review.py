"""Check one frozen review against its local design file."""

import argparse
from hashlib import sha256
from pathlib import Path

from validate_ledger import Check, DESIGN_MARKER, valid_id


def validate(design_bytes: bytes, design: str, source: str,
             expected_prefix: str = "") -> list[str]:
    check = Check()
    markers = DESIGN_MARKER.findall(design)
    if len(markers) != 1 or not valid_id(markers[0]):
        check.issue("design: expected one valid baseline ID marker")
        return check.problems
    baseline = {"id": markers[0], "sha256": sha256(design_bytes).hexdigest()}

    review = check.json_object(source, "review")
    if check.problems:
        return check.problems
    if not valid_id(review.get("review_id")):
        check.issue("review: invalid review ID")
    check.fields(review, "review", "production")
    if review.get("baseline") != baseline:
        check.issue("review: baseline does not match design")

    source_ids: set[str] = set()
    for index, entry in enumerate(check.array(review.get("findings"), "review.findings"), 1):
        slot = f"review.findings[{index}]"
        finding = check.obj(entry, slot)
        fid = finding.get("id")
        if not valid_id(fid):
            check.issue(f"{slot}: invalid source ID")
        else:
            if fid in source_ids:
                check.issue(f"{slot}: repeated source ID in review")
            source_ids.add(fid)
            if expected_prefix and not fid.startswith(expected_prefix + "-"):
                check.issue(f"{slot}: source ID does not match expected prefix")
        check.fields(finding, slot, "requirement", "boundary", "consequence",
                     "claim", "evidence")
    return check.problems


def id_prefix(value: str) -> str:
    if not valid_id(value):
        raise argparse.ArgumentTypeError("expected an ID prefix")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--expected-prefix", type=id_prefix,
                        help="require each finding ID to start with this ID plus a hyphen")
    args = parser.parse_args()

    inputs = []
    unreadable = []
    for label, path in (("design", args.design), ("review", args.review)):
        try:
            raw = path.read_bytes()
            inputs.append((raw, raw.decode("utf-8")))
        except (OSError, UnicodeError, ValueError):
            unreadable.append(label)
    if unreadable:
        for label in unreadable:
            print(f"UNREADABLE: {label} input")
        print("COULD NOT EVALUATE")
        return 2

    design_bytes, design = inputs[0]
    problems = validate(design_bytes, design, inputs[1][1], args.expected_prefix or "")
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}")
        print(f"INVALID: {len(problems)} problem(s)")
        return 1
    print("VALID: review baseline and finding structure are consistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
