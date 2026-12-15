# -*- coding: utf-8 -*-
"""Build the final 11-slide, 8-minute results presentation."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

ASSETS = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\assets"
OUT = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\doc\汇报ppt.pptx"

DARK = RGBColor(0x22, 0x30, 0x3C)
GRAY = RGBColor(0x44, 0x55, 0x66)
RED = RGBColor(0xC0, 0x00, 0x00)
BLUE = RGBColor(0x2E, 0x6D, 0xA4)
GREEN = RGBColor(0x2E, 0x7D, 0x4F)
PURPLE = RGBColor(0x6B, 0x4F, 0x9A)

# 以定稿的 12 页 deck 为基础，保留前 11 页，再重排为 11 页成果汇报。
# 先删页、后修改已有页，不新增 slide，避免 python-pptx 复用 partname。
prs = Presentation(os.path.join(ASSETS, "base12.pptx"))


def delete_slide(index):
    lst = prs.slides._sldIdLst
    slides = list(lst)
    rId = slides[index].get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
    prs.part.drop_rel(rId)
    lst.remove(slides[index])


for idx in (11,):
    delete_slide(idx)


def style_run(run, size=20, bold=False, color=DARK, name="微软雅黑"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = name
    run.font.color.rgb = color


def set_title(slide, text, size=28):
    title = slide.shapes.title
    title.text = ""
    p = title.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = text
    style_run(r, size, True, RED)


def body_box(slide, x, y, w, h):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    return tb, tf


def add_bullets(tf, items, size=20, color=DARK, spacing=8):
    tf.clear()
    for i, text in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(spacing)
        r = p.add_run()
        r.text = "• " + text
        style_run(r, size, False, color)


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def clear_slide_except_title(slide):
    for shape in list(slide.shapes):
        if shape.is_placeholder and shape.placeholder_format.idx == 0:
            continue
        shape._element.getparent().remove(shape._element)


def add_phone(slide, filename, x, y, width, caption_text):
    path = os.path.join(ASSETS, filename)
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(width))
    cap_top = y + pic.height / 914400 + 0.02
    tb = slide.shapes.add_textbox(Inches(x - 0.12), Inches(cap_top), Inches(width + 0.24), Inches(0.42))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = caption_text
    r.font.size = Pt(9.5)
    r.font.name = "微软雅黑"
    r.font.color.rgb = GRAY


def add_side_text(slide, x, y, w, h, heading, items, size=14, heading_color=RED):
    tb, tf = body_box(slide, x, y, w, h)
    tf.clear()
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = heading
    style_run(r, 18, True, heading_color)
    for text in items:
        p = tf.add_paragraph()
        p.space_before = Pt(7)
        r = p.add_run()
        r.text = "• " + text
        style_run(r, size, False, DARK)


def add_card(slide, x, y, w, h, heading, items, heading_color, fill_color, size=14, anchor_middle=False):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = RGBColor(0xC9, 0xD8, 0xE6)
    card.shadow.inherit = False
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE if anchor_middle else MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.18)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.15)
    tf.margin_bottom = Inches(0.08)
    tf.clear()
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = heading
    style_run(r, 17, True, heading_color)
    for item in items:
        p = tf.add_paragraph()
        p.space_before = Pt(5)
        r = p.add_run()
        r.text = "• " + item
        style_run(r, size, False, DARK)


def add_feature_card(slide, x, y, w, h, heading, items, heading_color, fill_color):
    add_card(slide, x, y, w, h, heading, items, heading_color, fill_color, size=13)


def add_metric(slide, x, y, w, h, value, label, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0xF3, 0xF7, 0xFB)
    shape.line.color.rgb = RGBColor(0xD3, 0xDF, 0xEA)
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.16)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.06)
    tf.margin_bottom = Inches(0.06)
    tf.clear()
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = value
    style_run(r, 25, True, color)
    p = tf.add_paragraph()
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    style_run(r, 11, False, GRAY)


def add_member_card(slide, x, y, w, h, name, role, items, color):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = RGBColor(0xFB, 0xFC, 0xFE)
    card.line.color.rgb = RGBColor(0xC9, 0xD8, 0xE6)
    card.shadow.inherit = False
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.18)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.14)
    tf.margin_bottom = Inches(0.08)
    tf.clear()
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = name
    style_run(r, 19, True, color)
    p = tf.add_paragraph()
    p.space_before = Pt(1)
    r = p.add_run()
    r.text = role
    style_run(r, 10.5, False, GRAY)
    for item in items:
        p = tf.add_paragraph()
        p.space_before = Pt(6)
        r = p.add_run()
        r.text = "• " + item
        style_run(r, 13, False, DARK)


# ---------- slide 1: title ----------
s = prs.slides[0]
box = s.shapes[0]
tf = box.text_frame
tf.clear()
p = tf.paragraphs[0]
r = p.add_run()
r.text = "小米便签（MiCode/Notes）"
style_run(r, 40, True, RED)
p2 = tf.add_paragraph()
r2 = p2.add_run()
r2.text = "课程实践成果演示"
style_run(r2, 32, True, DARK)
p3 = tf.add_paragraph()
r3 = p3.add_run()
r3.text = "团队：王陈业（组长）、袁诗文、龚健"
style_run(r3, 22, False, GRAY)
p4 = tf.add_paragraph()
r4 = p4.add_run()
r4.text = "4 项维护 · 21 项功能 · 22 个单元测试"
style_run(r4, 19, True, GREEN)
for shape in s.shapes:
    if shape.has_text_frame and "实践成果汇报" in shape.text_frame.text:
        shape.text_frame.text = "成果演示"
        for para in shape.text_frame.paragraphs:
            for run in para.runs:
                style_run(run, 20, True, RED)
tb, tf = body_box(s, 0.6, 5.55, 12.1, 0.5)
tf.clear()
p = tf.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "2026 年 12 月 · github.com/rtzsh/xiaomi-notes-oss-practice"
style_run(r, 11, False, GRAY)
add_notes(s, "各位老师好，我们汇报小米便签课程实践的成果。汇报按 8 分钟设计：维护前缺陷 0.5 分钟、团队贡献 2 分钟、功能展示 3 分钟、质量与测试 1 分钟、运行与现场演示 1.5 分钟。")


# ---------- slide 2: defects before maintenance ----------
s = prs.slides[1]
set_title(s, "维护前：原始代码存在哪些问题")
clear_slide_except_title(s)
add_card(s, 0.45, 1.22, 4.0, 4.45, "构建与运行：直接阻断", [
    "Android 12+ 组件缺 exported 声明",
    "Notification.setLatestEventInfo 已删除",
    "Apache HttpClient 无兼容库",
    "没有 Gradle 配置，只能手工编译",
], RED, RGBColor(0xFF, 0xF3, 0xF3), size=13.5, anchor_middle=True)
add_card(s, 4.65, 1.22, 4.0, 4.45, "数据层：必现缺陷", [
    "通话便签 SQL 函数不存在，创建即崩",
    "批量删除 selection=null，静默失效",
    "版本更新 NPE / SQL 注入",
    "两处 Cursor 泄漏",
    "新建便签 insert=null 时 NPE",
], RGBColor(0xB4, 0x5A, 0x00), RGBColor(0xFF, 0xF8, 0xEA), size=13.5, anchor_middle=True)
add_card(s, 8.85, 1.22, 4.0, 4.45, "工程质量：历史债务", [
    "SqlNote.setContent 132 行 / 复杂度 53",
    "19 个方法 >50 行；26 个方法复杂度 >10",
    "12 处 TODO；42 处 printStackTrace",
    "8 处 catch(Exception) 吞异常",
    "605 处硬编码字符串",
], PURPLE, RGBColor(0xFA, 0xF4, 0xFB), size=13.5, anchor_middle=True)

tb, tf = body_box(s, 0.45, 5.95, 12.4, 0.55)
tf.clear()
p = tf.paragraphs[0]
r = p.add_run()
r.text = "维护前状态：构建/运行受阻、数据层必现缺陷、质量债集中；接下来按团队分工展示修复与新增成果。"
style_run(r, 12, False, GRAY)
add_notes(s, "这一页先说明维护前的原始状态：工程在现代 Android 上直接构建和运行受阻；数据层有 5 个必现缺陷，比如通话便签创建即崩、批量删除静默失效；质量分析显示还有长方法、异常吞掉、硬编码等历史债务。后面再看我们怎么修、团队怎么分工。")


# ---------- slide 3: results and team ----------
s = prs.slides[2]
set_title(s, "项目成果与团队分工")
clear_slide_except_title(s)
add_metric(s, 0.45, 1.12, 2.85, 0.95, "46", "维护后 Java 类（原 39）", BLUE)
add_metric(s, 3.55, 1.12, 2.85, 0.95, "4", "项维护", RED)
add_metric(s, 6.65, 1.12, 2.85, 0.95, "21", "项功能", GREEN)
add_metric(s, 9.75, 1.12, 2.85, 0.95, "22", "个 JUnit 用例", PURPLE)

add_member_card(s, 0.45, 2.25, 4.05, 3.55, "王陈业（组长）", "统筹 / 版本库 / 构建 / 兼容 / 缺陷修复", [
    "三成员分支整合到 develop",
    "Android 12+ 兼容与 AGP 9 适配",
    "数据层 5 处缺陷修复",
    "文本导出目录兼容性修复",
], BLUE)
add_member_card(s, 4.65, 2.25, 4.05, 3.55, "袁诗文", "AI / 数据库 / 编辑页 / 列表集成", [
    "AI 摘要与标签（LLM）",
    "OpenAI 兼容接口 + 本地降级",
    "数据库 V5 与页面集成",
    "LocalSummarizer 7 个测试",
], GREEN)
add_member_card(s, 8.85, 2.25, 4.05, 3.55, "龚健", "Markdown / AI 设置 / 列表 / 质量数据", [
    "Markdown 导出（SAF）",
    "AI 参数设置入口",
    "列表页菜单与结果集成",
    "MarkdownExporter 8 个测试",
], RED)

tb, tf = body_box(s, 0.45, 5.98, 12.4, 0.55)
tf.clear()
p = tf.paragraphs[0]
r = p.add_run()
r.text = "成果物：develop 源码 · 4 份课程文档 + 19 页功能手册 · 可运行 APK · Android Studio 一键 Run"
style_run(r, 12, False, GRAY)
add_notes(s, "团队贡献是汇报重点：三个人各负责一条主线，最后都合并到 develop。先看 4 个数字：46 个类、4 项维护、21 项功能、22 个单元测试；下面三个卡片分别是三位成员的负责内容和可验证结果。")


# ---------- slide 3: feature overview ----------
s = prs.slides[3]
set_title(s, "功能全景：21 项功能")
clear_slide_except_title(s)
add_feature_card(s, 0.45, 1.25, 2.95, 4.65, "便签基础  7 项", [
    "列表与打开", "新建便签", "编辑与自动保存", "背景颜色", "文字大小", "清单模式", "删除便签",
], BLUE, RGBColor(0xF2, 0xF7, 0xFC))
add_feature_card(s, 3.58, 1.25, 2.95, 4.65, "组织与检索  6 项", [
    "文件夹管理", "批量删除 / 移动", "搜索", "定时提醒", "分享", "发送到桌面",
], GREEN, RGBColor(0xF1, 0xF8, 0xF3))
add_feature_card(s, 6.71, 1.25, 2.95, 4.65, "导出与 AI  4 项", [
    "导出文本", "Markdown 导出（新增）", "AI 摘要与标签（新增）", "AI 参数设置（新增）",
], RED, RGBColor(0xFF, 0xF7, 0xE8))
add_feature_card(s, 9.84, 1.25, 2.95, 4.65, "系统集成  4 项", [
    "通话便签", "桌面小部件", "设置", "Google Tasks 同步",
], PURPLE, RGBColor(0xFA, 0xF4, 0xFB))
tb, tf = body_box(s, 0.45, 6.12, 12.4, 0.5)
tf.clear()
p = tf.paragraphs[0]
r = p.add_run()
r.text = "21 项功能均保留并验证；AI 摘要与标签、AI 参数设置、Markdown 导出为本次新增。"
style_run(r, 12, False, GRAY)
add_notes(s, "这一页把功能一次铺开：基础 7、组织检索 6、导出 AI 4、系统集成 4，共 21 项。新增的是右二卡片的三项 AI/Markdown 功能，后面按成员展开。")


# ---------- slide 4: Wang contribution ----------
s = prs.slides[4]
set_title(s, "团队贡献 1：王陈业——兼容与缺陷修复")
clear_slide_except_title(s)
add_card(s, 0.45, 1.22, 6.0, 4.65, "构建与 Android 12+ 兼容", [
    "组件 exported 声明、通知 Channel 迁移",
    "Apache HttpClient 兼容库",
    "Gradle 9.4.1 / AGP 9.0.0 / JDK 21",
    "移除非法 uses-sdk、R.id switch 改 if/else",
    "Android Studio / 雷电模拟器直接 Run",
], BLUE, RGBColor(0xF2, 0xF7, 0xFC), size=14, anchor_middle=True)
add_card(s, 6.55, 1.22, 6.0, 4.65, "数据层 5 处缺陷", [
    "通话便签：SQL 函数缺失 → Java 号码归一化",
    "批量删除：null 条件恒假 → 真实删除",
    "版本更新：NPE / SQL 注入 → 参数绑定",
    "两处 Cursor 泄漏 → finally 关闭",
    "新建便签：insert 返回 null → 判空返回 0",
], RED, RGBColor(0xFF, 0xF4, 0xF4), size=14, anchor_middle=True)
tb, tf = body_box(s, 0.45, 6.05, 12.4, 0.55)
tf.clear()
p = tf.paragraphs[0]
r = p.add_run()
r.text = "验证：PhoneNumberMatcher 7 个测试 + 真实路径回归；APK 在 Android 9 雷电和 Android 16 模拟器运行。"
style_run(r, 12, False, GRAY)
add_notes(s, "王陈业负责两条线：一条是把 2013 年的工程搬到现代 Android 和 AGP 9 上，另一条是修数据层的 5 个真实缺陷。重点不是改了哪一行，而是把‘不能构建、批量删除失效、通话便签必崩’这些问题变成可运行、可验证的结果。")


# ---------- slide 5: Yuan contribution ----------
s = prs.slides[5]
set_title(s, "团队贡献 2：袁诗文——LLM AI 功能")
clear_slide_except_title(s)
add_phone(s, "func_ai.png", 0.55, 1.30, 2.35, "AI 结果框：摘要、标签、来源")
add_phone(s, "func_ai_list.png", 3.15, 1.30, 2.35, "保存后列表显示 # 标签")
add_side_text(s, 5.95, 1.25, 6.85, 5.7, "AI 摘要与标签", [
    "接入 OpenAI 兼容 LLM，默认 DeepSeek",
    "Endpoint / API Key / Model 可配置",
    "未配置 Key 或请求失败 → 本地摘要降级",
    "DB V5 新增 ai_summary / ai_tags",
    "结果可插入正文或保存到便签，列表显示标签",
    "LocalSummarizer 7 个 JUnit 测试",
], size=14)
add_notes(s, "袁诗文负责 LLM 功能。左边是实际运行结果：未配置 Key 时显示本地摘要，保存后在列表出现 #便签 miui 你的 标签；配置真实 Key 后会走 OpenAI 兼容接口，失败仍能本地降级，不会崩。")


# ---------- slide 6: Gong contribution ----------
s = prs.slides[6]
set_title(s, "团队贡献 3：龚健——Markdown 与 AI 设置")
clear_slide_except_title(s)
add_phone(s, "func_export_md.png", 0.55, 1.30, 2.35, "Markdown：系统文件选择器")
add_phone(s, "func_ai_settings.png", 3.15, 1.30, 2.35, "AI 设置：Endpoint / Key / Model")
add_side_text(s, 5.95, 1.25, 6.85, 5.7, "Markdown 导出与 AI 设置", [
    "纯 Java MarkdownExporter，按文件夹分组",
    "SAF 导出 .md，无需存储权限",
    "标题截断、时间/标签、特殊字符转义",
    "AI 设置入口与列表页集成",
    "默认 DeepSeek 兼容接口",
    "MarkdownExporter 8 个 JUnit 测试",
], size=14)
add_notes(s, "龚健负责 Markdown 导出和 AI 设置入口。导出走 Android 系统的文件选择器，不依赖存储权限；Markdown 渲染是纯 Java 的，所以 8 个用例可以直接在 JVM 上跑。")


# ---------- slide 7: run screenshots 1 ----------
s = prs.slides[7]
set_title(s, "运行实拍 1：便签基础与清单")
clear_slide_except_title(s)
add_phone(s, "func_list2.png", 0.42, 1.30, 2.05, "列表页：文件夹与便签")
add_phone(s, "func_editor.png", 2.57, 1.30, 2.05, "编辑页：返回自动保存")
add_phone(s, "func_checklist2.png", 4.72, 1.30, 2.05, "清单模式：√ / □ 勾选")
add_side_text(s, 7.05, 1.25, 5.8, 5.5, "基础功能实拍", [
    "写便签 / 菜单新建，返回自动保存",
    "五色背景、四档字号",
    "清单模式：每行复选框，勾选后保存 √ / □",
    "删除、分享、发送到桌面",
], size=14)
add_notes(s, "从这一页开始是实际运行截图，全部来自 Android 9 雷电模拟器。先看基础链路：列表、编辑、清单；所有截图都是真实点击后的界面。")


# ---------- slide 8: run screenshots 2 ----------
s = prs.slides[8]
set_title(s, "运行实拍 2：组织、提醒与检索")
clear_slide_except_title(s)
add_phone(s, "func_folder_list.png", 0.42, 1.30, 2.05, "文件夹：新建并显示便签数")
add_phone(s, "func_batch2.png", 2.57, 1.30, 2.05, "批量：长按进入多选")
add_phone(s, "func_remind.png", 4.72, 1.30, 2.05, "提醒：选择日期与时间")
add_side_text(s, 7.05, 1.25, 5.8, 5.5, "组织与检索实拍", [
    "文件夹：新建、进入、重命名、删除",
    "批量：移动或删除所选便签",
    "提醒：到点弹出提醒界面",
    "搜索：列表页搜索，点击系统建议打开",
    "分享、发送到桌面",
], size=14)
add_notes(s, "第二组实拍：文件夹、批量多选、提醒。搜索在功能全景里；现场演示时用关键字点系统建议，会打开对应便签并高亮。")


# ---------- slide 9: quality and tests ----------
s = prs.slides[9]
set_title(s, "质量改进与验收结果")
clear_slide_except_title(s)
add_metric(s, 0.45, 1.12, 2.85, 0.95, "22/22", "JUnit 用例通过", GREEN)
add_metric(s, 3.55, 1.12, 2.85, 0.95, "21", "项用户功能", BLUE)
add_metric(s, 6.65, 1.12, 2.85, 0.95, "21", "条手工验收用例", RED)
add_metric(s, 9.75, 1.12, 2.85, 0.95, "19", "页功能手册", PURPLE)

add_card(s, 0.45, 2.25, 6.0, 3.45, "测试分布", [
    "PhoneNumberMatcher：7",
    "LocalSummarizer：7",
    "MarkdownExporter：8",
    "合计 22 / 22 通过",
    "21 条验收用例见功能手册",
], GREEN, RGBColor(0xF1, 0xF8, 0xF3), size=14, anchor_middle=True)
add_card(s, 6.55, 2.25, 6.0, 3.45, "实机验证", [
    "Android 9 雷电模拟器：安装、启动、功能路径",
    "Android 16 模拟器：构建与运行",
    "Android Studio：Gradle 9.4.1 一键 Run",
    "AI、导出、提醒、批量、通话便签实测",
], BLUE, RGBColor(0xF2, 0xF7, 0xFC), size=14, anchor_middle=True)
tb, tf = body_box(s, 0.45, 5.90, 12.4, 0.55)
tf.clear()
p = tf.paragraphs[0]
r = p.add_run()
r.text = "维护报告 16 页 · 质量分析报告 8 页 · 功能手册 19 页；缺陷修复和新增功能均按真实用户路径验证。"
style_run(r, 12, False, GRAY)
add_notes(s, "质量与验收：22 个单元测试 7+7+8 全部通过，21 项功能有 21 条手工验收用例，功能手册 19 页；模拟器同时验证了 Android 9 和 Android 16。质量分析报告也保留了后续重构建议。")


# ---------- slide 10: local run and demo ----------
s = prs.slides[10]
set_title(s, "本地运行与现场演示")
clear_slide_except_title(s)
s.shapes.add_picture(os.path.join(ASSETS, "studio_run_crop.png"), Inches(0.55), Inches(1.30), width=Inches(6.05))
tb, tf = body_box(s, 0.45, 5.80, 6.3, 0.45)
tf.clear()
p = tf.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "Android Studio：Gradle 同步完成，设备选择雷电模拟器，点击 Run"
style_run(r, 10.5, False, GRAY)
add_side_text(s, 7.0, 1.20, 5.85, 5.7, "从源码到运行", [
    "Android Studio 打开仓库，Gradle 9.4.1 同步",
    "设备：雷电模拟器 Android 9（SHARK KTUS-H0）",
    "Run / Shift+F10 自动安装并启动",
    "APK：build/outputs/apk/debug/xiaomi-notes-debug.apk",
    "8 分钟路线：维护前 0.5' → 贡献 2' → 功能 3' → 测试 1' → 演示 1.5'",
    "现场顺序：新建 → 清单 → 提醒 → AI → 导出",
], size=13.5)
add_notes(s, "最后是本地运行与演示。Android Studio 已经能直接 Run，设备是雷电模拟器 Android 9。8 分钟节奏：维护前缺陷 0.5 分钟，团队贡献 2 分钟，功能展示 3 分钟，质量与测试 1 分钟，最后 1.5 分钟现场演示新建、清单、提醒、AI 摘要和导出。")

# 去掉任何残留的空正文占位符
for slide in prs.slides:
    for shape in list(slide.shapes):
        if shape.is_placeholder and shape.placeholder_format.idx == 1:
            shape._element.getparent().remove(shape._element)

prs.save(OUT)
print("pptx saved:", OUT, "slides:", len(prs.slides))
