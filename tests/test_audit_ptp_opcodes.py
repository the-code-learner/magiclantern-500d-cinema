import tempfile
import unittest
from pathlib import Path
from tools.audit_ptp_opcodes import inventory

class AuditTests(unittest.TestCase):
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"a.c").write_text("PTP_HANDLER(0x9999, 0)\nptp_register_handler(SYMBOL, cb, 0)\n")
            (root/"build").mkdir()
            (root/"build"/"b.c").write_text("PTP_HANDLER(0x8888, 0)")
            self.assertEqual(list(inventory(root)),[
                ("a.c",1,"PTP_HANDLER","0x9999"),
                ("a.c",2,"ptp_register_handler","SYMBOL")])
