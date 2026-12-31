import unittest
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]


class ChatCmsRepositoryStructureTests(unittest.TestCase):
    def test_readme_exists_and_has_title(self):
        readme = ROOT / "README.md"
        self.assertTrue(readme.exists(), "README.md should exist")

        content = readme.read_text(encoding="utf-8")
        self.assertIn("# Chat CMS", content)
        self.assertIn("Apache License 2.0", content)

    def test_skill_file_exists_and_describes_core_contract(self):
        skill = ROOT / "SKILL.md"
        self.assertTrue(skill.exists(), "SKILL.md should exist")

        content = skill.read_text(encoding="utf-8")
        self.assertIn("# Chat CMS", content)
        self.assertIn("Core Contract", content)
        self.assertIn("Authorization Gate", content)

    def test_profile_template_exists_and_has_required_fields(self):
        template = ROOT / "profiles" / "template.yaml"
        self.assertTrue(template.exists(), "profiles/template.yaml should exist")

        content = template.read_text(encoding="utf-8")
        for expected in [
            "profile:",
            "site:",
            "github:",
            "authorization:",
            "deployment:",
            "forbidden:",
        ]:
            self.assertIn(expected, content, f"Missing required template section: {expected}")

    def test_real_profiles_and_python_caches_are_ignored(self):
        ignore_cases = [
            ("profiles/example.yaml", True),
            ("profiles/client-site.yaml", True),
            ("profiles/__pycache__/example.yaml", True),
            ("__pycache__/module.cpython-311.pyc", True),
            ("module.pyc", True),
            ("profiles/template.yaml", False),
        ]

        for path, should_ignore in ignore_cases:
            result = subprocess.run(
                ["git", "check-ignore", "--no-index", "-q", "--", path],
                cwd=ROOT,
                check=False,
            )
            self.assertEqual(
                result.returncode == 0,
                should_ignore,
                f"Unexpected git ignore result for {path}",
            )

    def test_template_and_skill_require_a_configured_codeword(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        template = (ROOT / "profiles" / "template.yaml").read_text(encoding="utf-8")

        self.assertIn("missing field, `null`, or an empty/whitespace-only string", skill)
        self.assertIn("allow read-only inspection only", skill)
        self.assertIn("codeword: null", template)
        self.assertIn("disable every write", template)

    def test_template_has_no_google_contact(self):
        template = (ROOT / "profiles" / "template.yaml").read_text(encoding="utf-8")
        self.assertNotIn("google.com", template)


if __name__ == "__main__":
    unittest.main()
