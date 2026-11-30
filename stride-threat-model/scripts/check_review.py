"""Check one frozen review against its local design file."""

import argparse
from hashlib import sha256
from importlib import util
from pathlib import Path
import re
import sys
from types import ModuleType
from typing import Optional


PREFIX = re.compile(r"[A-Z][A-Z0-9]*")


def load_ledger() -> ModuleType:
    sys.dont_write_bytecode = True
    path = Path(__file__).resolve().with_name("validate_ledger.py")
    spec = util.spec_from_file_location("validate_ledger", path)
    if spec is None or spec.loader is None:
        raise ImportError("cannot load ledger validator")
    ledger = util.module_from_spec(spec)
    spec.loader.exec_module(ledger)
    if not all(hasattr(ledger, name) for name in ("Check", "DESIGN_MARKER", "valid_id")):
        raise ImportError("ledger validator is missing required helpers")
    return ledger


def validate(ledger: ModuleType, design_bytes: bytes, design: str, source: str,
             expected_prefix: Optional[str], expected_review_id: Optional[str]) -> list[str]:
    check = ledger.Check()
    valid_id = ledger.valid_id
    markers = ledger.DESIGN_MARKER.findall(design)
    if len(markers) != 1 or not valid_id(markers[0]):
        check.issue("design: expected one valid baseline ID marker")
        return check.problems
    baseline = {"id": markers[0], "sha256": sha256(design_bytes).hexdigest()}

    review = check.json_object(source, "review")
    if check.problems:
        return check.problems
    rid = review.get("review_id")
    if not valid_id(rid):
        check.issue("review: invalid review ID")
    elif expected_review_id is not None and rid != expected_review_id:
        check.issue("review: review ID does not match expected review ID")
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
    if PREFIX.fullmatch(value) is None:
        raise argparse.ArgumentTypeError("expected a single ID segment")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--expected-prefix", type=id_prefix,
                        help="require each finding ID to start with this segment plus a hyphen")
    parser.add_argument("--expected-review-id", help="require this exact review ID")
    args = parser.parse_args()
    try:
        ledger = load_ledger()
    except (Exception, SystemExit):
        # A broken dependency means no validation ran. Do not echo its error.
        print("COULD NOT EVALUATE: cannot load the sibling ledger validator")
        return 2
    if args.expected_review_id is not None and not ledger.valid_id(args.expected_review_id):
        parser.error("argument --expected-review-id: expected a valid review ID")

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
    problems = validate(ledger, design_bytes, design, inputs[1][1],
                        args.expected_prefix, args.expected_review_id)
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}")
        print(f"INVALID: {len(problems)} problem(s)")
        return 1
    if args.expected_prefix is None:
        print("NOTE: finding ID prefix not checked")
    if args.expected_review_id is None:
        print("NOTE: expected review ID not checked")
    print("VALID: review baseline and finding structure are consistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
