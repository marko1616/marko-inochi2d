"""Build and verify without changing the versioned source or overwriting any output."""
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

GOLDEN = {
    "peach13.inp": "449d5a9c3f629635ceebb095995dc6355e08a2ea5301296dcd32bd610c014750",
    "preview.html": "5582a4f1cbb3ceeea405125689776231e526ccbe2c61a41da6251922cefda59d",
}


def verify(folder, *, modified=False):
    raw = (folder / "peach13.inp").read_bytes()
    html = (folder / "preview.html").read_bytes()
    actual = {name: hashlib.sha256(data).hexdigest()
              for name, data in (("peach13.inp", raw), ("preview.html", html))}
    if not modified and actual != GOLDEN:
        raise ValueError(f"V13 release digest mismatch: {actual}; no verified official build.")
    if raw[:8] != b"TRNSRTS\0":
        raise ValueError("Invalid INP header.")
    end = 12 + int.from_bytes(raw[8:12])
    j = json.loads(raw[12:end])
    if not j.get("param") or not j.get("nodes") or raw[end:end + 8] != b"TEX_SECT":
        raise ValueError("Missing model, bindings or texture section.")
    count = int.from_bytes(raw[end + 8:end + 12])
    pos = end + 12
    for _ in range(count):
        size = int.from_bytes(raw[pos:pos + 4])
        if size <= 8 or raw[pos + 4:pos + 13] != b"\0\x89PNG\r\n\x1a\n":
            raise ValueError("Invalid INP PNG texture record.")
        pos += 5 + size
    if count == 0 or pos != len(raw):
        raise ValueError("Truncated INP or trailing bytes.")
    payload = max(re.findall(rb"[A-Za-z0-9+/=]{10000,}", html), key=len, default=b"")
    if not payload or gzip.decompress(base64.b64decode(payload, validate=True)) != raw:
        raise ValueError("HTML payload does not match standalone INP.")
    return actual


def build(project, folder, *, modified=False):
    if folder.exists() or folder.is_symlink():
        raise ValueError(f"Destination exists: {folder}. Choose a NEW directory, or verify the existing one.")
    if not folder.parent.is_dir():
        raise ValueError("Output parent must already exist.")
    source = (project / "source").resolve()
    if folder.parent.resolve().is_relative_to(source):
        raise ValueError("Output directory must not be under source/.")
    with tempfile.TemporaryDirectory(prefix=".peach-build-", dir=folder.parent) as tmp:
        working = Path(tmp) / "source"
        shutil.copytree(source, working, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "plate.png", "preview.html", "*.inp"))
        # The historical builder expects cwd=source and writes intermediates beside its inputs.
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
        subprocess.run([sys.executable, "-B", "-s", "-X", "utf8", "build.py"], check=True, cwd=working, env=env)
        (working / "peach.inp").rename(working / "peach13.inp")
        if os.name == "nt":
            # Path.write_text uses native line endings. The release page uses LF.
            page = working / "preview.html"
            page.write_bytes(page.read_bytes().replace(b"\r\n", b"\n"))
        actual = verify(working, modified=modified)
        folder.mkdir()  # atomic exclusive reservation; never replace even an EMPTY preexisting directory
        for name in GOLDEN:
            (working / name).rename(folder / name)
        return actual
