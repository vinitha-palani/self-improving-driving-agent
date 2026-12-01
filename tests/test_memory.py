import unittest
from memory_experiment.evaluate import compare

def row(outcome,time=10):return dict(outcome=outcome,duration_s=time)

class VerificationTests(unittest.TestCase):
    def test_reject_new_contact_despite_more_completions(self):
        b={'a':row('timeout'),'b':row('timeout'),'c':row('success')}
        c={'a':row('success'),'b':row('success'),'c':row('collision')}
        self.assertFalse(compare(b,c)['accepted'])
    def test_accept_completion_gain(self):
        self.assertTrue(compare({'a':row('timeout')},{'a':row('success')})['accepted'])
    def test_tie_requires_strict_efficiency_gain(self):
        b={'a':row('success',10)}
        self.assertFalse(compare(b,b)['accepted'])
        self.assertTrue(compare(b,{'a':row('success',9)})['accepted'])
    def test_reject_mismatched_scenarios(self):
        with self.assertRaises(AssertionError):compare({'a':row('success')},{'b':row('success')})
