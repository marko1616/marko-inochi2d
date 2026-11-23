"""Check the imported files against their signed, per-milestone SHA-256 ledger."""
from pathlib import Path
import hashlib
import subprocess
import json

root = Path(__file__).resolve().parents[1]

def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=root)

def main():
    rows = json.loads((root / "docs/provenance/history.json").read_bytes())
    if len(rows) != 33 or len({r[1] for r in rows}) != len(rows):
        raise SystemExit("Invalid milestone count or duplicate original ID")
    previous = None
    total = 0
    for i, (ordinal, old, new, directory, subject, count) in enumerate(rows, 1):
        rec = json.loads(git("show", f"{new}:docs/provenance/records/{old}.json"))
        parents = git("show", "-s", "--format=%P", new).decode().split()
        if (ordinal != i or parents != ([previous] if previous else []) or
                (rec['original'], rec['source_directory'], rec['subject']) != (old, directory, subject) or
                len(rec['files']) != count):
            raise SystemExit(f"Invalid record for {old}")
        for path, (_, expected) in rec['files'].items():
            if hashlib.sha256(git("show", new + ":" + path)).hexdigest() != expected:
                raise SystemExit(f"Content mismatch: {new}:{path}")
        total += count
        previous = new
    git("merge-base", "--is-ancestor", previous, "HEAD")
    print(f"PASS: {len(rows)} mapped milestones; {total} file/commit SHA-256 checks")

if __name__ == "__main__":
    main()
