"""Synthetic data only. Never read a real operator's location or run a model."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from lab import bench, partitions as p, public_guard as guard


def synthetic(split):
    name = {"train": "acorn", "dev": "birch", "holdout": "cedar"}[split]
    return dict(schema=p.FORMAT, id=name, family=name + "-family", track="repo",
                partition=split, author="synthetic-author", reviewer="synthetic-reviewer",
                method="generated test fixture", license="Apache-2.0", notices="none",
                lineage=name + "-root", upstream="example.invalid/toy/" + name,
                revision=name[0] * 40, prompt="Count " + name + " leaves.",
                files={"example.txt": "synthetic artifact for " + name})


class OfflineChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.vault = self.root / "pool"
        self.output = self.root / "out"
        p.run("init", self.vault)
        for split in p.SPLITS:
            self.put(split)

    def put(self, split, **changes):
        row = dict(synthetic(split), **changes)
        file = self.vault / split / (row["id"] + ".json")
        file.write_text(json.dumps(row))
        file.chmod(0o600)
        return file

    def freeze(self):
        p.run("freeze", self.vault)

    def test_frozen_export_is_only_verified_training(self):
        with self.assertRaises(p.Blocked):
            p.run("export-train", self.vault, self.output)
        self.freeze()
        self.assertEqual((self.vault / p.LOCK).stat().st_mode & 0o777, 0o400)
        p.run("check", self.vault)
        with self.assertRaises(p.Blocked):
            self.freeze()
        p.run("export-train", self.vault, self.output)
        files = list(self.output.iterdir())
        self.assertEqual(len(files), 1)
        self.assertEqual(json.loads(files[0].read_text()), synthetic("train"))
        with self.assertRaises(FileExistsError):
            p.run("export-train", self.vault, self.output)

    def test_renamed_fork_and_metadata_collisions(self):
        # All other identifiers, revisions, names and file contents differ.
        for source, target in [("train", "dev"), ("dev", "holdout"), ("train", "holdout")]:
            for field in ("lineage", "upstream", "revision", "family", "prompt"):
                with self.subTest(field=field, source=source):
                    self.put(target, **{field: synthetic(source)[field]})
                    with self.assertRaises(p.Blocked):
                        self.freeze()
                    self.put(target)

    def test_content_under_new_ids_or_paths(self):
        self.put("train", prompt=" Count   CEDAR   leaves. ")
        with self.assertRaisesRegex(p.Blocked, "duplicate-content"):
            self.freeze()
        artifact = " ".join("token" + str(i) for i in range(80))
        self.put("train", files={"code.txt": artifact})
        self.put("holdout", files={"new.txt": artifact.replace("token23", "variant")})
        with self.assertRaisesRegex(p.Blocked, "near-duplicate"):
            self.freeze()
        self.put("holdout", files={"new.txt": artifact + " unrelated extra content " * 6})
        with self.assertRaisesRegex(p.Blocked, "near-duplicate"):
            self.freeze()

    def test_public_fixture_reuse(self):
        row = bench.validate(bench.CURRENT)[0]
        for field in ("prompt", "family", "id"):
            self.put("train", **{field: row[field]})
            with self.assertRaises(p.Blocked):
                self.freeze()
            if field == "id":
                (self.vault / "train" / (row["id"] + ".json")).unlink()
            self.put("train")
        self.put("holdout", files={"renamed.py": row["reference"]})
        with self.assertRaises(p.Blocked):
            self.freeze()

    def test_refuse_mutation_even_if_no_overlap(self):
        self.freeze()
        self.put("dev", files={"new.txt": "This changed."})
        with self.assertRaisesRegex(p.Blocked, "freeze-mismatch"):
            p.run("export-train", self.vault, self.output)
        self.assertFalse(self.output.exists())

    def test_reject_invalid_records(self):
        for update in ({"reviewer": "synthetic-author"}, {"partition": "dev"},
                       {"other": "extra"}, {"files": {"../a": "b"}}, {"lineage": ""}):
            self.put("holdout", **update)
            with self.assertRaises(p.Blocked):
                self.freeze()
        self.put("holdout").unlink()
        with self.assertRaisesRegex(p.Blocked, "empty-partition"):
            self.freeze()

    def test_reject_bad_permissions_and_links(self):
        file = self.put("train")
        file.chmod(0o644)
        with self.assertRaises(p.Blocked):
            self.freeze()
        file.chmod(0o600)
        os.link(file, self.root / "hard")
        with self.assertRaises(p.Blocked):
            self.freeze()
        (self.root / "hard").unlink()
        file.rename(self.root / "real")
        file.symlink_to(self.root / "real")
        with self.assertRaises(p.Blocked):
            self.freeze()
        alias = self.root / "alias"
        alias.symlink_to(self.vault)
        with self.assertRaises(p.Blocked):
            p.private_location(alias)

    def test_locations_and_nested_output(self):
        work = self.root / "project"
        work.mkdir()
        (work / ".git").write_text("worktree")
        for path in (p.ROOT / "local" / "ignored", work / "other", Path("relative")):
            with self.assertRaises(p.Blocked):
                p.private_location(path)
        self.freeze()
        with self.assertRaises(p.Blocked):
            p.run("export-train", self.vault, self.vault / "subdir")

    def test_cli_no_disclosure_and_no_ci(self):
        self.put("holdout", prompt=synthetic("train")["prompt"])
        for ci, reason in [("", "duplicate-content"), ("true", "ci-forbidden")]:
            env = dict(os.environ, QCL_VAULT=str(self.vault), CI=ci, GITHUB_ACTIONS=ci)
            result = subprocess.run([sys.executable, "-m", "lab.partitions", "freeze"],
                                    capture_output=True, text=True, env=env, cwd=p.ROOT)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stderr.strip(), "Blocked: " + reason)
            self.assertFalse(result.stdout)


class PublicChecks(unittest.TestCase):
    def test_forced_paths_and_disguised_content(self):
        for name in ["docs/PRIVATE/data.json", "holdout.jsonl", "some/sealed.data",
                     "tasks/test/a", "reports/me/id/full.txt", "notes.tar.gz", ".qcl-freeze"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                guard.check_path(name, "100644")
        with self.assertRaises(ValueError):
            guard.check_path("fine.txt", "120000")
        for raw in [json.dumps(synthetic("holdout")), json.dumps({"partition": p.SPLITS[0]}),
                    p.FORMAT, "split: " + "sealed"]:
            with self.assertRaises(ValueError):
                guard.check_content("renamed.md", raw.encode())

    def test_public_runner_boundary(self):
        with tempfile.TemporaryDirectory() as root:
            other = Path(root) / "other-v1"
            other.mkdir()
            with self.assertRaises(ValueError):
                bench.public_tasks(other)
        self.assertEqual(len(bench.public_tasks(bench.CURRENT)), 18)

    def test_public_development_metadata(self):
        import shutil
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            shutil.copytree(p.ROOT / "benchmarks", root / "benchmarks")
            folder = root / "tasks/dev/repo/birch"
            folder.mkdir(parents=True)
            (folder / "brief.txt").write_text("Synthetic short task.")
            with self.assertRaises(p.Blocked):
                p.public_development(root)
            row = {k: v for k, v in synthetic("dev").items() if k in p.META}
            (folder / "provenance.json").write_text(json.dumps(row))
            index, _ = p.public_development(root)
            with self.assertRaisesRegex(p.Blocked, "shared-lineage"):
                index.add(dict(synthetic("train"), lineage=row["lineage"]), "train", [])

    def test_git_history_and_staged_blob_in_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            def git(*args):
                return subprocess.check_output(["git", "-c", "user.name=Test", "-c",
                    "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
                    "-c", "core.hooksPath=/dev/null", *args], cwd=d, env=env).decode().strip()

            def scan(action, data=""):
                return subprocess.run([sys.executable, "-I", "-S", guard.__file__, action],
                                      input=data, capture_output=True, text=True, cwd=d, env=env)
            git("init", "-q")
            file = Path(d) / "plain.txt"
            file.write_text("public")
            git("add", "plain.txt")
            self.assertEqual(scan("staged").returncode, 0)
            git("commit", "-qm", "first")
            start = git("rev-parse", "HEAD")
            file.write_text(json.dumps(synthetic("holdout")))
            git("add", "plain.txt")
            file.write_text("public")
            self.assertNotEqual(scan("staged").returncode, 0)
            git("commit", "-qm", "synthetic example")
            git("commit", "-qam", "remove synthetic example")
            self.assertEqual(scan("staged").returncode, 0)
            end = git("rev-parse", "HEAD")
            result = scan("outgoing", f"refs/heads/example {end} refs/heads/example {start}\n")
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("cedar", result.stderr + result.stdout)

    def test_pages_allowlist(self):
        self.assertIn("index.html", guard.SITE)
        self.assertTrue(all((p.ROOT/"docs"/name).is_file() for name in guard.SITE))
        self.assertFalse(any(name.startswith("results/") or name.endswith((".json", ".jsonl", ".md"))
                             for name in guard.SITE))
