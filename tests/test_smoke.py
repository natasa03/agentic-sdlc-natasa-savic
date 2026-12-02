"""Placeholder smoke test so the CI pipeline has something to run.

Replaced by the real BDD/TDD tests in Module 5.
"""

import unittest

import src


class TestSmoke(unittest.TestCase):
    def test_package_is_importable(self):
        self.assertEqual(src.__version__, "0.0.0")
