import unittest

from replay import Rule, replay, sequence


def frame(name):
    return {"name": name, "conf": 0.8, "xyxy": (0, 0, 20, 20)}


class TimingTests(unittest.TestCase):
    def test_blink(self):
        self.assertEqual(replay([(0, [frame("eyeclose")]), (100, [])]), [])

    def test_eye_threshold_and_single_alert(self):
        frames = [(t, [frame("eyeclose")]) for t in range(0, 2001, 100)]
        self.assertEqual(replay(frames), [(1500, "eyeclose")])

    def test_immediate_rules(self):
        for name in ("smoke", "yawn"):
            self.assertEqual(replay([(0, [frame(name)])]), [(0, name)])

    def test_strict_reset(self):
        self.assertEqual(replay(sequence("++++.++++++")), [])

    def test_exact_gap_allowed(self):
        self.assertEqual(replay(sequence("++......+++"), 600), [(1000, "phone")])

    def test_long_gap_resets(self):
        self.assertEqual(replay(sequence("++.......++"), 600), [])

    def test_never_trigger_on_missing_frame(self):
        self.assertEqual(replay(sequence("++++++++++."), 600), [])

    def test_filter_runs_first(self):
        frames = [(t, [frame("smoke"), frame("phone")]) for t in range(0, 1100, 100)]
        self.assertEqual(replay(frames), [(1000, "phone")])

    def test_two_episodes(self):
        self.assertEqual(
            replay(sequence("+++++++++++.+++++++++++")),
            [(1000, "phone"), (2200, "phone")],
        )

    def test_out_of_order(self):
        rule = Rule(1000)
        rule.update(1, True)
        with self.assertRaises(ValueError):
            rule.update(1, False)
