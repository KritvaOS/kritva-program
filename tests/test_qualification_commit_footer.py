"""Regression tests for the qualification-only taskless commit exception."""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_commit_format", ROOT / "scripts/security/check_commit_format.py"
)
ccf = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ccf)


class QualificationTasklessFooter(unittest.TestCase):
    FOOTER = "Tasks: None (qualification follow-up (no registered task))"

    def test_exact_qualification_test_exception_is_valid(self):
        message = "test(qualification): validate static contract metadata\n\n" + self.FOOTER + "\n"
        self.assertEqual([], ccf.problems(message))

    def test_other_test_scope_cannot_use_exception(self):
        message = "test(mechanical): validate metadata\n\n" + self.FOOTER + "\n"
        self.assertTrue(any("only for docs or chore" in p for p in ccf.problems(message)))

    def test_feature_commit_cannot_use_exception(self):
        message = "feat(qualification): add workflow\n\n" + self.FOOTER + "\n"
        self.assertTrue(ccf.problems(message))

    def test_wrong_reason_cannot_use_exception(self):
        message = "test(qualification): validate metadata\n\nTasks: None (Q3 work)\n"
        self.assertTrue(ccf.problems(message))

    def test_fix_security_with_registered_task_footer_is_valid(self):
        message = "fix(security): correct commit checker validation\\n\\nTask: SEC-123\\n"
        self.assertEqual([], ccf.problems(message))

    def test_fix_security_cannot_use_taskless_footer(self):
        message = "fix(security): correct commit checker validation\\n\\nTasks: None (policy maintenance)\\n"
        self.assertTrue(any("only for docs or chore" in p for p in ccf.problems(message)))

    def test_docs_none_remains_valid(self):
        self.assertEqual([], ccf.problems("docs(security): update policy\n\nTasks: None (typo)\n"))


if __name__ == "__main__":
    unittest.main()
