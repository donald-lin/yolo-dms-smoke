"""Synthetic inputs for the filter used in the live camera loop."""
import unittest

from detection_rules import calc_iou, filter_boxes


def detection(name, xyxy=(0, 0, 10, 10), conf=0.9):
    return {"name": name, "xyxy": xyxy, "conf": conf}


class DetectionTests(unittest.TestCase):
    def test_overlap_is_symmetric(self):
        a, b = (0, 0, 10, 10), (5, 0, 15, 10)
        self.assertAlmostEqual(calc_iou(a, b), 1 / 3)
        self.assertEqual(calc_iou(a, b), calc_iou(b, a))

    def test_degenerate_box(self):
        self.assertEqual(calc_iou((1, 1, 1, 1), (1, 1, 1, 1)), 0)

    def test_phone_wins_even_if_seen_last(self):
        phone = detection("phone", conf=0.4)
        smoke = detection("smoke", conf=0.99)
        self.assertEqual(filter_boxes([smoke, phone]), [phone])

    def test_overlap_boundary(self):
        phone = detection("phone")
        smoke = detection("smoke", (0, 0, 6, 10))
        self.assertEqual(filter_boxes([phone, smoke]), [phone, smoke])

    def test_confidence_boundary(self):
        low, exact = detection("smoke", conf=0.249), detection("smoke", conf=0.25)
        self.assertEqual(filter_boxes([low, exact]), [exact])

    def test_separate_objects_keep_their_order(self):
        boxes = [detection("smoke"), detection("face"), detection("phone", (10, 0, 20, 10))]
        self.assertEqual(filter_boxes(iter(boxes)), boxes)


if __name__ == "__main__":
    unittest.main()
