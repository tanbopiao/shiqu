"""石渠算子行为测试。"""

import unittest
from shiqu.core import ShiquLibrary, ShiquError


class TestShiqu(unittest.TestCase):
    def setUp(self):
        self.now = [0.0]
        self.lib = ShiquLibrary(clock=lambda: self.now[0])
        self.lib.shelve("天工开物", "工艺", copies=2)

    def test_checkout_and_return(self):
        due = self.lib.checkout("天工开物", "宗伯", days=10)
        self.assertEqual(due, 10.0)
        self.lib.return_book("天工开物")
        statuses = [b["status"] for b in self.lib.search(title="天工开物")]
        self.assertIn("在阁", statuses)

    def test_no_available_copy(self):
        self.lib.checkout("天工开物", "甲")
        self.lib.checkout("天工开物", "乙")
        with self.assertRaisesRegex(ShiquError, "无在阁之册"):
            self.lib.checkout("天工开物", "丙")

    def test_overdue_detected(self):
        self.lib.checkout("天工开物", "甲", days=5)
        self.now[0] += 6.0
        self.assertEqual(len(self.lib.overdue()), 1)
        self.assertTrue(self.lib.return_book("天工开物"))

    def test_return_not_borrowed(self):
        with self.assertRaises(ShiquError):
            self.lib.return_book("天工开物")

    def test_search_by_category(self):
        self.lib.shelve("营造法式", "工艺")
        self.assertEqual(len(self.lib.search(category="工艺")), 3)

    def test_invalid_shelve(self):
        with self.assertRaises(ShiquError):
            self.lib.shelve("  ", "类")
        with self.assertRaises(ShiquError):
            self.lib.shelve("题", "类", copies=0)


if __name__ == "__main__":
    unittest.main()
