import ast
import os
import re
import unittest

import common

SKIP_DIRS = {".git", ".tmp", "__pycache__", ".cache", "ai-crawler-report"}
TEXT_EXT = (".py", ".md", ".json", ".toml", ".txt", ".csv", ".html", ".jsonl", ".yml", ".yaml", "")


def walk():
    for root, dirs, files in os.walk(common.ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            yield os.path.join(root, f)


class RepoTests(unittest.TestCase):
    def test_python39_syntax(self):
        count = 0
        for p in walk():
            if p.endswith(".py"):
                with open(p, encoding="utf-8") as f:
                    ast.parse(f.read(), filename=p, feature_version=(3, 9))
                count += 1
        self.assertGreater(count, 8)

    def test_no_match_statements_or_union_syntax_runtime(self):
        for p in walk():
            if p.endswith(".py") and not p.endswith("test_repo.py"):
                with open(p, encoding="utf-8") as f:
                    src = f.read()
                self.assertNotRegex(src, r"(?m)^\s*match\s+\w+.*:\s*$", p)
                self.assertNotIn("strict=True", src, p)

    def test_stdlib_only(self):
        std = set(__import__("sys").stdlib_module_names) if hasattr(__import__("sys"), "stdlib_module_names") else None
        for p in walk():
            if p.endswith(".py") and "/crawlerlog/" in p:
                with open(p, encoding="utf-8") as fh:
                    tree = ast.parse(fh.read())
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for a in node.names:
                            if std:
                                self.assertIn(a.name.split(".")[0], std, p)
                    elif isinstance(node, ast.ImportFrom) and node.level == 0 and std:
                        self.assertIn(node.module.split(".")[0], std, p)

    def test_no_forbidden_word(self):
        word = re.compile("s" + "eo", re.I)
        for p in walk():
            if p.endswith(".gz") or os.path.splitext(p)[1].lower() not in TEXT_EXT:
                continue
            with open(p, "rb") as f:
                text = f.read().decode("utf-8", "replace")
            self.assertIsNone(word.search(text), p)

    def test_bots_json_packaged(self):
        with open(os.path.join(common.ROOT, "pyproject.toml")) as f:
            t = f.read()
        self.assertIn("data/*.json", t)
        self.assertIn("crawlerlog.cli:main", t)


if __name__ == "__main__":
    unittest.main()
