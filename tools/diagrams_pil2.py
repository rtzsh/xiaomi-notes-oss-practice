# -*- coding: utf-8 -*-
"""Second pass of report figures: cleaner layouts."""
import os
from PIL import Image, ImageDraw, ImageFont
import math

OUT = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\doc\figures"
FONT_PATH = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
INK = (34, 48, 60)
BLUE = (220, 233, 247)
GREEN = (217, 242, 227)
YELLOW = (253, 241, 207)
GRAY = (247, 249, 251)
EDGE = (65, 87, 107)
MUTED = (90, 112, 133)
WHITE = (255, 255, 255)


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_PATH, size)


class C:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGB", (w, h), WHITE)
        self.d = ImageDraw.Draw(self.img)

    def box(self, x, y, w, h, title, lines=(), fill=BLUE, ts=30, bs=24):
        self.d.rounded_rectangle((x, y, x + w, y + h), radius=12, fill=fill, outline=INK, width=3)
        self.d.text((x + w / 2, y + 32), title, font=font(ts, True), fill=INK, anchor="mm")
        for i, line in enumerate(lines):
            self.d.text((x + 20, y + 76 + i * 36), line, font=font(bs), fill=INK, anchor="la")

    def ellipse(self, cx, cy, w, h, s, fill=BLUE):
        self.d.ellipse((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=fill, outline=INK, width=3)
        self.d.text((cx, cy), s, font=font(24), fill=INK, anchor="mm")

    def line(self, p1, p2, dashed=False, color=EDGE, width=3):
        x1, y1 = p1
        x2, y2 = p2
        if dashed:
            total = math.hypot(x2 - x1, y2 - y1) or 1
            step = 16
            t = 0
            while t < total:
                a = t / total
                b = min(1, (t + step) / total)
                self.d.line([(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a),
                             (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)], fill=color, width=width)
                t += step * 2
        else:
            self.d.line([p1, p2], fill=color, width=width)

    def arrow(self, p1, p2, label="", dashed=False, lx=None, ly=None, color=EDGE):
        self.line(p1, p2, dashed, color)
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        size = 15
        left = (p2[0] - size * math.cos(ang - 0.45), p2[1] - size * math.sin(ang - 0.45))
        right = (p2[0] - size * math.cos(ang + 0.45), p2[1] - size * math.sin(ang + 0.45))
        self.d.polygon([p2, left, right], fill=color)
        if label:
            if lx is None:
                lx = (p1[0] + p2[0]) / 2
            if ly is None:
                ly = (p1[1] + p2[1]) / 2 - 16
            tw = font(22).getlength(label)
            self.d.rectangle((lx - tw / 2 - 5, ly - 14, lx + tw / 2 + 5, ly + 14), fill=WHITE)
            self.d.text((lx, ly), label, font=font(22), fill=MUTED, anchor="mm")

    def poly_arrow(self, pts, label="", dashed=False, lx=None, ly=None):
        for i in range(len(pts) - 1):
            self.line(pts[i], pts[i + 1], dashed)
        p1, p2 = pts[-2], pts[-1]
        ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
        size = 15
        left = (p2[0] - size * math.cos(ang - 0.45), p2[1] - size * math.sin(ang - 0.45))
        right = (p2[0] - size * math.cos(ang + 0.45), p2[1] - size * math.sin(ang + 0.45))
        self.d.polygon([p2, left, right], fill=EDGE)
        if label:
            tw = font(22).getlength(label)
            self.d.rectangle((lx - tw / 2 - 5, ly - 14, lx + tw / 2 + 5, ly + 14), fill=WHITE)
            self.d.text((lx, ly), label, font=font(22), fill=MUTED, anchor="mm")

    def actor(self, x, y, label):
        r = 22
        self.d.ellipse((x - r, y - 120 - r, x + r, y - 120 + r), outline=INK, width=4, fill=WHITE)
        self.d.line([(x, y - 98), (x, y + 10)], fill=INK, width=4)
        self.d.line([(x - 45, y - 55), (x + 45, y - 55)], fill=INK, width=4)
        self.d.line([(x, y + 10), (x - 35, y + 70)], fill=INK, width=4)
        self.d.line([(x, y + 10), (x + 35, y + 70)], fill=INK, width=4)
        self.d.text((x, y + 110), label, font=font(30), fill=INK, anchor="mm")

    def save(self, name):
        self.img.save(os.path.join(OUT, name))


def usecase(name, new):
    c = C(2500, 1750)
    c.d.rounded_rectangle((360, 80, 2440, 1660), radius=22, outline=MUTED, width=4, fill=(251, 252, 253))
    c.d.text((400, 115), "小米便签系统边界", font=font(26), fill=MUTED, anchor="la")
    c.actor(180, 860, "用户")

    items = [
        ("新建 / 编辑便签", 1080, 340, BLUE), ("清单模式", 1080, 660, BLUE),
        ("设置背景 / 字体", 1080, 980, BLUE), ("设置定时提醒", 1080, 1300, BLUE),
        ("文件夹管理", 1620, 340, BLUE), ("搜索便签", 1620, 660, BLUE),
        ("导出文本", 1620, 980, BLUE), ("桌面小部件", 1620, 1300, BLUE),
        ("Google Tasks 同步", 2160, 340, BLUE),
    ]
    if new:
        items += [("AI 摘要与标签", 2160, 660, GREEN), ("导出 Markdown", 2160, 980, GREEN),
                  ("AI 参数设置", 2160, 1300, GREEN)]

    for text, x, y, fill in items:
        c.ellipse(x, y, 380, 130, text, fill)
        c.arrow((240, 850), (x - 190, y), color=(123, 143, 163))
    c.d.text((1400, 1710), "绿色为维护新增用例" if new else "原始系统用例模型",
             font=font(26), fill=MUTED, anchor="mm")
    c.save(name)


def package():
    c = C(2500, 1700)
    c.box(880, 110, 700, 180, "net.micode.notes.ui", ["列表页 / 编辑页 / 提醒 / 设置"], YELLOW)
    c.box(240, 560, 620, 170, "net.micode.notes.model", ["WorkingNote / Note"], BLUE)
    c.box(1600, 560, 660, 170, "net.micode.notes.gtask", ["Task / TaskList / GTaskManager"], BLUE)
    c.box(180, 1180, 520, 170, "net.micode.notes.tool", ["DataUtils / MarkdownExporter"], BLUE)
    c.box(900, 1180, 620, 170, "net.micode.notes.data", ["NotesProvider / DBHelper"], BLUE)
    c.box(1740, 1180, 560, 170, "net.micode.notes.ai", ["AiClient / NoteAiService"], GREEN)

    c.arrow((1080, 290), (640, 560), "调用", lx=790, ly=420)
    c.arrow((1400, 290), (1820, 560), "启动同步", lx=1700, ly=420)
    c.poly_arrow([(900, 290), (90, 290), (90, 1265), (180, 1265)], "导出", True, lx=180, ly=760)
    c.poly_arrow([(1580, 290), (2390, 290), (2390, 1265), (2300, 1265)], "AI 摘要", True, lx=2320, ly=760)
    c.arrow((620, 730), (1060, 1180), "CRUD", lx=760, ly=1010)
    c.arrow((1750, 730), (1400, 1180), "同步读写", lx=1660, ly=1010)
    c.arrow((700, 1265), (900, 1265), "文本处理", lx=800, ly=1235)
    c.d.text((1250, 1560), "绿色为维护新增包；虚线为维护新增依赖", font=font(24), fill=MUTED, anchor="mm")
    c.save("fig_package.png")


def class_data():
    c = C(2600, 1700)
    c.d.text((1300, 70), "数据模型核心类", font=font(40, True), fill=INK, anchor="mm")
    c.box(920, 150, 760, 190, "Notes", ["+ AUTHORITY / CONTENT_NOTE_URI", "+ NoteColumns / DataColumns"])
    c.box(120, 600, 760, 250, "NotesProvider", ["+ query() / insert()", "+ update() / delete()", "- increaseNoteVersion()"])
    c.box(1640, 600, 800, 250, "NotesDatabaseHelper", ["+ onCreate() / onUpgrade()", "- createNoteTable()", "- reCreate*Triggers()"])
    c.box(120, 1180, 760, 250, "Note", ["- mNoteDiffValues", "+ syncNote()", "+ getNewNoteId()"])
    c.box(940, 1180, 760, 250, "WorkingNote", ["- mNote / mContent", "+ load() / saveNote()", "+ setAiSummary()"])
    c.box(1780, 1180, 720, 250, "SqlNote", ["+ commit(validateVersion)", "+ setContent(JSON)", "+ getContent()"])

    c.arrow((1080, 340), (620, 600), "常量", dashed=True, lx=800, ly=470)
    c.arrow((1520, 340), (1900, 600), "建表", dashed=True, lx=1760, ly=470)
    c.arrow((500, 1180), (500, 850), "CRUD", lx=560, ly=1020)
    c.arrow((940, 1300), (880, 1300), "持有", lx=910, ly=1268)
    c.arrow((1080, 1180), (700, 850), "保存", dashed=True, lx=940, ly=1010)
    c.arrow((1900, 1180), (820, 850), "同步镜像", dashed=True, lx=1420, ly=960)
    c.save("fig_class_data.png")


def class_ai():
    c = C(2400, 1500)
    c.d.text((1200, 70), "AI 摘要子系统设计类图", font=font(40, True), fill=INK, anchor="mm")
    c.box(820, 150, 760, 190, "NoteEditActivity", ["+ requestAiSummary()", "+ showAiResultDialog()"], YELLOW)
    c.box(820, 540, 760, 190, "NoteAiService", ["+ summarize(ctx, text, cb)"], GREEN)
    c.box(100, 1040, 560, 180, "AiConfig", ["+ getEndpoint() / getKey()"], GREEN)
    c.box(760, 1040, 560, 180, "AiClient", ["+ summarize(text)"], GREEN)
    c.box(1420, 1040, 600, 180, "LocalSummarizer", ["+ summarize(text)"], GREEN)
    c.box(1020, 1300, 560, 130, "AiResult", ["summary / tags"], GREEN)

    c.arrow((1200, 340), (1200, 540), "调用", lx=1260, ly=450)
    c.arrow((1000, 730), (560, 1040), "读取配置", lx=730, ly=900)
    c.arrow((1150, 730), (1080, 1040), "远程调用", lx=1060, ly=900)
    c.arrow((1400, 730), (1650, 1040), "失败降级", dashed=True, lx=1580, ly=900)
    c.arrow((1040, 1220), (1120, 1300), dashed=True)
    c.arrow((1720, 1220), (1580, 1300), dashed=True)
    c.save("fig_class_ai.png")


def arch():
    c = C(2600, 1700)
    c.d.text((1300, 70), "维护后的软件分层架构（绿色为新增组件）", font=font(40, True), fill=INK, anchor="mm")
    layers = [
        ("表现层", 200, ["NotesListActivity", "NoteEditActivity", "AlarmAlertActivity", "AppWidget"]),
        ("业务层", 660, ["WorkingNote / Note", "NoteAiService", "MarkdownExporter", "DataUtils"]),
        ("数据层", 1120, ["NotesProvider", "NotesDatabaseHelper", "SqlNote / GTaskManager", "ContentResolver"]),
    ]
    new = {"NoteAiService", "MarkdownExporter"}
    for name, y, items in layers:
        c.d.rounded_rectangle((110, y, 2490, y + 330), radius=16, fill=GRAY, outline=(138, 160, 180), width=3)
        c.d.text((160, y + 50), name, font=font(30, True), fill=INK, anchor="la")
        x = 420
        for item in items:
            c.d.rounded_rectangle((x, y + 100, x + 490, y + 240), radius=10,
                                  fill=GREEN if item in new else BLUE, outline=INK, width=3)
            c.d.text((x + 245, y + 170), item, font=font(24), fill=INK, anchor="mm")
            x += 520
    c.arrow((1300, 530), (1300, 660), "调用", lx=1360, ly=595)
    c.arrow((1300, 990), (1300, 1120), "读写", lx=1360, ly=1055)
    c.d.text((1300, 1570), "平台能力：AlarmManager / AppWidgetManager / SAF / HttpURLConnection",
             font=font(24), fill=MUTED, anchor="mm")
    c.save("fig_arch_after.png")


if __name__ == "__main__":
    usecase("fig_usecase_before.png", False)
    usecase("fig_usecase_after.png", True)
    package()
    class_data()
    class_ai()
    arch()
    print("ok")
