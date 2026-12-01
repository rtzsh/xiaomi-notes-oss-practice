# -*- coding: utf-8 -*-
"""Bar chart of the longest methods, used in the quality report."""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\doc\figures"
FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 26)
FONT_B = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 30)
FONT_S = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 22)

data = [
    ("SqlNote.setContent", 132, 53),
    ("GTaskManager.syncFolder", 124, 30),
    ("GTaskManager.syncContent", 103, 21),
    ("NotesListActivity.showCreate...", 84, 12),
    ("NoteEditActivity.initActivityState", 82, 15),
]

W, H = 1800, 900
img = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(img)
d.text((W // 2, 40), "最长方法与圈复杂度（Top 5）", font=FONT_B, fill=(34, 48, 60), anchor="ma")

left, top, right, bottom = 520, 120, 1700, 760
bar_h = 80
gap = 30
max_val = 140
for i, (name, length, cx) in enumerate(data):
    y = top + i * (bar_h + gap)
    d.text((left - 20, y + bar_h // 2), name, font=FONT_S, fill=(50, 65, 80), anchor="rm")
    w = int((right - left) * length / max_val)
    d.rectangle((left, y, left + w, y + bar_h), fill=(91, 143, 200))
    d.text((left + w + 12, y + bar_h // 2), f"{length} 行 / 复杂度 {cx}",
           font=FONT, fill=(50, 65, 80), anchor="lm")

d.line((left, bottom + 10, right, bottom + 10), fill=(120, 135, 150), width=2)
for tick in range(0, 141, 20):
    x = left + int((right - left) * tick / max_val)
    d.line((x, bottom + 10, x, bottom + 18), fill=(120, 135, 150), width=2)
    d.text((x, bottom + 25), str(tick), font=FONT_S, fill=(90, 105, 120), anchor="ma")

img.save(os.path.join(OUT, "fig_metrics.png"))
print("chart saved")
