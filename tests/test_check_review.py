"""Exercise the single-review checker as a command-line program."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "example"
SCRIPTS = Path(os.environ.get("STRIDE_SCRIPTS_DIR", ROOT / "stride-threat-model/scripts"))
VALID = "VALID: review baseline and finding structure are consistent"
PREFIX_NOT_CHECKED = "NOTE: finding ID prefix not checked"
REVIEW_ID_NOT_CHECKED = "NOTE: expected review ID not checked"
PYTHON_ARGS = ("-I",) if sys.flags.isolated else ()


class CheckReviewTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.design_path = Path(scratch.name) / "design.md"
        self.review_path = Path(scratch.name) / "review.json"
        self.design = (EXAMPLE / "DESIGN.md").read_bytes()
        self.review = json.loads((EXAMPLE / "REVIEW-A.json").read_text(encoding="utf-8"))

    def run_checker(self, *args, review_bytes=None, python_args=PYTHON_ARGS,
                    env=None, scripts=SCRIPTS):
        self.design_path.write_bytes(self.design)
        if review_bytes is None:
            review_bytes = json.dumps(self.review).encode("utf-8")
        self.review_path.write_bytes(review_bytes)
        return subprocess.run(
            [sys.executable, *python_args, str(scripts / "check_review.py"),
             str(self.design_path), str(self.review_path), *args],
            capture_output=True, text=True, timeout=10, env=env,
        )

    def assert_result(self, result, code, *lines):
        self.assertEqual(result.stdout.splitlines(), list(lines))
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.returncode, code)

    def assert_invalid(self, result, *errors):
        self.assert_result(result, 1, *(f"ERROR: {error}" for error in errors),
                           f"INVALID: {len(errors)} problem(s)")

    def test_isolated_example_review(self):
        result = self.run_checker("--expected-prefix", "A", python_args=("-I",))
        self.assert_result(result, 0, REVIEW_ID_NOT_CHECKED, VALID)

    def test_isolated_example_ledger(self):
        result = subprocess.run(
            [sys.executable, "-I", str(SCRIPTS / "validate_ledger.py"),
             *(str(EXAMPLE / name) for name in
               ("DESIGN.md", "REVIEW-A.json", "REVIEW-B.json", "LEDGER.json"))],
            capture_output=True, text=True, timeout=10,
        )
        self.assert_result(result, 0,
                           "VALID: baseline, frozen reviews and source mappings are consistent")

    def test_valid_review_with_prefix(self):
        self.assert_result(self.run_checker("--expected-prefix", "A"),
                           0, REVIEW_ID_NOT_CHECKED, VALID)

    def test_empty_findings_without_prefix(self):
        self.review["findings"] = []
        self.assert_result(self.run_checker(), 0, PREFIX_NOT_CHECKED, REVIEW_ID_NOT_CHECKED, VALID)

    def test_duplicate_json_key(self):
        original = json.dumps(self.review).encode("utf-8")
        raw = original.replace(b'"id": "A-01"', b'"id": "A-01", "id": "A-01"', 1)
        self.assertNotEqual(raw, original)
        self.assert_invalid(self.run_checker(review_bytes=raw),
                            "review: invalid JSON")

    def test_invalid_review_id(self):
        self.review["review_id"] = "a"
        self.assert_invalid(self.run_checker(), "review: invalid review ID")

    def test_production_object(self):
        self.review["production"] = {"method": "Design inspection"}
        self.assert_invalid(self.run_checker(), "review.production: expected nonempty text")

    def test_production_whitespace(self):
        self.review["production"] = " \n\t"
        self.assert_invalid(self.run_checker(), "review.production: expected nonempty text")

    def test_baseline_extra_key(self):
        self.review["baseline"]["note"] = "extra"
        self.assert_invalid(self.run_checker(), "review: baseline does not match design")

    def test_baseline_wrong_id(self):
        self.review["baseline"]["id"] = "OTHER-D1"
        self.assert_invalid(self.run_checker(), "review: baseline does not match design")

    def test_baseline_wrong_digest(self):
        self.design += b"\n"
        self.assert_invalid(self.run_checker(), "review: baseline does not match design")

    def test_repeated_design_marker(self):
        self.design += b"\n**Baseline ID:** EXTRA-D1.\n"
        self.assert_invalid(self.run_checker(), "design: expected one valid baseline ID marker")

    def test_findings_must_be_an_array(self):
        self.review["findings"] = {}
        self.assert_invalid(self.run_checker(), "review.findings: expected an array")

    def test_invalid_finding_id(self):
        self.review["findings"][0]["id"] = "A-"
        self.assert_invalid(self.run_checker(), "review.findings[1]: invalid source ID")

    def test_repeated_finding_id(self):
        self.review["findings"][1]["id"] = self.review["findings"][0]["id"]
        self.assert_invalid(self.run_checker(),
                            "review.findings[2]: repeated source ID in review")

    def test_required_finding_fields(self):
        finding = self.review["findings"][0]
        fields = ("requirement", "boundary", "consequence", "claim", "evidence")
        for field in fields:
            del finding[field]
        self.assert_invalid(self.run_checker(),
                            *(f"review.findings[1].{field}: expected nonempty text"
                              for field in fields))

    def test_finding_evidence_is_text(self):
        self.review["findings"][0]["evidence"] = [
            {"class": "static_source_or_design", "reference": "DESIGN.md", "scope": "intent"},
        ]
        self.assert_invalid(self.run_checker(), "review.findings[1].evidence: expected nonempty text")

    def test_prefix_requires_segment_boundary(self):
        self.review["findings"][0]["id"] = "AB-01"
        self.assert_result(self.run_checker(), 0, PREFIX_NOT_CHECKED, REVIEW_ID_NOT_CHECKED, VALID)
        self.assert_invalid(self.run_checker("--expected-prefix", "A"),
                            "review.findings[1]: source ID does not match expected prefix")

    def test_invalid_prefix(self):
        result = self.run_checker("--expected-prefix", "")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr.startswith("usage: check_review.py "))
        self.assertIn("argument --expected-prefix: expected a single ID segment", result.stderr)

    def test_multi_segment_prefix(self):
        result = self.run_checker("--expected-prefix", "A-B")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("argument --expected-prefix: expected a single ID segment", result.stderr)

    def test_expected_review_id_matches(self):
        result = self.run_checker("--expected-prefix", "A", "--expected-review-id", "A")
        self.assert_result(result, 0, VALID)

    def test_expected_review_id_matches_without_prefix(self):
        result = self.run_checker("--expected-review-id", "A")
        self.assert_result(result, 0, PREFIX_NOT_CHECKED, VALID)

    def test_expected_review_id_mismatch(self):
        self.assert_invalid(self.run_checker("--expected-review-id", "A-ALT"),
                            "review: review ID does not match expected review ID")

    def test_expected_review_id_invalid_argument(self):
        result = self.run_checker("--expected-review-id", "lowercase")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("argument --expected-review-id: expected a valid review ID", result.stderr)

    def test_safe_path_example_review(self):
        result = self.run_checker("--expected-prefix", "A", python_args=(),
                                  env={**os.environ, "PYTHONSAFEPATH": "1"})
        self.assert_result(result, 0, REVIEW_ID_NOT_CHECKED, VALID)

    def test_missing_sibling(self):
        scripts = self.design_path.parent / "scripts"
        scripts.mkdir()
        shutil.copyfile(SCRIPTS / "check_review.py", scripts / "check_review.py")
        self.assert_result(self.run_checker(scripts=scripts), 2,
                           "COULD NOT EVALUATE: cannot load the sibling ledger validator")

    def test_isolated_checker_leaves_no_bytecode(self):
        scripts = self.design_path.parent / "scripts"
        scripts.mkdir()
        for name in ("check_review.py", "validate_ledger.py"):
            shutil.copyfile(SCRIPTS / name, scripts / name)
        result = self.run_checker("--expected-prefix", "A", python_args=("-I",), scripts=scripts)
        self.assert_result(result, 0, REVIEW_ID_NOT_CHECKED, VALID)
        self.assertFalse((scripts / "__pycache__").exists())

    def test_unreadable_review(self):
        self.assert_result(self.run_checker(review_bytes=b"\xff"), 2,
                           "UNREADABLE: review input", "COULD NOT EVALUATE")


if __name__ == "__main__":
    unittest.main()
