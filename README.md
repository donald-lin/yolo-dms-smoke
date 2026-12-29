# Driver monitoring on Jetson Orin Nano

A driver raises a phone. The detector labels the same region as both `phone` and `smoke`. Should the system send two alerts?

This prototype gives the phone priority when the boxes overlap by more than **0.60 IoU**. That avoids a duplicate alert, but can also suppress a genuine smoking event.

[Read the filter](detection_rules.py) · [See the live loop](dms_12_mac.py) · [Compare the five-class baseline](https://github.com/donald-lin/yolo-dms-yolov10-control)

## Try the rule offline

From the repository root, run the six synthetic cases with Python 3. They use only the standard library.

```sh
python3 -m unittest -v test_detection_rules
```

The [tests](test_detection_rules.py) cover detection order, separate objects, degenerate boxes and both threshold boundaries. A smoke score of exactly 0.25 survives the confidence check. At exactly 0.60 IoU, both labels survive.

## From frame to alert

The [Jetson prototype](dms_12_mac.py) runs YOLO on webcam frames, filters conflicting boxes and tracks how long each label has been visible. Radar and thermal readings appear alongside the camera feed.

| Detection | Time required before an alert | Cooldown |
| --- | ---: | ---: |
| Closed eyes | 1.5 s | 2 s |
| Phone | 1 s | 3 s |
| Smoke | One qualifying frame | 3 s |
| Yawn | One qualifying frame | 5 s |

The [training configuration](merged_data.yaml) adds smoke to the original five labels. The baseline's validation scores apply only to that earlier model. The six tests check the decision rules. Detection accuracy and road safety require separate evaluation.

## Hardware and privacy

- Review the local model paths and device settings before running the live scripts. The camera loop expects a USB camera, serial radar and an I²C thermal sensor. The Flask stream has no authentication. Use an isolated lab network with consenting participants.
- Discord alerts are off by default. Setting `DISCORD_WEBHOOK_URL` on the device enables external delivery of frames and sensor readings. Keep the URL out of source control and leave it unset for local experiments.
- The numbered scripts preserve earlier experiments. The [development notes in Chinese](PROGRESS_REPORT.md) describe the hardware setup.
