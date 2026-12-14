# -*- coding: utf-8 -*-
"""Fill the team self-evaluation workbook."""
import os
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font

ASSETS = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\assets"
OUT = r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\doc\团队自评报告.xlsx"

wb = load_workbook(os.path.join(ASSETS, "实践考评-阅读维护开源软件的团队自评报告模板.xlsx"))
ws = wb["Sheet1"]

ws["A2"] = "项目团队成员：陈陈业、袁诗文、龚建"

values = {
    "B4": "data、model、tool、gtask、ui 共 5 个包，39 个类，约 8 600 行代码",
    "B5": "8 601 行（其中有效代码 7 395 行）",
    "B6": "data、model、tool、gtask、ui 5 个包中的 13 个类：Notes、NotesDatabaseHelper、NotesProvider、"
          "Note、WorkingNote、DataUtils、SqlNote、GTaskManager、GTaskASyncTask、NoteEditActivity、"
          "NotesListActivity、NoteItemData、NotesListItem",
    "B7": "172 行（全仓库注释合计 1 504 行）",
    "B8": "新增：AI 智能摘要与标签（接入大模型并支持离线降级）、便签导出 Markdown；"
          "修复：通话便签查询崩溃、批量删除失效、版本号更新空指针/SQL 注入、游标泄漏、新建便签 NPE；"
          "兼容：Android 12+ 组件导出声明、通知 API 迁移、Apache HttpClient 依赖处理",
    "B9": "1 616 行（Java，含新增 7 个类、3 个测试类）",
    "B10": "16 页",
    "B11": "8 张（用例图、包图、类图、架构图 2 张、运行截图 3 张）",
    "B12": "8 页",
    "B13": "1 张（最长方法与圈复杂度对比图）",
    "B15": "陈陈业：1.10；袁诗文：1.00；龚建：0.90。说明：贡献度按代码量、文档撰写与答辩分工综合评定，"
           "平均值为 1.0；陈陈业任组长，负责统筹、版本库、构建、Android 12+ 兼容性迁移与数据层缺陷修复；"
           "袁诗文负责 AI 智能摘要与标签的算法、接口、数据库迁移与单元测试；龚建负责 Markdown 导出、"
           "AI 设置入口、列表页集成与质量分析数据整理。",
}

for cell, text in values.items():
    ws[cell] = text
    ws[cell].alignment = Alignment(wrap_text=True, vertical="center")

for row in ws.iter_rows(min_row=4, max_row=15, min_col=2, max_col=2):
    for cell in row:
        cell.font = Font(name="宋体", size=10)

wb.save(OUT)
print("xlsx saved", OUT)


