import contextlib
import io
import re
import struct
import unittest
from tools.raw_benchmark import benchmark

class RawBenchmarkTests(unittest.TestCase):
    def run_frame(self, samples, width, height, bits=14):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            benchmark(struct.pack(f"<{len(samples)}H", *samples), width, height, bits)
        rows = out.getvalue().splitlines()
        self.assertEqual(len(rows), 5)
        for shift, row in enumerate(rows):
            self.assertTrue(row.startswith(f"shift={shift} "))
            rmse = float(re.search(r"rmse=([0-9.]+)", row).group(1))
            self.assertLessEqual(rmse, (1 << shift)-1)
        return rows

    def test_constant(self):
        self.run_frame([8192]*64, 8, 8)

    def test_gradient_and_cfa(self):
        self.run_frame([1000+(i//8)*100+(i%8)*200+(i%2)*500 for i in range(64)],8,8)

    def test_odd_width(self):
        self.run_frame([i*123 for i in range(35)],7,5)

    def test_extremes(self):
        self.run_frame([0,16383,16383,0]*16,8,8)

    def test_invalid_length(self):
        with self.assertRaises(ValueError):
            benchmark(b"\x00", 2, 2, 14)

    def test_invalid_sample(self):
        with self.assertRaises(ValueError):
            benchmark(struct.pack("<H",1024),1,1,10)

if __name__ == "__main__":
    unittest.main()
