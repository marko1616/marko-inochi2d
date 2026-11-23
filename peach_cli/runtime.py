"""Bootstrap CPython 3.13 into a checkout-private venv; never install to the host."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import urllib.request
import venv

OWNER = "Peach CLI private venv v1\n"
HELP = """Peach 13 • project CLI
  python cli.py             Guided build menu (first launch asks before setup)
  python cli.py setup       Install pinned dependencies in .peach-runtime/
  python cli.py build       Build & verify into a NEW directory (default: dist/)
  python cli.py verify      Verify the offline page and native model
  Commands: --output PATH; build/verify also support --modified.
  CPython 3.13 x64, Linux / Windows. No system packages or server installed."""


def env_clean():
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONHOME", "PYTHONPATH")}
    env.update(PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    return env


@contextmanager
def lock(path):
    # Advisory lock is automatically released by the OS if the process dies.
    with path.open("a+b") as f:
        if os.name == "nt":
            import msvcrt
            if f.tell() == 0:
                f.write(b"\0")
                f.flush()
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
        yield


def checked_wheel(cache, meta):
    target = cache / meta["filename"]

    def good(path):
        return (path.is_file() and path.stat().st_size == meta["size"]
                and hashlib.sha256(path.read_bytes()).hexdigest() == meta["sha256"])

    if good(target):
        return target
    if target.exists() or target.is_symlink():
        raise RuntimeError(f"Unexpected wheel at {target}; move it aside, then retry.")
    with tempfile.NamedTemporaryFile(dir=cache, suffix=".part", delete=False) as f:
        partial = Path(f.name)
        try:
            with urllib.request.urlopen(meta["url"], timeout=60) as response:
                data = response.read(meta["size"] + 1)
            f.write(data)
        except BaseException:
            f.close()
            partial.unlink(missing_ok=True)
            raise
    try:
        if not good(partial):
            raise RuntimeError("Bootstrap wheel failed size or SHA256 validation.")
        partial.rename(target)
    finally:
        partial.unlink(missing_ok=True)
    return target


def check_platform():
    import sysconfig
    if (sys.implementation.name != "cpython" or sys.version_info[:2] != (3, 13)
            or sysconfig.get_config_var("Py_GIL_DISABLED")
            or platform.machine().lower() not in {"amd64", "x86_64"}
            or sys.platform not in {"linux", "win32"}):
        raise RuntimeError("Use standard CPython 3.13 x64 on Linux or Windows (not free-threaded).")


def launch(root, argv):
    runtime = root / ".peach-runtime"
    bindir = "Scripts/python.exe" if os.name == "nt" else "bin/python"
    py = runtime / "venv" / bindir
    marker = runtime / "OWNER"
    ready = runtime / "requirements.sha256"
    req = root / "requirements.lock"
    digest = hashlib.sha256(req.read_bytes()).hexdigest()
    private = not runtime.is_symlink() and marker.is_file() and marker.read_text() == OWNER
    installed = private and py.is_file() and ready.is_file() and ready.read_text() == digest
    if argv == ["--help"] and not installed:
        print(HELP)
        return 0
    if not installed and argv != ["setup"]:
        if not argv and sys.stdin.isatty():
            print(f"First use: create {runtime} and fetch hash-pinned Python wheels from PyPI.")
            if input("Continue? [y/N] ").strip().lower() not in ("y", "yes"):
                return 0
        else:
            print(HELP, file=sys.stderr)
            raise RuntimeError("Run the setup command first.")
    check_platform()
    if not installed:
        try:
            runtime.mkdir()
        except FileExistsError:
            if not private:
                raise RuntimeError(f"Refusing to use unrecognized {runtime}. Move it aside; nothing was overwritten.")
        else:
            with marker.open("x") as f:
                f.write(OWNER)
        with lock(runtime / "setup.lock"):
            if not py.exists():
                venv.EnvBuilder(with_pip=False).create(runtime / "venv")
            env = env_clean()
            # --isolated, hash mode, a named index, wheels only; pip never runs in host Python.
            cache = runtime / "cache"
            cache.mkdir(exist_ok=True)
            meta = json.loads((root / "peach_cli/pip-wheel.json").read_text())
            wheel = checked_wheel(cache, meta)
            prefix = [str(py), "-I", "-c",
                      "import sys,runpy; sys.path.insert(0,sys.argv.pop(1)); runpy.run_module('pip',run_name='__main__')",
                      str(wheel)]
            cmd = prefix + ["--isolated", "--disable-pip-version-check", "--cache-dir", str(cache),
                            "install", "--require-virtualenv", "--only-binary=:all:", "--require-hashes",
                            "--index-url", "https://pypi.org/simple", "-r", str(req)]
            if subprocess.run(cmd, cwd=root, env=env).returncode:
                raise RuntimeError("Dependency setup failed. Your model is unchanged. Retry setup after resolving the error.")
            probe = [str(py), "-I", "-c",
                     "import numpy,scipy.ndimage,PIL.Image,cv2,resvg_py,typer,rich,questionary"]
            if subprocess.run(probe, env=env).returncode:
                raise RuntimeError("Installed packages failed import. Check runtime libraries, then retry setup.")
            ready.write_text(digest)
    if argv == ["setup"]:
        print(f"Ready: {py}")
        return 0
    # Host and target can share a real executable: compare venv prefixes, not symlink targets.
    if Path(sys.prefix).resolve() != py.parent.parent.resolve():
        return subprocess.run([str(py), "-B", "-E", "-s", str(root / "cli.py"), *argv],
                              env=env_clean(), cwd=root).returncode
    from .ui import run
    return run(root, argv)
