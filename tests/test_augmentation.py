"""Ensure two-view aggregation cannot silently weaken a baseline STOP."""
import unittest
from diagnostics.augmentation.run import aggregate


class AugmentationTests(unittest.TestCase):
    def test_either_stop_vetoes_go(self):
        self.assertEqual(aggregate('STOP', 'GO'), 'STOP')
        self.assertEqual(aggregate('GO', 'STOP'), 'STOP')
        self.assertEqual(aggregate('STOP', 'STOP'), 'STOP')
        self.assertEqual(aggregate('GO', 'GO'), 'GO')
