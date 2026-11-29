"""The run diagrams show one stage per job and colour them by result."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import render_stages as rs  # noqa: E402


class RenderTests(unittest.TestCase):
    def test_before_the_run_every_stage_is_still_to_do(self):
        text = rs.render("model", "release")
        self.assertTrue(text.startswith("```mermaid\nflowchart LR"))
        self.assertEqual(len(re.findall(r"class [A-Z] todo", text)), 6)
        self.assertIn('A["1 Show the runs"] --> B["2 Check which run"]', text)

    def test_results_colour_the_stages(self):
        text = rs.render("model", "release", {"situation": "success", "check": "failure", "promote": "skipped"})
        self.assertIn("class A done", text)
        self.assertIn("class B bad", text)
        self.assertIn("class C skipped", text)
        self.assertIn("class D todo", text)

    def test_the_results_table_names_every_stage(self):
        text = rs.table("env", "deploy", {"plan": "success", "stack": "failure"})
        self.assertIn("| 1 Plan | done |", text)
        self.assertIn("| 2 Images and stack | FAILED |", text)
        self.assertIn("| 3 Serve and verify | not reached |", text)

    def test_unknown_steps_are_refused(self):
        with self.assertRaises(ValueError):
            rs.render("env", "nonsense")
        self.assertEqual(rs.main(["env", "nonsense"]), 1)

    def test_every_form_choice_has_a_diagram(self):
        # The choices of the three workflows' `action` / `step` inputs (checked against the workflows in test_workflows).
        for flow, step in rs.FLOWS:
            self.assertTrue(rs.render(flow, step).endswith("```"))


if __name__ == "__main__":
    unittest.main()
