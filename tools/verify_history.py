#!/usr/bin/env python3
"""Verify the Peach handoff and its historical attestations offline."""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

PRIMARY = b"64876A1E0B5F9F532829C0FE21D49846530CC7A4"
SIGNER = b"F5BFFBF202BB62497962926612C432E45C098919"
# SHA256 of the 33 original commit IDs, ASCII sorted, one LF per line.
ORIGINAL_SET = "f3e37747576b68809721db9a293043bb9bde2b4d615fa164076b063017da37ce"
ROOT = Path(__file__).resolve().parents[1]


class VerificationError(Exception):
    pass


def run(argv, *, cwd=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, LC_ALL="C")
    p = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, check=False)
    if p.returncode:
        msg = p.stderr.decode(errors="replace").strip()
        raise VerificationError(f"{Path(argv[0]).name} failed ({p.returncode}): {msg}")
    return p.stdout


def keyring(armor, dest):
    lines = armor.splitlines()
    if (not lines or lines[0] != b"-----BEGIN PGP PUBLIC KEY BLOCK-----"
            or lines[-1] != b"-----END PGP PUBLIC KEY BLOCK-----"):
        raise VerificationError("not a single armored OpenPGP public key block")
    start = lines.index(b"") + 1
    data = lines[start:-1]
    if data and data[-1].startswith(b"="):  # optional ASCII armor CRC
        data.pop()
    dest.write_bytes(base64.b64decode(b"".join(data), validate=True))


def split_commit(raw):
    header, delim, message = raw.partition(b"\n\n")
    lines = header.split(b"\n")
    pos = [i for i, line in enumerate(lines) if line.startswith(b"gpgsig ")]
    if not delim or len(pos) != 1:
        raise VerificationError("expected one OpenPGP gpgsig header")
    i = pos[0]
    sig = [lines[i][7:]]
    j = i + 1
    while j < len(lines) and lines[j].startswith(b" "):
        sig.append(lines[j][1:])
        j += 1
    if sig[0] != b"-----BEGIN PGP SIGNATURE-----" or sig[-1] != b"-----END PGP SIGNATURE-----":
        raise VerificationError("not an armored OpenPGP commit signature")
    return b"\n".join(lines[:i] + lines[j:]) + delim + message, b"\n".join(sig) + b"\n"


def verify_one(raw, oid, kind, expected_signer, tmp, gpgv):
    try:
        payload, signature = split_commit(raw)
        msgfile, sigfile = tmp / "payload", tmp / "signature.asc"
        msgfile.write_bytes(payload)
        sigfile.write_bytes(signature)
        status = run([gpgv, "--homedir", str(tmp), "--keyring", str(tmp / "release.gpg"),
                      "--status-fd", "1", str(sigfile), str(msgfile)])
        valid = [x.split() for x in status.splitlines() if x.startswith(b"[GNUPG:] VALIDSIG ")]
        if len(valid) != 1 or valid[0][2] != expected_signer or valid[0][-1] != PRIMARY:
            raise VerificationError("the signature is not from the pinned signing subkey/primary key")
    except VerificationError as e:
        raise VerificationError(f"{kind} {oid}: {e}") from e


def verify(repo):
    git, gpgv = shutil.which("git"), shutil.which("gpgv") or shutil.which("gpgv2")
    if not git or not gpgv:
        raise VerificationError("Git and gpgv (GnuPG) are required on PATH")

    def gitread(*args):
        return run([git, "--no-replace-objects", *args], cwd=repo)

    if Path(os.fsdecode(gitread("rev-parse", "--show-toplevel").rstrip(b"\n"))).resolve() != repo:
        raise VerificationError("expected the root of the Peach working tree")
    if gitread("rev-parse", "--is-shallow-repository").strip() != b"false":
        raise VerificationError("a shallow checkout cannot prove the full branch history")
    head = gitread("rev-parse", "--verify", "HEAD^{commit}").strip().decode("ascii")
    fmt = gitread("rev-parse", "--show-object-format").strip().decode("ascii")
    if fmt not in ("sha1", "sha256"):
        raise VerificationError("unsupported Git object format")
    originals = repo / "docs/provenance/original"
    docs = sorted(originals.glob("*.commit"))
    ids = [f.stem for f in docs]
    if (len(ids) != 33 or any(not re.fullmatch("[a-f0-9]{40}", i) for i in ids)
            or hashlib.sha256("".join(i + "\n" for i in ids).encode("ascii")).hexdigest() != ORIGINAL_SET):
        raise VerificationError("the original witness set is not the pinned set of 33 Peach commits")

    def check(raw, oid, alg, kind, tmp):
        actual = hashlib.new(alg, b"commit " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
        if actual != oid:
            raise VerificationError(f"{kind} {oid}: Git object hash mismatch")
        verify_one(raw, oid, kind, SIGNER, tmp, gpgv)

    with TemporaryDirectory(prefix="peach-history-") as path:
        tmp = Path(path)
        keyring((repo / "docs/provenance/marko-bot.asc").read_bytes(), tmp / "release.gpg")
        for f in docs:
            check(f.read_bytes(), f.stem, "sha1", "original", tmp)
        # Traverse the signed parent headers, not Git's configurable graft view.
        commits, pending = set(), [head]
        while pending:
            oid = pending.pop()
            if oid in commits:
                continue
            raw = gitread("cat-file", "commit", oid)
            check(raw, oid, fmt, "branch", tmp)
            commits.add(oid)
            for line in raw.partition(b"\n\n")[0].splitlines():
                if line.startswith(b"parent "):
                    parent = line[7:].decode("ascii")
                    if not re.fullmatch(r"[0-9a-f]{%d}" % len(head), parent):
                        raise VerificationError(f"{oid}: invalid parent ID")
                    pending.append(parent)
    print(f"PASS: {len(docs)} original attestations; {len(commits)} reachable handoff commits; HEAD {head}")
    print("Primary:", PRIMARY.decode("ascii"), " Signing subkey:", SIGNER.decode("ascii"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT,
                        help="path to the unpacked signed repository (default: parent of tools/)")
    args = parser.parse_args()
    try:
        verify(args.repo.resolve())
    except (VerificationError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
