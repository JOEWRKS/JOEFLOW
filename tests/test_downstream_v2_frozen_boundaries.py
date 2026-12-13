import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FROZEN_TREES = {
    "skills/joewrks-product-definition/downstream": "b63568d8c4632b14bc806e7bff1908e94dea9669",
    "evals/semantic-review-v0.4.3": "a2dc7eed1a9b0a86e3295f2bde679cdd3b5c1c43",
}
PROTECTED_CORE_BLOBS = {
    "skills/joewrks-product-definition/scripts/authority_binding_v2.py": "746b0231800c536a0550fcdb0963ca1c20d9ee83",
    "skills/joewrks-product-definition/scripts/approval_v2.py": "0ded808b6d604cb82115c13225d820c1d618bdca",
    "skills/joewrks-product-definition/scripts/state_validation_v2.py": "88627c18d3a47f45dac08660488a6ed253da58f6",
    "skills/joewrks-product-definition/schemas/state-v0.2.0.schema.json": "63b367f0f27396991c888a321f54264fd3fdba4c",
    "skills/joewrks-product-definition/references/semantic-freeze-contract-v0.2.0.md": "d4abccaa93377bce8f5eb6181fb80186eff14550",
}


class FrozenBoundaryTests(unittest.TestCase):
    def git_object(self, spec):
        return subprocess.check_output(
            ["git", "rev-parse", spec], cwd=ROOT, text=True,
        ).strip()

    def assert_worktree_matches_head(self, path):
        subprocess.run(
            ["git", "diff", "--quiet", "HEAD", "--", path], cwd=ROOT, check=True,
        )
        self.assertEqual(
            subprocess.check_output(
                ["git", "status", "--porcelain", "--untracked-files=all", "--", path],
                cwd=ROOT, text=True,
            ),
            "",
        )

    def test_historical_trees_and_current_v2_core_blobs_are_exact(self):
        for path, expected in FROZEN_TREES.items():
            with self.subTest(path=path):
                self.assertEqual(self.git_object(f"HEAD:{path}"), expected)
                self.assert_worktree_matches_head(path)
        for path, expected in PROTECTED_CORE_BLOBS.items():
            with self.subTest(path=path):
                self.assertEqual(self.git_object(f"HEAD:{path}"), expected)
                self.assert_worktree_matches_head(path)
