import importlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
auditor = importlib.import_module("audit-patch-diff")

SAMPLE_PATCH = """diff --git a/src/ptp-ml.c b/src/ptp-ml.c
index 8edbebf..c27b1fd 100644
--- a/src/ptp-ml.c
+++ b/src/ptp-ml.c
@@ -15,63 +15,7 @@
-static void fill_uint32(char* data, uint32_t value) {
-\tuint8_t* d = (uint8_t*)data;
-\t*d = value & 0xFF;
-}
-
-uint32_t menu_data_size(struct menu_entry * m2) {
-\tuint32_t size = 0;
-\treturn size;
-}
+static unsigned char cinema_payload[128*1024] __attribute__((aligned(32)));
@@ -87,6 +31,24 @@
-\t\tcase PTP_ML_GetMemory:
-\t\t\tmsg.param_count = 1;
-\t\t\tbreak;
+        case 0x500B: /* 500C protocol identity, version 1 */
+            msg.param_count = 2;
+            break;
+        case 0x500C: /* experimental 500C synthetic benchmark */
+            msg.param_count = 0;
+            break;
diff --git a/modules/raw_video/mlv_lite/mlv_lite.c b/modules/raw_video/mlv_lite/mlv_lite.c
--- a/modules/raw_video/mlv_lite/mlv_lite.c
+++ b/modules/raw_video/mlv_lite/mlv_lite.c
@@ -4014,6 +4014,10 @@
+static MENU_UPDATE_FUNC(cinema_buffer_update)
+{
+    MENU_SET_VALUE("N/A");
+}
"""


class ParseTests(unittest.TestCase):
    def test_scope_is_measured_per_file(self):
        parsed = auditor.parse_patch(SAMPLE_PATCH)
        self.assertEqual(sorted(parsed), ["modules/raw_video/mlv_lite/mlv_lite.c", "src/ptp-ml.c"])
        ptp = parsed["src/ptp-ml.c"]
        self.assertEqual(ptp["removed_defs"], ["fill_uint32", "menu_data_size"])
        self.assertEqual(ptp["removed_cases"], ["PTP_ML_GetMemory"])
        self.assertEqual(ptp["added_cases"], ["0x500B", "0x500C"])
        self.assertGreaterEqual(ptp["removed_lines"], 10)

    def test_added_lines_are_not_recorded_as_removed(self):
        parsed = auditor.parse_patch(SAMPLE_PATCH)
        mlv = parsed["modules/raw_video/mlv_lite/mlv_lite.c"]
        self.assertEqual(mlv["removed_defs"], [])
        self.assertEqual(mlv["removed_cases"], [])
        self.assertGreaterEqual(mlv["added_lines"], 4)

    def test_empty_patch_has_no_files(self):
        self.assertEqual(auditor.parse_patch(""), {})


class PolicyTests(unittest.TestCase):
    def test_allowed_removals_pass(self):
        parsed = auditor.parse_patch(SAMPLE_PATCH)
        policy = {
            "max_removed_lines": 260,
            "allowed_removed_defs": ["fill_uint32", "menu_data_size"],
            "allowed_removed_cases": ["PTP_ML_GetMemory"],
        }
        self.assertEqual(auditor.audit(parsed, policy, {}), [])

    def test_unexpected_removed_definition_fails(self):
        parsed = auditor.parse_patch(SAMPLE_PATCH)
        policy = {
            "allowed_removed_defs": ["fill_uint32"],
            "allowed_removed_cases": ["PTP_ML_GetMemory"],
        }
        violations = auditor.audit(parsed, policy, {})
        self.assertTrue(any("menu_data_size" in v for v in violations))

    def test_unexpected_removed_case_fails(self):
        parsed = auditor.parse_patch(SAMPLE_PATCH)
        policy = {"allowed_removed_defs": ["fill_uint32", "menu_data_size"], "allowed_removed_cases": []}
        violations = auditor.audit(parsed, policy, {})
        self.assertTrue(any("PTP_ML_GetMemory" in v for v in violations))

    def test_removed_line_budget_is_enforced(self):
        parsed = auditor.parse_patch(SAMPLE_PATCH)
        policy = {
            "max_removed_lines": 4,
            "allowed_removed_defs": ["fill_uint32", "menu_data_size"],
            "allowed_removed_cases": ["PTP_ML_GetMemory"],
        }
        violations = auditor.audit(parsed, policy, {})
        self.assertTrue(any("policy allows 4" in v for v in violations))

    def test_surviving_call_is_a_violation(self):
        parsed = auditor.parse_patch(SAMPLE_PATCH)
        sources = {"src/ptp-ml.c": "\t\t\tfill_uint32(dptr, m2->min);\n"}
        dangling = auditor.find_dangling_names(parsed, sources)
        self.assertEqual(dangling, {"src/ptp-ml.c": ["fill_uint32"]})
        violations = auditor.audit(parsed, {"allowed_removed_defs": ["fill_uint32"], "allowed_removed_cases": ["PTP_ML_GetMemory"]}, dangling)
        self.assertTrue(any("still referenced" in v for v in violations))


class ReportTests(unittest.TestCase):
    def test_report_names_files_and_decisions(self):
        parsed = auditor.parse_patch(SAMPLE_PATCH)
        report = auditor.render_report(parsed, {}, [], "audit/patch-policy.json")
        self.assertIn("# 500C patch scope audit", report)
        self.assertIn("src/ptp-ml.c", report)
        self.assertIn("fill_uint32", report)
        self.assertIn("Policy violations", report)

    def test_repository_policy_matches_the_sample_scope(self):
        policy_path = Path(__file__).resolve().parents[1] / "audit" / "patch-policy.json"
        policy = json.loads(policy_path.read_text())
        parsed = auditor.parse_patch(SAMPLE_PATCH)
        self.assertEqual(auditor.audit(parsed, policy, {}), [])


if __name__ == "__main__":
    unittest.main()
