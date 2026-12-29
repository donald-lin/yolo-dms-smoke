# Driver monitoring on a Jetson Orin Nano

[**Download the 18-second MP4**](https://github.com/donald-lin/yolo-dms-smoke/raw/refs/heads/main/demo/driver-monitoring.mp4) · [Replay the alert rules](replay.py) · [See the trial results](#indoor-trials)

A phone can disappear from the detector for a few frames even when it stays in the driver's hand. Allowing short gaps helped the system catch more phone use. It also made drinking from a cup much more likely to trigger a false alarm.

## Video demo

[![Four indoor demonstrations of closed eyes, simulated smoking, yawning and holding a phone. Click to download the MP4.](demo/preview.gif)](https://github.com/donald-lin/yolo-dms-smoke/raw/refs/heads/main/demo/driver-monitoring.mp4)

The clips come from my thesis defense. Eye closure and simulated smoking were live trials. Yawning and phone use were replays of recorded actions. Each clip ends on a held frame so the alert is easier to see.

## What changed when I allowed a 0.6-second gap?

| Action | Strict timer | With gap tolerance |
| --- | ---: | ---: |
| Holding a phone, alerts wanted | 1 of 10 | 5 of 10 |
| Drinking, alerts unwanted | 0 of 9 | 6 of 9 |

The timer connected intermittent detections in both cases. A better next experiment would test whether the object near the mouth is a cup or a phone before extending the timer.

## Run the example

Use Python 3.10+ from the repository root. The replay needs only the standard library.

```sh
python3 replay.py
python3 -m unittest -v test_detection_rules test_replay
```

Each character in `++++....+++` represents a 100 ms sample. A plus marks a phone detection and a dot marks a miss. The strict timer resets on the first miss. The tolerant timer keeps the original start time across a 400 ms interruption and alerts on the final positive sample at 1.0 s.

- [Box filtering](detection_rules.py) drops smoking detections below 0.25 confidence and favors a phone when the two boxes overlap by more than 0.60 IoU. This can suppress a genuine smoking detection.
- [Timing replay](replay.py) compares both timer policies using synthetic inputs. It emits one alert per episode. The [archived camera loop](dms_12_mac.py) uses a strict reset and per-label cooldowns.
- [Filter tests](test_detection_rules.py) and [timing tests](test_replay.py) cover threshold boundaries, short gaps, repeated episodes and simultaneous detections. These tests cannot establish detection accuracy.

## Indoor trials

I evaluated the deployed YOLOv10n model in 54 trials with one participant seated indoors. A pen stood in for a cigarette. These were controlled demonstrations with no in-vehicle or long-duration driving tests.

| Action | Evaluation | Alert rule | Observed result |
| --- | --- | --- | --- |
| Closed eyes | Live | 1.5 seconds | 5/5 alerts, 1.50–1.53 s after the first candidate |
| Simulated smoking | Live | One qualifying detection | 5/5 alerts, **3 labeled smoking and 2 labeled phone** |
| Yawning | Offline replay | One qualifying detection | 5/5 alerts |
| Phone in hand | Offline replay | 1.0 second with gap tolerance | 5/10 alerts |
| Looking ahead | Offline replay | No alert expected | 0/10 false alarms |
| Checking a mirror | Offline replay | No alert expected | 0/10 false alarms |
| Drinking | Offline replay | No alert expected | 6/9 false alarms |

## What the model learned

The [five-class baseline](https://github.com/donald-lin/yolo-dms-yolov10-control) trained for four epochs. I then added smoking and fine-tuned for 50 epochs at 640 × 640 with a batch size of 16. The [six classes](merged_data.yaml) are closed eyes, open eyes, face, phone, yawn and smoking.

| Precision | Recall | mAP@0.50 | mAP@0.50–0.95 |
| ---: | ---: | ---: | ---: |
| 0.900 | 0.876 | 0.920 | 0.754 |

These are bounding-box metrics on the validation set. Some source images appear in more than one split, limiting conclusions about unseen drivers. The event counts above come from separate action trials. Results are from Chapter 6 of my thesis and slides 30–31 of the English defense presentation.

## Hardware and privacy

The numbered scripts preserve earlier experiments. The camera prototype uses a USB camera, serial radar and an I²C thermal sensor. Review device settings and model paths before running it. The Flask stream has no authentication. Use an isolated lab network with consenting participants.

Discord alerts are off by default. Setting `DISCORD_WEBHOOK_URL` on the device enables external delivery of frames and sensor readings. Leave it unset for local experiments and keep credentials out of source control.

[Development notes in Chinese](PROGRESS_REPORT.md) · [Fall detection](https://github.com/donald-lin/edge-ai-rescue-robot) · [Industrial gauge inspection](https://github.com/donald-lin/industrial-gauge-inspection)
