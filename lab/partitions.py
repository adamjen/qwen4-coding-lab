"""Offline custody of training, development and final evaluation data.

Only public_development() runs on public inputs. The vault CLI is for
the independent custodian on an offline POSIX machine. Never log input values.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata

from . import bench, public_guard

ROOT = Path(__file__).resolve().parents[1]
SPLITS = ("train", "dev", "holdout")
FORMAT = public_guard.PRIVATE_MARK
LOCK = ".qcl-freeze"
META = {"author", "reviewer", "license", "notices", "method", "upstream",
        "revision", "lineage", "track", "family", "partition", "id"}
RECORD = META | {"schema", "prompt", "files"}
SLUG = re.compile(r"[a-z][a-z0-9-]{1,95}")


class Blocked(ValueError):
    """Static reason codes only. Do not include a task, filename or digest."""


def require(ok, reason="invalid-record"):
    if not ok:
        raise Blocked(reason)


def unique_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def read_record(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)


def normalized(text):
    return unicodedata.normalize("NFKC", text).strip().casefold()


def metadata(row, split):
    require(isinstance(row, dict) and META <= row.keys())
    require(all(isinstance(row[k], str) and normalized(row[k]) for k in META))
    require(row["partition"] == split and row["track"] in bench.TRACKS)
    require(all(SLUG.fullmatch(row[k]) for k in ("id", "family", "lineage")))
    require(normalized(row["author"]) != normalized(row["reviewer"]), "review-required")
    # Canonical source is the original host/owner/repository, never a checkout URL.
    require(re.fullmatch(r"[a-z0-9._-]+(?:/[a-z0-9._-]+){2,}", row["upstream"]))
    require(not row["upstream"].endswith((".git", "/")) and not set(row["upstream"].split("/")) & {".", ".."})
    require(re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", row["revision"]))


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Index:
    """Cross-partition checks. Same-family variants within a partition are allowed."""
    def __init__(self):
        self.owners = {}
        self.postings = defaultdict(list)
        self.sizes = []

    def claim(self, key, partition, reason):
        require(self.owners.setdefault(key, partition) == partition, reason)

    def text(self, text, split, *, prompt=False):
        # Keep punctuation/operators but collapse case, whitespace and Unicode variants.
        tokens = re.findall(r"\w+|[^\w\s]", normalized(text))
        require(tokens, "empty-content")
        if prompt or len(tokens) >= 5:
            self.claim(("text", digest(" ".join(tokens).encode())), split, "duplicate-content")
        if len(tokens) < 20:
            return
        # Index 5-token windows. Compare only documents sharing at least one window.
        windows = {tuple(tokens[i:i+5]) for i in range(len(tokens)-4)}
        if len(windows) < 8:
            return
        hits = Counter()
        position = len(self.sizes)
        for window in windows:
            for old in self.postings[window]:
                if self.sizes[old][0] != split:
                    hits[old] += 1
            self.postings[window].append(position)
        for old, common in hits.items():
            size = self.sizes[old][1]
            union = size + len(windows) - common
            require(common * 5 < union * 4 and common * 10 < min(size, len(windows)) * 9,
                    "near-duplicate")
        self.sizes.append((split, len(windows)))

    def add(self, row, split, texts):
        for field in ("id", "family", "lineage", "upstream", "revision"):
            if field in row:
                self.claim((field, normalized(row[field])), split, "shared-" + field)
        self.text(row["prompt"], split, prompt=True)
        for text in texts:
            self.text(text, split)


def regular(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "unsafe-file")


def public_development(root=ROOT):
    """Include all public versions, even superseded fixtures, in the dev exclusion set."""
    index = Index()
    snapshot = {}
    suites = root / "benchmarks"
    require(suites.is_dir() and not suites.is_symlink(), "missing-public-suites")
    for folder in sorted(suites.iterdir()):
        require(folder.is_dir() and not folder.is_symlink(), "unsafe-suite")
        for path in folder.iterdir():
            regular(path)
            require(path.suffix == ".json", "unexpected-suite-file")
        rows = bench.public_tasks(folder) if root == ROOT else bench.validate(folder)
        snapshot[folder.name] = digest(bench.canonical(rows).encode())
        for row in rows:
            index.add(row, "dev", [row["reference"], bench.canonical(row["cases"])])
    require({"core-v1", "core-v2"} <= snapshot.keys(), "missing-public-suites")
    tasks = root / "tasks"
    require(not tasks.is_symlink(), "unsafe-file")
    if tasks.exists():
        require({p.name for p in tasks.iterdir()} == {"dev"})
        require((tasks / "dev").is_dir() and not (tasks / "dev").is_symlink())
        for path in tasks.rglob("*"):
            require(not path.is_symlink(), "unsafe-file")
            if path.is_dir():
                continue
            regular(path)
            parts = path.relative_to(tasks).parts
            require(len(parts) >= 4 and parts[1] in bench.TRACKS)
            directory = tasks.joinpath(*parts[:3])
            require((directory / "provenance.json").is_file() and (directory / "brief.txt").is_file())
            public_guard.check_content(path.name, path.read_bytes())
            snapshot[path.relative_to(root).as_posix()] = digest(path.read_bytes())
        for path in sorted((tasks / "dev").glob("*/*/provenance.json")):
            row = read_record(path)
            metadata(row, "dev")
            require(set(row) == META and row["id"] == path.parent.name
                    and row["track"] == path.parent.parent.name)
            row["prompt"] = (path.parent / "brief.txt").read_text(encoding="utf8")
            texts = (p.read_text(encoding="utf8") for p in path.parent.rglob("*")
                     if p.is_file() and p != path and p != path.parent / "brief.txt" and p.stat().st_size)
            index.add(row, "dev", texts)
    return index, snapshot


def check_public():
    try:
        public_development()
    except Exception:
        sys.exit("Invalid public development data. Review docs/DATA.md locally.")
    print("Public development checks passed. No private data was accessed.")


def private_location(path):
    # Resolve aliases such as /tmp on macOS. Reject symlink roots and Git worktrees.
    require(os.name == "posix" and path.is_absolute() and not path.is_symlink(), "unsafe-location")
    real = path.resolve()
    require(real != ROOT and ROOT not in real.parents and real not in ROOT.parents, "unsafe-location")
    for parent in (real, *real.parents):
        require(not (parent / ".git").exists() and not (parent / ".git").is_symlink()
                and not ((parent / "HEAD").exists() and (parent / "objects").is_dir()),
                "unsafe-location")
    return real


def owned_directory(path):
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
            and stat.S_IMODE(info.st_mode) == 0o700, "unsafe-directory")


def initialize(path):
    path.mkdir(mode=0o700)
    for split in SPLITS:
        (path / split).mkdir(mode=0o700)


def inspect(path, frozen):
    owned_directory(path)
    names = set(SPLITS) | ({LOCK} if frozen else set())
    require({p.name for p in path.iterdir()} == names, "unexpected-layout-or-lock")
    index, snapshot = public_development()
    training = []
    for split in SPLITS:
        directory = path / split
        owned_directory(directory)
        files = sorted(directory.iterdir())
        require(files, "empty-partition")
        for file in files:
            regular(file)
            require(file.suffix == ".json" and file.stat().st_uid == os.getuid()
                    and not file.stat().st_mode & 0o077, "unsafe-permissions")
            raw = file.read_bytes()
            row = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
            metadata(row, split)
            require(set(row) == RECORD and row["schema"] == FORMAT and file.stem == row["id"])
            require(isinstance(row["prompt"], str) and isinstance(row["files"], dict) and row["files"])
            for name, text in row["files"].items():
                require(isinstance(text, str) and name and not name.startswith("/")
                        and "\\" not in name and not set(name.split("/")) & {"", "..", ".", ".git"})
            index.add(row, split, row["files"].values())
            snapshot[file.relative_to(path).as_posix()] = digest(raw)
            if split == "train":
                training.append((file.name, raw))
    # The seal is local only. Nothing identifying is printed or stored in the repo.
    seal = (FORMAT + "\n" + digest(bench.canonical(snapshot).encode()) + "\n").encode()
    return seal, training


def write_once(file, data, mode):
    fd = os.open(file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    with os.fdopen(fd, "wb") as stream:
        stream.write(data)


def run(action, path, destination=None):
    path = private_location(path)
    if action == "init":
        initialize(path)
        return
    require(action in {"freeze", "check", "export-train"})
    lock = path / LOCK
    seal, training = inspect(path, frozen=action != "freeze")
    if action == "freeze":
        write_once(lock, seal, 0o400)
        return
    regular(lock)
    require(lock.stat().st_uid == os.getuid() and stat.S_IMODE(lock.stat().st_mode) == 0o400
            and lock.read_bytes() == seal, "freeze-mismatch")
    if action == "export-train":
        require(destination is not None, "missing-destination")
        out = private_location(destination)
        require(path not in out.parents, "unsafe-location")
        out.mkdir(mode=0o700)
        # Export exactly the bytes checked, with no second read of the sources.
        for name, raw in training:
            write_once(out / name, raw, 0o600)


def main():
    parser = argparse.ArgumentParser(description="Offline split audit. Locations come from environment variables.")
    parser.add_argument("action", choices=("public", "init", "freeze", "check", "export-train"))
    args = parser.parse_args()
    if args.action == "public":
        return check_public()
    try:
        require(not (os.getenv("CI") or os.getenv("GITHUB_ACTIONS")), "ci-forbidden")
        path = Path(os.environ["QCL_VAULT"])
        out = Path(os.environ["QCL_TRAIN_OUT"]) if args.action == "export-train" else None
        run(args.action, path, out)
    except Blocked as exc:
        sys.exit("Blocked: " + str(exc))
    except Exception:
        sys.exit("Blocked: missing, unreadable or malformed offline input")
    print("Offline operation completed. No evaluation data released.")


if __name__ == "__main__":
    main()
