import unittest
from tools.bridge_buffer import FrameQueue

class QueueTests(unittest.TestCase):
    def test_fifo(self):
        q=FrameQueue(4)
        q.push(0,b'ab')
        q.push(1,b'cd')
        self.assertEqual(q.pop(),(0,b'ab'))
        q.push(2,b'ef')
        self.assertEqual(q.pop(),(1,b'cd'))
        self.assertEqual(q.pop(),(2,b'ef'))
        self.assertIsNone(q.pop())
        self.assertEqual(q.used,0)
    def test_overflow(self):
        q=FrameQueue(2)
        q.push(0,b'ab')
        with self.assertRaises(ValueError):
            q.push(1,b'c')
        with self.assertRaises(RuntimeError):
            q.push(1,b'c')
        self.assertEqual(q.pop(),(0,b'ab'))
    def test_gap(self):
        q=FrameQueue(4)
        with self.assertRaises(ValueError):
            q.push(1,b'a')
        self.assertTrue(q.failed)
