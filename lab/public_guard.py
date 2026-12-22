"""Reject accidental private uploads in the actual index and outgoing Git history.

Standard library only, usable as a standalone isolated script. Never echo paths,
blobs or Git diagnostics. GitHub checks are a backstop, not pre-publication DLP.
"""
import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import unicodedata

# Only these tracked assets and the regenerated public board enter Pages.
SITE = {"index.html", "results.html"} | {"assets/" + filename for filename in (
    "lab.css", "site.js", "results.js", "live.js", "theme.js", "knot.js", "work.js", "mark.svg",
    "coffee.svg", "sponsor.svg", "geist.woff2", "geist-mono.woff2",
    "geist-LICENSE.txt", "geist-mono-LICENSE.txt")}
RESERVED = re.compile(r"(?:^|[./_ -])(?:private|sealed|holdout|vault|training|train|datasets?)(?:$|[./_ -])")
SPLIT = re.compile(r"""(?:^|[\s{,])["']?(?:partition|split)["']?\s*[:=]\s*["']?(?:holdout|sealed|private|train|training|test)\b""", re.M)
PRIVATE_MARK = "qcl-" + "private-v1"
REPORT_FILES = {"run.json", "credit.json", "candidate.jsonl", "opus.jsonl", "report.json", "README.md"}


def git(*args):
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL).stdout


def check_path(name, mode):
    path = PurePosixPath(name)
    folded = unicodedata.normalize("NFKC", name).casefold()
    if mode not in ("100644", "100755") or "\\" in name or any(ord(c) < 32 for c in name):
        raise ValueError("unsupported entry")
    if ".qcl-" in folded or RESERVED.search(folded):
        raise ValueError("reserved path")
    if folded.endswith((".zip", ".tar", ".gz", ".7z", ".xz", ".tgz", ".bz2", ".zst",
                        ".arrow", ".parquet", ".sqlite", ".db", ".pkl", ".safetensors")):
        raise ValueError("archive or dataset")
    if folded.startswith("tasks/") and not name.startswith("tasks/dev/"):
        raise ValueError("public tasks must be development data")
    if folded.startswith("reports/") and (len(path.parts) != 4 or path.name not in REPORT_FILES):
        raise ValueError("unexpected public report file")


def check_content(name, data):
    if name in {"docs/assets/geist.woff2", "docs/assets/geist-mono.woff2"} and data.startswith(b"wOF2"):
        return
    text = unicodedata.normalize("NFKC", data.decode("utf8")).casefold()
    if ("\x00" in text or PRIVATE_MARK in text or SPLIT.search(text)
            or text.startswith("version https://git-lfs.github.com/spec/")):
        raise ValueError("private marker or unsupported data")


def entries(commit=None):
    raw = (git("ls-tree", "-rz", commit) if commit else git("ls-files", "-sz"))
    for entry in raw.split(b"\0"):
        if entry:
            header, name = entry.split(b"\t", 1)
            mode, second, third = header.decode("ascii").split()
            if commit is None and third != "0":
                raise ValueError("unmerged")
            yield name.decode("utf8"), mode, third if commit else second


def audit(commits):
    seen = set()
    with subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as batch:
        try:
            for commit in commits:
                if commit:
                    check_content("message", git("log", "-1", "--format=%B", commit))
                for name, mode, oid in entries(commit):
                    check_path(name, mode)
                    if (name, oid) in seen:
                        continue
                    seen.add((name, oid))
                    batch.stdin.write(oid.encode() + b"\n")
                    batch.stdin.flush()
                    key, kind, size = batch.stdout.readline().split()
                    if key.decode() != oid or kind != b"blob" or int(size) > 8 * 1024 * 1024:
                        raise ValueError("unsupported blob")
                    data = batch.stdout.read(int(size))
                    if len(data) != int(size) or batch.stdout.read(1) != b"\n":
                        raise ValueError("incomplete blob")
                    check_content(name, data)
        finally:
            batch.stdin.close()
    if batch.returncode:
        raise ValueError("Git read failed")


def outgoing(lines):
    for line in lines:
        local, new, remote, old = line.split()
        if not (re.fullmatch("[0-9a-f]{40,64}", new) and re.fullmatch("[0-9a-f]{40,64}", old)):
            raise ValueError("invalid ref")
        if not new.strip("0"):
            continue
        check_path(remote, "100644")
        kind = git("cat-file", "-t", new).strip()
        if kind == b"tag":
            check_content("tag", git("cat-file", "tag", new))
        git("rev-parse", "--verify", new + "^{commit}")
        exclude = ["^" + old] if old.strip("0") else []
        yield from git("rev-list", new, *exclude).decode("ascii").splitlines()


def install():
    # Pin the reviewed version locally. Checking out a fork must not replace the guard.
    configured = subprocess.run(["git", "config", "--get", "core.hooksPath"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if configured.returncode != 1:
        sys.exit("Existing hooks path. Integrate the two checks with your current hooks.")
    root = Path(__file__).resolve().parents[1]
    hooks = Path(git("rev-parse", "--git-common-dir").decode().strip()) / "hooks"
    hooks.mkdir(exist_ok=True)
    sources = {"qcl-public-guard.py": Path(__file__),
               "pre-commit": root / ".githooks/pre-commit", "pre-push": root / ".githooks/pre-push"}
    for name, source in sources.items():
        target = hooks / name
        if target.is_symlink() or (target.exists() and target.read_bytes() != source.read_bytes()):
            sys.exit("Existing hook or guard differs. Review and integrate locally without overwriting it.")
    for name, source in sources.items():
        target = hooks / name
        if not target.exists():
            with target.open("xb") as stream:
                stream.write(source.read_bytes())
        target.chmod(0o700)


def site(output):
    # Read only approved blobs from the index. Copy no trees, caches or raw evidence.
    files = {name: oid for name, _, oid in entries()}
    output.mkdir()
    (output / "assets").mkdir()
    for name in sorted(SITE):
        (output / name).write_bytes(git("cat-file", "blob", files["docs/" + name]))
    for name in ("board.json", "totals.json"):
        data = Path("docs", name).read_bytes()
        check_content(name, data)
        (output / name).write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["staged", "outgoing", "site", "install"])
    args = parser.parse_args()
    try:
        audit(outgoing(sys.stdin) if args.action == "outgoing" else [None])
        if args.action == "install":
            install()
        if args.action == "site":
            site(Path("_site"))
    except Exception:
        sys.exit("Publication blocked. Inspect staged files and outgoing commits locally. "
                 "See docs/DATA.md. Do not paste suspect data in an issue.")
    print("Public file checks passed.")
