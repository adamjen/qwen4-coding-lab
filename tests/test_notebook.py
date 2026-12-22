import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PATH = "notebooks/qwen4_lab.ipynb"
LINK = "https://colab.research.google.com/github/aryan0078/qwen4-coding-lab/blob/main/" + PATH


class NotebookChecks(unittest.TestCase):
    def setUp(self):
        self.cells = json.loads((ROOT / PATH).read_text(encoding="utf-8"))["cells"]
        self.code = ["".join(c["source"]) for c in self.cells if c["cell_type"] == "code"]

    def test_clean_and_valid(self):
        for cell in self.cells:
            if cell["cell_type"] == "code":
                self.assertEqual((cell["outputs"], cell["execution_count"]), ([], None))
        for source in self.code:
            compile(source, PATH, "exec")

    def test_costly_steps_are_opt_in(self):
        text = "\n".join(self.code)
        for name in ("RUN_SMALL_MODEL", "RUN_UNBOUND", "RUN_FIT",
                     "FILE_IS_CLEARED_FOR_COLAB", "DOWNLOAD_RESULTS"):
            self.assertIn(name + " = False #@param", text)

    def test_public_links(self):
        for name in ("README.md", "docs/index.html", "docs/COLAB.md"):
            self.assertIn(LINK, (ROOT / name).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
