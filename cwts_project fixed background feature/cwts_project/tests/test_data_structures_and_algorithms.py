"""Run from the project folder:  python -m unittest discover tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from data_structures import RecordDictionary, RecordList, ServiceQueue
from algorithms import selection_sort, binary_search


class TestDataStructures(unittest.TestCase):
    def test_dictionary(self):
        d = RecordDictionary()
        self.assertTrue(d.add(1, "a"))
        self.assertFalse(d.add(1, "b"))          # duplicate key
        self.assertFalse(d.add("", "c"))         # blank key
        self.assertEqual(d.get(1), "a")
        self.assertIsNone(d.get(2))
        self.assertTrue(d.update(1, "z"))
        self.assertEqual(d.remove(1), "z")

    def test_list(self):
        r = RecordList()
        r.add("x")
        r.add("y")
        self.assertEqual(r.get(1), "y")
        self.assertIsNone(r.get(5))
        self.assertEqual(r.remove("x"), "x")
        self.assertIsNone(r.remove("nope"))

    def test_queue_is_first_in_first_out(self):
        q = ServiceQueue()
        self.assertIsNone(q.dequeue())
        q.enqueue(1)
        q.enqueue(2)
        self.assertEqual(q.peek(), 1)
        self.assertEqual(q.dequeue(), 1)
        self.assertEqual(q.to_list(), [2])


class TestAlgorithms(unittest.TestCase):
    def test_selection_sort(self):
        data = [3, 1, 2]
        self.assertEqual(selection_sort(data), [1, 2, 3])
        self.assertEqual(selection_sort(data, reverse=True), [3, 2, 1])
        self.assertEqual(data, [3, 1, 2])         # original unchanged

    def test_binary_search(self):
        names = ["Ana", "Ben", "Kei", "Lia"]
        self.assertEqual(binary_search(names, "Kei"), 2)
        self.assertEqual(binary_search(names, "Zed"), -1)
        self.assertEqual(binary_search([], "x"), -1)


if __name__ == "__main__":
    unittest.main()
