# -*- coding: utf-8 -*-
"""Build the presentation from the course template."""
import os
import copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

ASSETS = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\assets"
FIG = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\doc\figures"
OUT = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\doc\汇报ppt.pptx"

DARK = RGBColor(0x22, 0x30, 0x3C)
GRAY = RGBColor(0x44, 0x55, 0x66)
RED = RGBColor(0xC0, 0x00, 0x00)
BLUE = RGBColor(0x2E, 0x6D, 0xA4)
GREEN = RGBColor(0x2E, 0x7D, 0x4F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

# 以已经定稿的 12 页版本为基础，在新的页面上追加运行实拍页。
# 不要在删页之后再新增页面：python-pptx 会复用被删页的 partname，
# 造成 slide13/slide15 等部件重名。基础页保存在 assets/base12.pptx。
prs = Presentation(os.path.join(ASSETS, "base12.pptx"))


def delete_slide(index):
    lst = prs.slides._sldIdLst
    slides = list(lst)
    rId = slides[index].get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
    prs.part.drop_rel(rId)
    lst.remove(slides[index])


# 基础页已经由模板裁成 12 页，这里不再删除页面。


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
    for i, (text, level) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = level
        p.space_after = Pt(spacing)
        prefix = "• " if level == 0 else "– "
        r = p.add_run()
        r.text = prefix + text
        style_run(r, size if level == 0 else size - 2, level == 0, color)


def add_code(slide, x, y, w, h, lines, size=13):
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0x1E, 0x1E, 0x1E)
    shape.line.color.rgb = RGBColor(0x33, 0x33, 0x33)
    tf = shape.text_frame
    tf.word_wrap = False
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.08)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.clear()
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(0)
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.name = "Consolas"
        r.font.color.rgb = RGBColor(0xD4, 0xD4, 0xD4)


def add_picture_fit(slide, path, top=1.28, max_h=5.55, max_w=11.7):
    from PIL import Image
    with Image.open(path) as im:
        ratio = im.width / im.height
    h = max_h
    w = h * ratio
    if w > max_w:
        w = max_w
        h = w / ratio
    left = (13.33 - w) / 2
    slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(w), Inches(h))


def clear_content(slide):
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == 1:
            ph.text = ""


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def new_content_slide(title_text):
    """Add a content slide using the template's custom layout."""
    s = prs.slides.add_slide(prs.slide_layouts[1])
    set_title(s, title_text)
    for ph in list(s.placeholders):
        if ph.placeholder_format.idx == 1:
            ph._element.getparent().remove(ph._element)
    return s


def add_phone(slide, filename, x, y, width, caption_text):
    """Add a phone screenshot with a small centered caption below it."""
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


def add_side_text(slide, x, y, w, h, heading, bullets, size=14, heading_color=RED):
    tb, tf = body_box(slide, x, y, w, h)
    tf.clear()
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = heading
    style_run(r, 18, True, heading_color)
    for text in bullets:
        p = tf.add_paragraph()
        p.space_before = Pt(7)
        r = p.add_run()
        r.text = "• " + text
        style_run(r, size, False, DARK)


def add_feature_card(slide, x, y, w, h, heading, items, heading_color, fill_color):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = RGBColor(0xC9, 0xD8, 0xE6)
    card.shadow.inherit = False
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.16)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.14)
    tf.margin_bottom = Inches(0.08)
    tf.clear()
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = heading
    style_run(r, 17, True, heading_color)
    for item in items:
        p = tf.add_paragraph()
        p.space_before = Pt(4)
        r = p.add_run()
        r.text = "• " + item
        style_run(r, 13, False, DARK)


def move_slide(old_index, new_index):
    lst = prs.slides._sldIdLst
    slides = list(lst)
    el = slides[old_index]
    lst.remove(el)
    lst.insert(new_index, el)


def clear_slide_except_title(slide):
    for shape in list(slide.shapes):
        if shape.is_placeholder and shape.placeholder_format.idx == 0:
            continue
        shape._element.getparent().remove(shape._element)


# ---------- slide 1: title ----------
s = prs.slides[0]
box = s.shapes[0]
tf = box.text_frame
tf.clear()
p = tf.paragraphs[0]
r = p.add_run()
r.text = "“阅读、分析和维护开源软件”课程实践"
style_run(r, 40, True, RED)
p2 = tf.add_paragraph()
r2 = p2.add_run()
r2.text = "小米便签（MiCode/Notes）阅读、标注与维护"
style_run(r2, 32, True, DARK)
p3 = tf.add_paragraph()
r3 = p3.add_run()
r3.text = "团队成员：王陈业、袁诗文、龚健"
style_run(r3, 22, False, GRAY)
p4 = tf.add_paragraph()
r4 = p4.add_run()
r4.text = "汇报日期：2026 年 12 月"
style_run(r4, 20, False, GRAY)
add_notes(s, "开场：本次实践以小米便签社区开源版为对象，完成泛读、标注、质量分析、4 项维护与单元测试。")

# ---------- slide 2: overall 1 ----------
s = prs.slides[1]
set_title(s, "实践整体情况（1/2）")
clear_slide_except_title(s)
tb, tf = body_box(s, 0.8, 1.35, 11.7, 5.5)
add_bullets(tf, [
    ("精读：data、model、tool、gtask、ui 共 5 个包、39 个类，约 8 601 行代码", 0),
    ("标注：5 个包中的 13 个原有类，新增中文注释 172 行；全仓库注释达 1 504 行", 0),
    ("维护：4 项 —— AI 摘要与标签、Markdown 导出、数据层 5 处缺陷修复、Android 12+ 兼容性迁移", 0),
    ("代码：Java 新增 1 616 行、删除 46 行；新增 7 个类、3 个测试类", 0),
    ("测试：22 个 JUnit 用例全部通过；APK 在 Android 16 与 Android 9 雷电模拟器运行验证", 0),
], size=19, spacing=12)
add_notes(s, "先给出整体数字：读了什么、标了什么、改了什么、怎么验证。")

# ---------- slide 3: overall 2 ----------
s = prs.slides[2]
set_title(s, "实践整体情况（2/2）")
clear_slide_except_title(s)
tb, tf = body_box(s, 0.8, 1.35, 11.7, 5.7)
add_bullets(tf, [
    ("泛读、标注和维护报告：16 页，含 8 张图（用例图、包图、类图、架构图、运行截图）", 0),
    ("质量分析报告：8 页，含 5 张表、1 张图，覆盖人工分析与工具分析", 0),
    ("功能描述与测试手册：19 页，21 项功能、21 条测试用例，可用于逐项验收", 0),
    ("团队分工：王陈业（统筹/兼容/缺陷修复）、袁诗文（AI 功能）、龚健（导出与设置）", 0),
    ("版本库：master 保存原始代码，develop 为最终版本，3 个成员分支独立提交后合并", 0),
], size=18, spacing=9)
add_notes(s, "文档与团队分工。强调 master 只放原始代码，develop 才是维护后的版本。")

# ---------- slide 4: use case ----------
s = prs.slides[3]
set_title(s, "小米便签软件的用例图")
clear_slide_except_title(s)
for ph in s.placeholders:
    if ph.placeholder_format.idx == 1:
        ph.text = ""
add_picture_fit(s, os.path.join(FIG, "fig_usecase_before.png"), top=1.22, max_h=5.7)
add_notes(s, "九类核心用例：便签管理、清单、外观、提醒、文件夹、搜索、同步、导出、小部件。")

# ---------- slide 5: architecture ----------
s = prs.slides[4]
set_title(s, "小米便签软件的架构图")
clear_slide_except_title(s)
for ph in s.placeholders:
    if ph.placeholder_format.idx == 1:
        ph.text = ""
add_picture_fit(s, os.path.join(FIG, "fig_package.png"), top=1.22, max_h=5.6)
add_notes(s, "分层：ui 只做界面，model 管编辑态，data 用 Provider 封装 SQLite，gtask 独立同步，tool 提供工具方法。")

# ---------- slide 6: class annotation ----------
s = prs.slides[5]
set_title(s, "代码标注示例（类标注）")
clear_slide_except_title(s)
add_code(s, 0.7, 1.25, 11.9, 4.3, [
    "/**",
    " * 便签 ContentProvider：把 SQLite 封装成 content://micode_notes/... 形式的 URI 接口。",
    " *",
    " * <p>URI 设计：note、note/#、data、data/#，另外注册 search 与 SearchManager",
    " * 的 suggest 路径，供系统搜索框使用。所有写操作成功后都会 notifyChange，",
    " * 列表页通过 AsyncQueryHandler 自动刷新。</p>",
    " *",
    " * <p>维护要点：删除便签时必须兼容 selection == null，否则原实现会拼出",
    " * (null) AND _id>0 导致批量删除静默失效。</p>",
    " */",
    "public class NotesProvider extends ContentProvider {",
], size=13)
tb, tf = body_box(s, 0.8, 5.75, 11.7, 1.3)
add_bullets(tf, [("类级注释说明职责、协作对象与设计取舍，而不是复述类名", 0)], size=18)

# ---------- slide 7: method annotation ----------
s = prs.slides[6]
set_title(s, "代码标注示例（方法标注）")
clear_slide_except_title(s)
add_code(s, 0.7, 1.25, 11.9, 4.0, [
    "/**",
    " * 为新建便签分配 id。",
    " *",
    " * 原实现直接 uri.getPathSegments()，当 Provider 插入失败返回 null 时会 NPE；",
    " * 这里补充了 null 与空 path 的判断，失败时返回 0 由上层决定是否中止保存。",
    " *",
    " * @return 新建便签的 id；插入失败返回 0",
    " */",
    "public static synchronized long getNewNoteId(Context context, long folderId) {",
    "    Uri uri = context.getContentResolver().insert(Notes.CONTENT_NOTE_URI, values);",
    "    if (uri == null) { ... return 0; }",
], size=13)
tb, tf = body_box(s, 0.8, 5.5, 11.7, 1.4)
add_bullets(tf, [("方法注释回答「做什么、为什么、有什么约束」，并标注返回值语义", 0)], size=18)

# ---------- slide 8: quality ----------
s = prs.slides[7]
set_title(s, "小米便签软件的质量分析")
clear_slide_except_title(s)
tb, tf = body_box(s, 0.55, 1.3, 5.9, 5.6)
tf.clear()
p = tf.paragraphs[0]
r = p.add_run(); r.text = "质量好在哪里"; style_run(r, 22, True, GREEN)
for text in [
    "分层清晰，包之间无循环依赖",
    "把一致性下沉到 10 个 SQL 触发器",
    "AsyncQueryHandler 异步查询，避免主线程 IO",
    "用 √ / □ 前缀让同一份文本支持两种编辑模式",
    "同步冲突判定思路清晰（lastModified + version）",
]:
    p = tf.add_paragraph(); p.space_before = Pt(8)
    r = p.add_run(); r.text = "✓ " + text; style_run(r, 17, False, DARK)

tb, tf = body_box(s, 6.75, 1.3, 6.0, 5.6)
tf.clear()
p = tf.paragraphs[0]
r = p.add_run(); r.text = "存在哪些质量问题"; style_run(r, 22, True, RED)
for text in [
    "SqlNote.setContent 132 行、圈复杂度约 53",
    "19 个方法超过 50 行，26 个方法复杂度 >10",
    "12 处 TODO、42 处 printStackTrace、8 处吞异常",
    "605 处硬编码字符串",
    "通话便签查询依赖不存在的 SQL 函数，必崩",
]:
    p = tf.add_paragraph(); p.space_before = Pt(8)
    r = p.add_run(); r.text = "! " + text; style_run(r, 17, False, DARK)
add_notes(s, "质量分析结论：设计思路好，工程细节粗糙，长方法与异常处理是主要债务。")

# ---------- slide 9: use case after ----------
s = prs.slides[8]
set_title(s, "新增功能后的用例图")
clear_slide_except_title(s)
for ph in s.placeholders:
    if ph.placeholder_format.idx == 1:
        ph.text = ""
add_picture_fit(s, os.path.join(FIG, "fig_usecase_after.png"), top=1.15, max_h=5.8)
add_notes(s, "新增三个用例：AI 摘要与标签、导出 Markdown、AI 参数设置。")

# ---------- slide 10: architecture after ----------
s = prs.slides[9]
set_title(s, "新增功能后的软件架构图")
clear_slide_except_title(s)
for ph in s.placeholders:
    if ph.placeholder_format.idx == 1:
        ph.text = ""
add_picture_fit(s, os.path.join(FIG, "fig_arch_after.png"), top=1.2, max_h=5.65)
add_notes(s, "架构没有推翻重来，只在业务层新增 ai 包与 MarkdownExporter，数据层新增两列并做 V5 迁移。")

# ---------- slide 11: new code ----------
s = prs.slides[10]
set_title(s, "新增代码示例（AI 摘要服务）")
clear_slide_except_title(s)
add_code(s, 0.55, 1.22, 7.6, 4.9, [
    "public final class NoteAiService {",
    "  public static void summarize(final Context ctx,",
    "      final String text, final Callback cb) {",
    "    if (!AiConfig.isRemoteEnabled(ctx)) {",
    "      cb.onResult(LocalSummarizer.summarize(text));",
    "      return;",
    "    }",
    "    EXECUTOR.execute(new Runnable() {",
    "      public void run() {",
    "        AiResult result;",
    "        try {",
    "          result = new AiClient(endpoint, key,",
    "              model).summarize(text);",
    "        } catch (Exception e) {",
    "          // 断网 / 超时 / 格式错误统一降级",
    "          result = LocalSummarizer.summarize(text);",
    "        }",
    "        final AiResult r = result;",
    "        MAIN_HANDLER.post(new Runnable() {",
    "          public void run() { cb.onResult(r); }",
    "        });",
    "      }",
    "    });",
    "  }",
    "}",
], size=11)
tb, tf = body_box(s, 8.35, 1.3, 4.5, 5.4)
add_bullets(tf, [
    ("新增 ai 包 5 个类，职责单一", 0),
    ("远程失败自动降级到本地摘要", 0),
    ("纯 Java 逻辑可直接做单元测试", 0),
    ("结果写入数据库 V5 新增的 ai_summary、ai_tags 列", 0),
], size=16, spacing=12)

# ---------- slide 12: feature overview ----------
s = new_content_slide("功能全景：21 项功能一页看清")
add_feature_card(s, 0.45, 1.30, 2.95, 4.85, "便签基础  7 项", [
    "列表与打开", "新建便签", "编辑与自动保存", "背景颜色", "文字大小", "清单模式", "删除便签",
], BLUE, RGBColor(0xF2, 0xF7, 0xFC))
add_feature_card(s, 3.58, 1.30, 2.95, 4.85, "组织与检索  6 项", [
    "文件夹管理", "批量删除 / 移动", "搜索", "定时提醒", "分享", "发送到桌面",
], GREEN, RGBColor(0xF1, 0xF8, 0xF3))
add_feature_card(s, 6.71, 1.30, 2.95, 4.85, "导出与 AI  4 项", [
    "导出文本", "Markdown 导出（新增）", "AI 摘要与标签（新增）", "AI 参数设置（新增）",
], RED, RGBColor(0xFF, 0xF7, 0xE8))
add_feature_card(s, 9.84, 1.30, 2.95, 4.85, "系统集成  4 项", [
    "通话便签", "桌面小部件", "设置", "Google Tasks 同步",
], RGBColor(0x6B, 0x4F, 0x9A), RGBColor(0xFA, 0xF4, 0xFB))

tb, tf = body_box(s, 0.45, 6.38, 12.4, 0.5)
tf.clear()
p = tf.paragraphs[0]
r = p.add_run()
r.text = "AI 与 Markdown 为本次新增；其余为原功能回归。21 项功能的操作步骤与 21 条测试用例见 19 页《功能描述与测试手册》。"
style_run(r, 12, False, GRAY)
add_notes(s, "功能全景：基础 7、组织/检索 6、导出/AI 4、系统集成 4，共 21 项。新增的是 AI 摘要与标签、AI 参数设置和 Markdown 导出。")

# ---------- slide 13: screenshots 1 ----------
s = new_content_slide("运行实拍 1：便签基础能力")
add_phone(s, "func_list2.png", 0.42, 1.30, 2.05, "列表页：文件夹与便签")
add_phone(s, "func_editor.png", 2.57, 1.30, 2.05, "编辑页：返回自动保存")
add_phone(s, "func_checklist2.png", 4.72, 1.30, 2.05, "清单模式：√ / □ 勾选")
add_side_text(s, 7.05, 1.25, 5.8, 5.6, "基础功能 · F01–F07", [
    "写便签 / 菜单新建，返回自动保存，空便签不落库",
    "五色背景：点击编辑页右上角色块",
    "四档字号：菜单“文字大小”切换小 / 正常 / 大 / 超大",
    "清单模式：每行复选框，勾选后保存 √ / □",
    "删除、分享、发送到桌面都在编辑页菜单",
], size=14)
add_notes(s, "基础操作走查：列表 → 编辑 → 清单。背景色和字号在编辑页右上角/菜单里，全部来自 Android 9 雷电模拟器实际运行。")

# ---------- slide 14: screenshots 2 ----------
s = new_content_slide("运行实拍 2：文件夹、批量与提醒")
add_phone(s, "func_folder_list.png", 0.42, 1.30, 2.05, "文件夹：新建并显示便签数")
add_phone(s, "func_batch2.png", 2.57, 1.30, 2.05, "批量：长按进入多选")
add_phone(s, "func_remind.png", 4.72, 1.30, 2.05, "提醒：选择日期与时间")
add_side_text(s, 7.05, 1.25, 5.8, 5.6, "组织与提醒 · F08–F13", [
    "文件夹：新建、进入、重命名、删除；长按出现上下文菜单",
    "批量：标题显示“选中了 N 项”，可移动或删除",
    "提醒：菜单“提醒我”，到点弹出提醒界面",
    "搜索：列表页菜单“搜索”，点系统建议打开并高亮",
    "分享：调用系统分享面板；发送到桌面：向桌面发快捷方式",
], size=14)
add_notes(s, "文件夹、批量、提醒三个高频操作。文件夹和批量都通过长按进入；提醒在编辑页菜单，选择器是原生日期时间滚轮。")

# ---------- slide 15: screenshots 3 ----------
s = new_content_slide("运行实拍 3：AI 摘要、标签与导出")
add_phone(s, "func_ai.png", 0.42, 1.30, 2.05, "AI 结果框：摘要、标签与来源")
add_phone(s, "func_ai_list.png", 2.57, 1.30, 2.05, "保存后列表显示 # 标签")
add_phone(s, "func_export_md.png", 4.72, 1.30, 2.05, "Markdown 导出：系统文件选择器")
add_side_text(s, 7.05, 1.25, 5.8, 5.6, "AI 与导出 · F15–F18", [
    "AI 摘要：未配置 Key 用本地摘要，远程失败自动降级",
    "Save to note：写入 ai_summary / ai_tags，列表显示标签",
    "AI settings：Endpoint、API Key、Model 可配置",
    "Export Markdown：保存 .md，不要求存储权限",
    "导出文本：全部便签写到 notes_YYYYMMDD.txt",
], size=14)
add_notes(s, "AI 演示：显示本地摘要来源和标签；保存后列表出现“# 便签 miui 你的”。Markdown 导出通过系统文件选择器保存到 Download。")

# ---------- slide 16: screenshots 4 ----------
s = new_content_slide("运行实拍 4：搜索、设置与系统集成")
add_phone(s, "search.png", 0.42, 1.30, 2.05, "搜索：系统建议")
add_phone(s, "func_ai_settings.png", 2.57, 1.30, 2.05, "AI 参数：Endpoint / Key / Model")
add_phone(s, "func_settings.png", 4.72, 1.30, 2.05, "设置：随机背景色 / 同步账号")
add_side_text(s, 7.05, 1.25, 5.8, 5.6, "搜索、设置与系统集成", [
    "搜索：MIUI / 关键字，点击系统建议打开便签",
    "设置：新建便签背景色随机；同步账号入口",
    "AI 参数设置：默认 DeepSeek 兼容接口",
    "通话便签：拨号入口或 adb intent，单独文件夹",
    "桌面小部件：2×2 / 4×4；同步：Google Tasks（条件性）",
], size=14)
add_notes(s, "搜索、AI 设置和设置页实拍。通话便签、小部件和 Google Tasks 同步依赖系统能力，在手册中标为条件性/可选测试。")

# 把原来的“运行和演示”页移到新增实拍页之后
move_slide(11, len(prs.slides) - 1)

# ---------- final slide: local run ----------
s = prs.slides[-1]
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

add_side_text(s, 7.0, 1.20, 5.85, 5.85, "从源码到运行", [
    "Android Studio 打开仓库，Gradle 9.4.1 自动同步",
    "设备：雷电模拟器 Android 9（SHARK KTUS-H0）",
    "点击 Run 或 Shift+F10，自动安装并启动",
    "APK：build/outputs/apk/debug/xiaomi-notes-debug.apk",
    "验收：21 项功能、21 条测试用例、22 个 JUnit 用例",
    "演示路线：新建 → 清单 → 提醒 → AI → 导出",
], size=14)
add_notes(s, "现场从 Android Studio 点 Run，雷电模拟器启动应用；随后按功能手册演示 21 项功能中的核心路径。")

# 内容页均使用自绘文本框/图片，删除空的正文占位符，避免编辑视图出现
# “单击此处添加文本”的提示覆盖正文。
for slide in prs.slides:
    for shape in list(slide.shapes):
        if shape.is_placeholder and shape.placeholder_format.idx == 1:
            shape._element.getparent().remove(shape._element)

prs.save(OUT)
print("pptx saved:", OUT, "slides:", len(prs.slides))



