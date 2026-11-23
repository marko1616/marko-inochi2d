"""Drive real Questionary widgets with a terminal input pipe; no mocked answers."""
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch
try:
    from prompt_toolkit.application import create_app_session
    from prompt_toolkit.input import create_pipe_input
    from prompt_toolkit.output import DummyOutput
    from peach_cli.ui import run
except ImportError:
    run = None


@unittest.skipIf(run is None, "requires the private interactive runtime")
class MenuTest(unittest.TestCase):
    def test_cancel_before_build(self):
        with tempfile.TemporaryDirectory() as tmp, create_pipe_input() as pipe:
            root = Path(tmp)
            def keys():
                # Build -> edit a non-default path -> reject confirmation -> exit.
                for k in ("\r", "\x01\x0bnot-written\r", "n", "\x03"):
                    time.sleep(.35)
                    pipe.send_text(k)
                # Ensure a prompt regression cannot block the suite forever.
                time.sleep(.35)
                pipe.close()
            driver = threading.Thread(target=keys)
            driver.start()
            try:
                with create_app_session(input=pipe, output=DummyOutput()), patch.object(sys.stdin, "isatty", return_value=True):
                    with self.assertRaises(SystemExit) as e:
                        run(root, [])
                    self.assertEqual(e.exception.code, 0)
            finally:
                driver.join()
            self.assertEqual(list(root.iterdir()), [])
