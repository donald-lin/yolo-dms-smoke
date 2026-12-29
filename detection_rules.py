"""Post-process model predictions without a camera, GPU or model weights."""

SMOKE_MIN_CONF = 0.25
IOU_OVERLAP    = 0.6


def calc_iou(box1, box2):
    x1, y1 = max(box1[0], box2[0]), max(box1[1], box2[1])
    x2, y2 = min(box1[2], box2[2]), min(box1[3], box2[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    if inter == 0:
        return 0.0
    a1 = (box1[2]-box1[0]) * (box1[3]-box1[1])
    a2 = (box2[2]-box2[0]) * (box2[3]-box2[1])
    return inter / (a1 + a2 - inter)


def filter_boxes(all_boxes):
    """Prefer a phone over a strongly overlapping smoke detection."""
    filtered = [b for b in all_boxes if not (b["name"] == "smoke" and b["conf"] < SMOKE_MIN_CONF)]
    phone_boxes = [b["xyxy"] for b in filtered if b["name"] == "phone"]
    result = []
    for b in filtered:
        if b["name"] == "smoke" and any(calc_iou(b["xyxy"], p) > IOU_OVERLAP for p in phone_boxes):
            continue
        result.append(b)
    return result
