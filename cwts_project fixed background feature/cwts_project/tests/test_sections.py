"""Tests for the section helpers (uses temporary in-memory students; nothing is saved)."""
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import db
from helpers import get_section_names, get_section_options, get_students_in_section, get_report_counts, NO_SECTION


def student(username, section):
    return {"username": username, "name": username, "email": "", "section": section, "role": "student", "password": ""}


class TestSections(unittest.TestCase):
    def setUp(self):
        users = {"a": student("a", "BSIT 2-1"), "b": student("b", "bsit 2-1"),
                 "c": student("c", "BSCS 1-1"), "d": student("d", ""),
                 "t": {**student("t", "BSIT 2-1"), "role": "instructor"}}
        reports = [{"student": "a", "status": "Approved"}, {"student": "a", "status": "Pending"},
                   {"student": "c", "status": "Approved"}]
        self.patches = [patch.object(db, "users", users), patch.object(db, "reports", reports),
                        patch.object(db, "sections", ["BSEE 3-1", "BSIT 2-1"])]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def test_options_include_admin_added_sections_without_duplicates(self):
        self.assertEqual(get_section_options(), ["BSCS 1-1", "BSEE 3-1", "BSIT 2-1"])

    def test_section_names_include_empty_sections_and_no_section_is_last(self):
        self.assertEqual(get_section_names(), ["BSCS 1-1", "BSEE 3-1", "BSIT 2-1", NO_SECTION])

    def test_students_in_section_ignores_case_and_instructors(self):
        self.assertEqual(sorted(s["username"] for s in get_students_in_section("BSIT 2-1")), ["a", "b"])
        self.assertEqual([s["username"] for s in get_students_in_section(NO_SECTION)], ["d"])

    def test_report_counts(self):
        counts = get_report_counts(get_students_in_section("BSIT 2-1"))
        self.assertEqual(counts, {"a": (2, 1), "b": (0, 0)})


if __name__ == "__main__":
    unittest.main()
