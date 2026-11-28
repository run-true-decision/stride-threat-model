"""Validate a reconciliation ledger against explicit local design and review files."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re


ID = re.compile(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*")
DESIGN_MARKER = re.compile(r"^\*\*Baseline ID:\*\* ([A-Z0-9-]+)\.(?:[ \t]|$)", re.M)
EVIDENCE_CLASSES = {
    "static_source_or_design", "inspected_test_assertion", "executed_check",
    "deployed_evidence", "owner_decision",
}


def unique_keys(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate object key")
        result[key] = value
    return result


def reject_constant(_: str) -> None:
    raise ValueError("non-JSON constant")


def valid_id(value: object) -> bool:
    return isinstance(value, str) and ID.fullmatch(value) is not None


class Check:
    def __init__(self) -> None:
        self.problems: list[str] = []

    def issue(self, message: str) -> None:
        self.problems.append(message)

    def obj(self, value: object, where: str) -> dict:
        if isinstance(value, dict):
            return value
        self.issue(f"{where}: expected an object")
        return {}

    def array(self, value: object, where: str) -> list:
        if isinstance(value, list):
            return value
        self.issue(f"{where}: expected an array")
        return []

    def fields(self, row: dict, where: str, *names: str) -> None:
        for name in names:
            value = row.get(name)
            if not isinstance(value, str) or not value.strip():
                self.issue(f"{where}.{name}: expected nonempty text")

    def evidence(self, value: object, where: str) -> None:
        entries = self.array(value, where)
        if not entries:
            self.issue(f"{where}: at least one evidence record is required")
        for index, value in enumerate(entries, 1):
            place = f"{where}[{index}]"
            record = self.obj(value, place)
            tag = record.get("class")
            if not isinstance(tag, str) or tag not in EVIDENCE_CLASSES:
                self.issue(f"{place}.class: unknown evidence class")
            self.fields(record, place, "reference", "scope")

    def json_object(self, source: str, where: str) -> dict:
        try:
            value = json.loads(source, object_pairs_hook=unique_keys,
                               parse_constant=reject_constant)
        except (ValueError, RecursionError):
            self.issue(f"{where}: invalid JSON")
            return {}
        return self.obj(value, where)


def validate(inputs: list[tuple[bytes, str]]) -> list[str]:
    check = Check()
    design_bytes, design = inputs[0]
    markers = DESIGN_MARKER.findall(design)
    baseline = None
    if len(markers) != 1 or not valid_id(markers[0]):
        check.issue("design: expected one valid baseline ID marker")
    else:
        baseline = {"id": markers[0], "sha256": sha256(design_bytes).hexdigest()}

    review_digests = {}
    source_ids: set[str] = set()
    for position, (raw, source) in enumerate(inputs[1:3], 1):
        where = f"review {position}"
        review = check.json_object(source, where)
        rid = review.get("review_id")
        if not valid_id(rid):
            check.issue(f"{where}: invalid review ID")
        elif rid in review_digests:
            check.issue(f"{where}: repeated review ID")
        else:
            review_digests[rid] = sha256(raw).hexdigest()
        check.fields(review, where, "production")
        if review.get("baseline") != baseline:
            check.issue(f"{where}: baseline does not match design")
        for index, entry in enumerate(check.array(review.get("findings"), f"{where}.findings"), 1):
            slot = f"{where}.findings[{index}]"
            finding = check.obj(entry, slot)
            fid = finding.get("id")
            if not valid_id(fid):
                check.issue(f"{slot}: invalid source ID")
            elif fid in source_ids:
                check.issue(f"{slot}: repeated source ID in reviews: {fid}")
            else:
                source_ids.add(fid)
            check.fields(finding, slot, "requirement", "boundary", "consequence",
                         "claim", "evidence")

    ledger = check.json_object(inputs[3][1], "ledger")
    if ledger.get("baseline") != baseline:
        check.issue("ledger: baseline does not match design")
    if ledger.get("reviews") != review_digests:
        check.issue("ledger: frozen review IDs or digests do not match inputs")

    item_ids: set[str] = set()
    items = check.array(ledger.get("items"), "ledger.items")
    for index, entry in enumerate(items, 1):
        slot = f"ledger.items[{index}]"
        item = check.obj(entry, slot)
        uid = item.get("id")
        if not valid_id(uid):
            check.issue(f"{slot}: invalid unified item ID")
        elif uid in item_ids:
            check.issue(f"{slot}: repeated unified item ID: {uid}")
        else:
            item_ids.add(uid)
        check.fields(item, slot, "requirement", "boundary", "consequence", "disposition")
        check.evidence(item.get("evidence"), f"{slot}.evidence")
        state = item.get("state")
        if state not in ("open", "resolved"):
            check.issue(f"{slot}.state: expected open or resolved")
        elif state == "open":
            check.fields(item, slot, "owner", "next_action")

    seen: Counter[str] = Counter()
    linked: set[str] = set()
    mappings = check.array(ledger.get("mappings"), "ledger.mappings")
    for index, entry in enumerate(mappings, 1):
        slot = f"ledger.mappings[{index}]"
        mapping = check.obj(entry, slot)
        sid = mapping.get("source_id")
        if not valid_id(sid):
            check.issue(f"{slot}: invalid source ID")
        else:
            seen[sid] += 1
            if sid not in source_ids:
                check.issue(f"{slot}: unknown source ID: {sid}")

        if ("item_id" in mapping) == ("rejection" in mapping):
            check.issue(f"{slot}: supply exactly one unified item or rejection")
        elif "item_id" in mapping:
            target = mapping["item_id"]
            if not valid_id(target) or target not in item_ids:
                check.issue(f"{slot}: unknown unified item")
            else:
                linked.add(target)
        else:
            rejected = check.obj(mapping["rejection"], f"{slot}.rejection")
            check.fields(rejected, slot, "reason")
            check.evidence(rejected.get("evidence"), f"{slot}.rejection.evidence")
            if "related_item" in rejected:
                target = rejected["related_item"]
                if not valid_id(target) or target not in item_ids:
                    check.issue(f"{slot}: unknown related item")

    for sid, count in sorted(seen.items()):
        if count > 1:
            check.issue(f"ledger: repeated source ID: {sid} appears {count} times")
    for sid in sorted(source_ids - seen.keys()):
        check.issue(f"ledger: omitted source ID: {sid}")
    for uid in sorted(item_ids - linked):
        check.issue(f"ledger: unified item has no mapped source: {uid}")
    return check.problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("design", "review_a", "review_b", "ledger"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    inputs = []
    unreadable = []
    for label, path in (("design", args.design), ("review A", args.review_a),
                        ("review B", args.review_b), ("ledger", args.ledger)):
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

    problems = validate(inputs)
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}")
        print(f"INVALID: {len(problems)} problem(s)")
        return 1
    print("VALID: baseline, frozen reviews and source mappings are consistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
