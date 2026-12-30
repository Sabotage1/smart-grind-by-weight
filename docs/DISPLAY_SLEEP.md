# Configurable AMOLED sleep

This extends the pixel-shift implementation proposed in upstream PR #164. In
Menu → Display choose Off,1,2,5,10,15,30 or 60 minutes; default 5 minutes. The choice
is stored under the brightness namespace as `sleep_min`. Invalid stored values
fall back to 5 minutes. Existing brightness/dimming settings remain separate.

The CO5300 panel uses DISPOFF/DISPON while controller RAM and touch polling remain
active. Sleeping flush callbacks acknowledge LVGL without transferring pixels.
Wake invalidates the complete active screen. The first touch gesture (press,
hold and release) only wakes; a fresh touch is required to activate controls.
Weight activity also wakes a sleeping panel: a calibrated, non-faulted sensor
must report the selected 1–5 g of change within the recent 1-second window.
Menu → Display → Wake threshold selects 1, 2, 3, 4 or 5 g (default 1 g);
lower values are more sensitive. The setting is stored as brightness/wake_g
and applies immediately. Existing dimming thresholds are unchanged. Ordinary sub-threshold noise does not wake it.
Cup placement/removal does not synthesize a touch or invoke a motor command;
existing optional auto-start behavior remains unchanged. Active grind phases,physical motor activity,calibration,tuning,OTA and the
live Scale tool prevent sleep and wake the panel on the next display poll.

Pixel shifting freezes while asleep. Awake rendering and touch mapping continue
to use PR #164's existing offset/clipping code. The same public phase guard is
reused. The floating sleep list and bounded header hit target prevent menu
scroll jumps or a back-button hit area intercepting the new selector.

Host checks: `tests/test_weight_wake_settings.py`, `tests/test_weight_wake.py`, `tests/test_display_sleep.py`, `tests/test_pixel_shift.py`,
`tests/test_pixel_shift_update.py` and `tests/test_ui_idle_policy.py`. Default
sanitizers are address+undefined; `TEST_SANITIZERS=undefined` selects UBSan when
ASan is unavailable. The local verification uses UBSan and checks actual panel
commands,touch suppression,coordinate mapping,all UI/grind/motor/OTA guards,
clipped rendering and timer wrap. Production firmware also compiles. Hardware
sleep/wake timing,menu touch behavior and long-term OLED wear need device tests.

Boot animations,theme palettes,usage counters,board pins and motor commands are
not part of this change. It complements pixel shifting; neither feature is a
guarantee against OLED burn-in.
