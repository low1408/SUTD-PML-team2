"""notebooks/run_full_project.ipynb stays runnable in shape: valid JSON, no saved outputs, real commands, nothing written outside the run folder."""

import ast
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "run_full_project.ipynb"


class NotebookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
        cls.code = [c for c in cls.nb["cells"] if c["cell_type"] == "code"]

    def test_it_is_a_notebook_with_no_saved_outputs_or_machine_paths(self):
        self.assertEqual(self.nb["nbformat"], 4)
        for cell in self.code:
            self.assertEqual((cell["outputs"], cell["execution_count"]), ([], None))      # results and patient-adjacent text stay out of Git
        text = NOTEBOOK.read_text(encoding="utf-8")
        for needle in ("/home/", "C:\\\\", "/Users/"):
            self.assertNotIn(needle, text)

    def test_every_code_cell_is_valid_python(self):
        for cell in self.code:
            source = "".join(cell["source"])
            ast.parse("\n".join(line for line in source.splitlines() if not line.lstrip().startswith("%")))

    def test_every_command_it_runs_is_a_real_subcommand(self):
        from sepsis_warning import cli

        parser_text = (ROOT / "src" / "sepsis_warning" / "cli.py").read_text(encoding="utf-8")
        used = set(re.findall(r'sepsis\(\s*"([a-z-]+)"', "\n".join("".join(c["source"]) for c in self.code)))
        self.assertTrue({"prepare", "split", "tune", "train", "model-report", "promote", "evaluate", "baseline"} <= used)
        for name in used:
            self.assertIn(f'"{name}"', parser_text, f"the notebook runs `{name}`, which is not a command")
        self.assertTrue(hasattr(cli, "main"))

    def test_nothing_is_written_to_tracked_folders(self):
        source = "\n".join("".join(c["source"]) for c in self.code)
        # Every command the notebook runs writes under the run folder (WORK): none is given a path under the repository itself.
        calls = [line for line in source.splitlines() if line.lstrip().startswith("sepsis(") or '"--output"' in line]
        self.assertGreater(len(calls), 8)
        for line in calls:
            self.assertNotIn("ROOT /", line.replace("REAL_DATA", ""), line)
        # baseline writes its figure to reports/figures unless told otherwise.
        baseline = next(line for line in source.splitlines() if 'sepsis("baseline"' in line)
        self.assertIn('"--figures"', baseline)
        self.assertIn('WORK = ROOT / "artifacts" / "notebook"', source)      # a Git-ignored folder

    def test_real_data_is_not_plotted_stay_by_stay(self):
        source = "\n".join("".join(c["source"]) for c in self.code)
        self.assertIn('if DATA_MODE == "synthetic":', source)          # the single-stay plot is synthetic only
        self.assertNotIn("fig_failure_examples", source.replace("`fig_failure_examples.png`", ""))


if __name__ == "__main__":
    unittest.main()
