"""Template encoding regressions. Run: python -m unittest test_template_encoding -v

Inspects only app-loaded templates/, never historical snapshots. No database access.
"""
from pathlib import Path
import unittest

from jinja2 import Environment, FileSystemLoader, meta, nodes

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
MOJIBAKE = "\u00ef\u00bb\u00bf"
BOM = "\ufeff"


class TemplateEncodingTests(unittest.TestCase):
    def setUp(self):
        self.paths = sorted(TEMPLATES.rglob("*.html"))
        self.env = Environment(loader=FileSystemLoader(TEMPLATES))
        self.env.filters["safe_http"] = lambda value: value

    def test_every_live_template_is_utf8_without_bom_or_mojibake(self):
        self.assertTrue(self.paths)
        for path in self.paths:
            with self.subTest(template=path.relative_to(TEMPLATES).as_posix()):
                raw = path.read_bytes()
                text = raw.decode("utf-8", errors="strict")
                self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), "UTF-8 BOM bytes at file start")
                self.assertNotIn(BOM, text, "Unicode U+FEFF anywhere in a template")
                self.assertNotIn(MOJIBAKE, text, "Literal misdecoded UTF-8 BOM text")

    def test_inheriting_templates_emit_no_content_outside_blocks(self):
        for path in self.paths:
            with self.subTest(template=path.relative_to(TEMPLATES).as_posix()):
                tree = self.env.parse(path.read_text(encoding="utf-8"))
                if not any(isinstance(node, nodes.Extends) for node in tree.body):
                    continue
                # Jinja emits top-level text before extends, even from a parent.
                for node in tree.body:
                    if isinstance(node, nodes.Output):
                        for part in node.nodes:
                            if isinstance(part, nodes.TemplateData):
                                self.assertFalse(part.data.strip(), f"Unexpected top-level output on line {part.lineno}")

    def test_all_templates_compile_and_reference_existing_templates(self):
        for path in self.paths:
            name = path.relative_to(TEMPLATES).as_posix()
            with self.subTest(template=name):
                self.env.get_template(name)
                tree = self.env.parse(path.read_text(encoding="utf-8"))
                for reference in meta.find_referenced_templates(tree):
                    self.assertIsNotNone(reference, "Dynamic inheritance needs explicit validation")
                    self.assertTrue((TEMPLATES / reference).is_file(), reference)

    def test_editorconfig_requires_plain_utf8_for_templates(self):
        config = (ROOT / ".editorconfig").read_text(encoding="utf-8")
        self.assertIn("[templates/**.html]", config)
        self.assertIn("charset = utf-8", config)
        self.assertNotIn("utf-8-bom", config)


if __name__ == "__main__":
    unittest.main()
