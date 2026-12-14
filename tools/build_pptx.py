# -*- coding: utf-8 -*-
"""Build the presentation from the course template."""
import os
import copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ASSETS = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\assets"
FIG = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\doc\figures"
OUT = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\doc\汇报ppt.pptx"

DARK = RGBColor(0x22, 0x30, 0x3C)
GRAY = RGBColor(0x44, 0x55, 0x66)
RED = RGBColor(0xC0, 0x00, 0x00)
BLUE = RGBColor(0x2E, 0x6D, 0xA4)
GREEN = RGBColor(0x2E, 0x7D, 0x4F)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation(os.path.join(ASSETS, "实践考评-阅读维护开源软件的汇报模板.pptx"))


def delete_slide(index):
    lst = prs.slides._sldIdLst
    slides = list(lst)
    rId = slides[index].get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
    prs.part.drop_rel(rId)
    lst.remove(slides[index])


# keep: 1-7, 10-13, 15  (drop block/statement annotation and one duplicate code slide)
for idx in sorted([7, 8, 13], reverse=True):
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
clear_content(s)
tb, tf = body_box(s, 0.8, 1.35, 11.7, 5.5)
add_bullets(tf, [
    ("精读：data、model、tool、gtask、ui 共 5 个包、39 个类，约 8 601 行代码", 0),
    ("标注：5 个包中的 13 个原有类，新增中文注释 172 行；全仓库注释达 1 504 行", 0),
    ("维护：4 项 —— AI 摘要与标签、Markdown 导出、数据层 5 处缺陷修复、Android 12+ 兼容性迁移", 0),
    ("代码：Java 新增 1 616 行、删除 46 行；新增 7 个类、3 个测试类", 0),
    ("测试：22 个 JUnit 用例全部通过；APK 在 Android 16 模拟器上运行验证", 0),
], size=19, spacing=12)
add_notes(s, "先给出整体数字：读了什么、标了什么、改了什么、怎么验证。")

# ---------- slide 3: overall 2 ----------
s = prs.slides[2]
set_title(s, "实践整体情况（2/2）")
clear_content(s)
tb, tf = body_box(s, 0.8, 1.35, 11.7, 5.7)
add_bullets(tf, [
    ("泛读、标注和维护报告：16 页，含 8 张图（用例图、包图、类图、架构图、运行截图）", 0),
    ("质量分析报告：8 页，含 5 张表、1 张图，覆盖人工分析与工具分析", 0),
    ("团队分工：王陈业（统筹/兼容/缺陷修复）、袁诗文（AI 功能）、龚健（导出与设置）", 0),
    ("版本库：master 保存原始代码，develop 为最终版本，3 个成员分支独立提交后合并", 0),
], size=19, spacing=12)
add_notes(s, "文档与团队分工。强调 master 只放原始代码，develop 才是维护后的版本。")

# ---------- slide 4: use case ----------
s = prs.slides[3]
set_title(s, "小米便签软件的用例图")
for ph in s.placeholders:
    if ph.placeholder_format.idx == 1:
        ph.text = ""
add_picture_fit(s, os.path.join(FIG, "fig_usecase_before.png"), top=1.22, max_h=5.7)
add_notes(s, "九类核心用例：便签管理、清单、外观、提醒、文件夹、搜索、同步、导出、小部件。")

# ---------- slide 5: architecture ----------
s = prs.slides[4]
set_title(s, "小米便签软件的架构图")
for ph in s.placeholders:
    if ph.placeholder_format.idx == 1:
        ph.text = ""
add_picture_fit(s, os.path.join(FIG, "fig_package.png"), top=1.22, max_h=5.6)
add_notes(s, "分层：ui 只做界面，model 管编辑态，data 用 Provider 封装 SQLite，gtask 独立同步，tool 提供工具方法。")

# ---------- slide 6: class annotation ----------
s = prs.slides[5]
set_title(s, "代码标注示例（类标注）")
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
clear_content(s)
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
for ph in s.placeholders:
    if ph.placeholder_format.idx == 1:
        ph.text = ""
add_picture_fit(s, os.path.join(FIG, "fig_usecase_after.png"), top=1.15, max_h=5.8)
add_notes(s, "新增三个用例：AI 摘要与标签、导出 Markdown、AI 参数设置。")

# ---------- slide 10: architecture after ----------
s = prs.slides[9]
set_title(s, "新增功能后的软件架构图")
for ph in s.placeholders:
    if ph.placeholder_format.idx == 1:
        ph.text = ""
add_picture_fit(s, os.path.join(FIG, "fig_arch_after.png"), top=1.2, max_h=5.65)
add_notes(s, "架构没有推翻重来，只在业务层新增 ai 包与 MarkdownExporter，数据层新增两列并做 V5 迁移。")

# ---------- slide 11: new code ----------
s = prs.slides[10]
set_title(s, "新增代码示例（AI 摘要服务）")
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

# ---------- slide 12: demo ----------
s = prs.slides[11]
set_title(s, "运行和演示")
s.shapes.add_picture(os.path.join(ASSETS, "final_list.png"), Inches(0.85), Inches(1.35), Inches(2.75))
s.shapes.add_picture(os.path.join(ASSETS, "final_ai.png"), Inches(4.0), Inches(1.35), Inches(2.75))
tb, tf = body_box(s, 7.2, 1.4, 5.6, 5.2)
add_bullets(tf, [
    ("Android 16（API 36）模拟器安装运行", 0),
    ("列表行展示 AI 标签，编辑页菜单生成摘要", 0),
    ("导出 Markdown 文件可在电脑端打开", 0),
    ("4 项维护全部走通真实用户路径", 0),
    ("22 个单元测试通过，无崩溃", 0),
], size=17, spacing=14)
add_notes(s, "现场演示顺序：新建便签 → AI 摘要 → 保存标签 → 列表查看 → 导出 Markdown。")

# 内容页均使用自绘文本框/图片，删除空的正文占位符，避免编辑视图出现
# “单击此处添加文本”的提示覆盖正文。
for slide in prs.slides:
    for shape in list(slide.shapes):
        if shape.is_placeholder and shape.placeholder_format.idx == 1:
            shape._element.getparent().remove(shape._element)

prs.save(OUT)
print("pptx saved:", OUT, "slides:", len(prs.slides))



