import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.bridge_concurrent import capture

class FaultTests(unittest.TestCase):
    def test_writer_failure(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture"
            with patch("tools.bridge_concurrent.Spool.append",side_effect=OSError("disk full")):
                with self.assertRaisesRegex(OSError,"disk full"):
                    capture(p,[b"abc"],1024,1)
            self.assertFalse(Path(str(p)+".complete.json").exists())
    def test_source_failure(self):
        def source():
            yield b"abc"
            raise OSError("source disconnected")
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture"
            with self.assertRaisesRegex(OSError,"source disconnected"):
                capture(p,source(),1024,2)
            self.assertFalse(Path(str(p)+".complete.json").exists())
    def test_sync_failure(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"capture"
            with patch("tools.bridge_writer.os.fsync",side_effect=OSError("sync failed")):
                with self.assertRaisesRegex(OSError,"sync failed"):
                    capture(p,[b"abc"],1024,1)
            self.assertFalse(Path(str(p)+".complete.json").exists())
