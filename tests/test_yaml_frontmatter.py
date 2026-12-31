"""Regression tests for the YAML surfaces shipped by this repository.

The SKILL.md frontmatter is user-supplied YAML that agent skill loaders parse
strictly. An unquoted plain scalar that contains ": " is read as a nested
mapping value, so the whole frontmatter fails to load with
"mapping values are not allowed in this context". These tests keep every
shipped YAML surface loadable and keep the human-readable values intact.
"""

import re
import unittest
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - PyYAML is an optional dependency
    yaml = None


ROOT = Path(__file__).resolve().parents[1]
SKILL_FILE = ROOT / "SKILL.md"
PROFILE_TEMPLATE = ROOT / "profiles" / "template.yaml"

TOP_LEVEL_ENTRY = re.compile(r"^(?P<key>[A-Za-z0-9_.-]+):(?P<value>.*)$")


def read_frontmatter(path):
    """Return the YAML frontmatter block of a Markdown file."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise AssertionError(f"{path.name} does not open with a YAML frontmatter fence")

    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "\n".join(lines[1:index])

    raise AssertionError(f"{path.name} has no closing frontmatter fence")


class SkillFrontmatterTests(unittest.TestCase):
    def test_frontmatter_block_is_present(self):
        frontmatter = read_frontmatter(SKILL_FILE)
        self.assertIn("name:", frontmatter)
        self.assertIn("description:", frontmatter)

    def test_plain_scalars_do_not_contain_mapping_colons(self):
        """Unquoted values must not contain ": " or end with ": ".

        Both forms are read as a nested mapping by a strict YAML loader.
        """
        for line in read_frontmatter(SKILL_FILE).splitlines():
            if not line.strip() or line != line.lstrip():
                continue

            match = TOP_LEVEL_ENTRY.match(line)
            if match is None:
                continue

            value = match.group("value").strip()
            if value.startswith(("'", '"')):
                continue

            self.assertNotIn(
                ": ",
                value,
                f"Unquoted frontmatter value breaks YAML parsing: {match.group('key')}",
            )
            self.assertFalse(
                value.endswith(":"),
                f"Unquoted frontmatter value breaks YAML parsing: {match.group('key')}",
            )

    @unittest.skipIf(yaml is None, "PyYAML is not installed")
    def test_frontmatter_parses_as_yaml(self):
        data = yaml.safe_load(read_frontmatter(SKILL_FILE))

        self.assertIsInstance(data, dict)
        self.assertEqual(data.get("name"), "chat-cms")
        self.assertIsInstance(data.get("description"), str)
        self.assertTrue(data["description"].strip())

    @unittest.skipIf(yaml is None, "PyYAML is not installed")
    def test_description_keeps_its_original_text(self):
        description = yaml.safe_load(read_frontmatter(SKILL_FILE))["description"]

        for fragment in [
            "manage website content through chat: edit/update website text",
            "Stenographer/Stenotypist",
            "также: редактировать сайт/текст",
        ]:
            self.assertIn(fragment, description)


class ProfileTemplateYamlTests(unittest.TestCase):
    @unittest.skipIf(yaml is None, "PyYAML is not installed")
    def test_profile_template_parses_as_yaml(self):
        data = yaml.safe_load(PROFILE_TEMPLATE.read_text(encoding="utf-8"))

        self.assertIsInstance(data, dict)
        for section in ["site", "github", "authorization", "deployment", "forbidden"]:
            self.assertIn(section, data)


if __name__ == "__main__":
    unittest.main()
