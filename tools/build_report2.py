# -*- coding: utf-8 -*-
"""Build the software quality analysis report."""
import sys
sys.path.insert(0, r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\tools")
from docx_common import *  # noqa
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = new_doc("文档模板-开源软件的质量分析报告文档.docx")

title(doc,
      "开源软件质量分析报告",
      "—— 小米便签（MiCode/Notes）代码质量与缺陷分析",
      "撰写人员：张三、李四、王五、赵六        日期：2026 年 12 月")

h(doc, 1, "1  待分析开源软件概述")
para(doc, "分析对象为小米便签社区开源版 MiCode/Notes。软件使用 Java 语言与 Android 原生框架开发，"
          "代码规模为 39 个源文件、7 395 行有效代码、8 601 行（含注释与空行），划分为 data、model、tool、gtask、"
          "ui、widget 六个子系统（九个包）。")
para(doc, "从代码组织看，它是典型的 2013 年前后 Android 应用：使用 ContentProvider + SQLite 存储，使用 Activity + "
          "ActionBar 构建界面，使用 Service + AsyncTask 完成同步，没有引入任何第三方依赖。也正因为年代较早，"
          "它同时具备「结构清晰」与「技术债明显」两个特征，非常适合作为质量分析的样本。")
table(doc,
      ["子系统", "包数", "类数", "有效代码行", "说明"],
      [
          ["data", "1", "4", "662", "数据契约、Provider、SQLiteOpenHelper"],
          ["model", "1", "2", "506", "编辑态模型与持久化门面"],
          ["tool", "1", "6", "825", "批量操作、导出、资源映射"],
          ["gtask", "3", "12", "2 447", "同步引擎、JSON 协议、本地镜像"],
          ["ui", "1", "14", "3 308", "列表、编辑、提醒、设置"],
          ["widget", "1", "3", "145", "桌面小部件"],
      ],
      widths=[2.6, 1.6, 1.6, 3.0, 7.0],
      caption_text="表 1  代码规模分布（维护后统计）")

h(doc, 1, "2  软件质量分析方法及工具")
h(doc, 2, "2.1  分析的软件质量要素")
para(doc, "本次分析覆盖内部质量与外部质量两类要素。内部质量关注编码风格、设计原则、复杂度、重复度与可维护性；"
          "外部质量关注缺陷、崩溃、兼容性与真实运行表现。具体包括：命名与格式一致性、注释完备度、方法长度与圈复杂度、"
          "模块耦合与内聚、异常处理方式、资源泄漏、SQL 安全、以及在新 Android 版本上的兼容性。")

h(doc, 2, "2.2  软件质量分析方法")
para(doc, "采用「人工阅读为主、工具统计为辅、运行验证兜底」的三段式方法：")
bullet(doc, "（1）人工阅读：按包逐个通读 39 个类，记录可疑点，并对每个缺陷写出触发条件与影响范围；")
bullet(doc, "（2）工具统计：用自研脚本按 SonarQube 的规则口径统计方法长度、圈复杂度、TODO、printStackTrace、"
            "硬编码字符串等指标，避免只凭印象下结论；")
bullet(doc, "（3）运行验证：在 Android 16（API 36）模拟器上安装运行，复现「批量删除失效」「通话便签崩溃」"
            "「通知无法弹出」等问题，并在修复后用单元测试与真机路径回归。")

h(doc, 2, "2.3  软件质量分析工具")
para(doc, "SonarQube 是常用的代码质量平台，其 Java 规则集覆盖可靠性（Bug）、安全性（Vulnerability）、"
          "可维护性（Code Smell）、重复率与覆盖率，常用指标包括方法行数、圈复杂度、认知复杂度、重复块比例等。"
          "本次受环境限制未部署 SonarQube 服务端，而是以其规则口径为准，实现了轻量脚本 tools/static_analysis.py，"
          "统计同一组指标；同时用 Android Lint 的检查项（硬编码文本、过期 API、权限、Manifest 合法性）作为补充。")
para(doc, "脚本的统计口径为：方法边界按「方法签名 + 花括号配对」识别；圈复杂度按 if/for/while/case/catch/&&/||/? "
          "的出现次数加一估算；硬编码字符串按长度不小于 6 的字符串字面量统计。虽然不等同于 SonarQube 的精确结果，"
          "但足以支撑横向比较与问题定位。")

page_break(doc)
h(doc, 1, "3  人工分析代码的质量情况")
h(doc, 2, "3.1  代码风格")
para(doc, "整体上，代码遵循了较好的 Java/Android 命名规范：类名使用大驼峰、方法名使用小驼峰、常量全大写，"
          "包名全部小写；缩进统一为 4 个空格；每个文件都保留了 Apache 2.0 版权头；公开类与关键方法大多有 JavaDoc。"
          "这些做法在 2013 年的开源项目中属于中上水平。")
para(doc, "但风格一致性问题也很明显：")
bullet(doc, "注释语言不统一：原有 JavaDoc 为英文，且大量注释只复述方法名（如 “Get the all folder count”），"
            "缺少对约束和副作用的说明；")
bullet(doc, "存在 12 处 TODO/FIXME（如 NotesListActivity 的 onPrepareActionMode、showCreateOrModifyFolderDialog），"
            "部分 TODO 已存在十余年；")
bullet(doc, "异常处理随意：42 处直接调用 printStackTrace()，8 处 catch (Exception) 后仅打印，既不区分可恢复错误，"
            "也不向调用方传递失败信号；")
bullet(doc, "硬编码字符串多达 605 处，部分本应放入 strings.xml；")
bullet(doc, "局部变量命名随意，如 NotesProvider 中的 c、js、tmp、values，降低了可读性。")
snippet(doc,
        "// NotesProvider.query 中的局部变量\n"
        "Cursor c = null;\n"
        "SQLiteDatabase db = mHelper.getReadableDatabase();\n"
        "String id = null;")
para(doc, "结论：代码风格「基本规范但不够一致」，版权与命名做得较好，注释质量、异常处理与资源管理是主要短板。")

h(doc, 2, "3.2  代码设计")
para(doc, "设计上的优点非常突出。第一，分层清晰：ui 只依赖 model 与工具类，model 通过 ContentResolver 访问 data，"
          "gtask 独立完成同步，包之间没有循环依赖。第二，把一致性下沉到数据库：NotesDatabaseHelper 用 10 个触发器"
          "维护文件夹计数、snippet 与级联删除，避免了在 Java 层写大量重复的同步代码。第三，用接口隔离变化："
          "WorkingNote.NoteSettingChangedListener 让 UI 与模型解耦，Node/Task/TaskList 用模板方法统一同步动作的生成。")
para(doc, "设计上的问题同样明显：")
bullet(doc, "存在「上帝类」：GTaskManager 699 行，同时负责登录、拉取、冲突判定、提交与刷新，"
            "syncContent 一个方法就承担了删除、文件夹、便签、剩余节点四类逻辑；")
bullet(doc, "方法过长、嵌套过深：SqlNote.setContent 132 行、圈复杂度约 53，连续 10 个「取字段-比较-写 diff」的"
            "重复分支，明显可以抽成 setIfChanged() 辅助方法；")
bullet(doc, "UI 层直接操作数据：NotesListActivity 在对话框回调里直接拼 ContentValues、直接 update，"
            "绕过了 model 层，导致同一业务存在多条写库路径；")
bullet(doc, "缺少资源封装：Cursor 的关闭依赖每个方法自觉，历史上已出现多处「只在 moveToFirst 成功时 close」的泄漏；")
bullet(doc, "同步模块与 Android 强耦合：GTaskManager 直接持有 Activity 以获取 authtoken，难以单元测试。")
snippet(doc,
        "// SqlNote.setContent 的重复分支（节选）\n"
        "if (mIsCreate || mAlertDate != alertDate) {\n"
        "    mDiffNoteValues.put(NoteColumns.ALERTED_DATE, alertDate);\n"
        "}\n"
        "mAlertDate = alertDate;\n"
        "// 下面又对 bgColorId、createdDate、modifiedDate... 重复同样的 6 行")
para(doc, "结论：模块划分与数据库设计是亮点，但类职责过载、方法粒度过粗、UI 越层访问数据是主要设计债务。")

h(doc, 2, "3.3  编程技能")
para(doc, "代码中体现了若干值得学习的高水平技巧：")
bullet(doc, "用 SQL 触发器实现「数据一致性随写操作自动传播」，比在 Java 层维护计数更可靠；")
bullet(doc, "用 AsyncQueryHandler 异步查询并自动刷新 Cursor，避免主线程 IO；")
bullet(doc, "用 ActionMode + DropdownMenu 实现多选与批量操作，交互完整；")
bullet(doc, "用「√ / □」前缀把清单模式编码进纯文本，使同一套存储格式同时支持两种编辑模式，改动成本极低；")
bullet(doc, "同步模块用 lastModified + local_modified + version 三要素判定冲突方向，思路清晰。")
snippet(doc,
        "// NoteEditActivity：用字符前缀把清单状态编码进正文\n"
        "public static final String TAG_CHECKED = String.valueOf('\\u221A');\n"
        "public static final String TAG_UNCHECKED = String.valueOf('\\u25A1');")
para(doc, "这些技巧说明作者对 Android 框架与 SQLite 都比较熟悉；问题更多来自「工期紧、缺少重构」，而不是能力不足。")

h(doc, 2, "3.4  代码质量问题")
para(doc, "人工阅读共记录 12 个质量问题，其中 5 个已在本维护中修复，其余作为后续建议。详见表 2。")
table(doc,
      ["序号", "位置", "问题", "严重度", "状态"],
      [
          ["1", "DataUtils.getNoteIdByPhoneNumberAndCallDate", "使用 SQLite 不存在的 PHONE_NUMBERS_EQUAL 函数，"
           "且 2 个占位符传 3 个参数，通话便签创建时崩溃", "高", "已修复"],
          ["2", "NotesProvider.delete(URI_NOTE)", "selection 为 null 时拼出 (null) AND _id>0，批量删除静默失效", "高", "已修复"],
          ["3", "NotesProvider.increaseNoteVersion", "selectionArgs 未判空导致 NPE；replaceFirst 替换占位符存在注入风险", "高", "已修复"],
          ["4", "DataUtils.getUserFolderCount / getCallNumberByNoteId", "Cursor 仅在命中结果时关闭，空结果泄漏", "中", "已修复"],
          ["5", "Note.getNewNoteId", "insert 返回 null 时直接 getPathSegments() 导致 NPE", "中", "已修复"],
          ["6", "GTaskASyncTask.showNotification", "使用已删除的 Notification.setLatestEventInfo，Android 6+ 崩溃", "高", "已修复"],
          ["7", "SqlNote.setContent", "132 行、圈复杂度约 53，重复分支多，难以维护", "中", "待重构"],
          ["8", "GTaskManager.syncContent", "103 行，混合四类同步逻辑，异常路径难覆盖", "中", "待重构"],
          ["9", "NoteEditActivity.onClick", "setVisibility(-View.VISIBLE) 依赖 -0==0 的巧合，语义错误", "低", "已修复"],
          ["10", "全局", "42 处 printStackTrace、8 处 catch(Exception) 吞异常", "中", "待改进"],
          ["11", "NotesListActivity", "12 处 TODO 长期未处理，部分分支为空实现", "低", "待改进"],
          ["12", "AndroidManifest.xml", "缺少 exported 声明、targetSdk 过低，Android 12+ 安装/运行受限", "高", "已修复"],
      ],
      widths=[1.0, 4.6, 7.2, 1.6, 1.6],
      caption_text="表 2  人工分析发现的质量问题")

page_break(doc)
h(doc, 1, "4  工具分析代码的质量情况")
h(doc, 2, "4.1  整体指标")
para(doc, "对维护后的 46 个 Java 文件运行自研静态分析脚本，得到整体指标如表 3 所示。"
          "作为参照，SonarQube 默认阈值通常要求方法不超过 30 行、圈复杂度不超过 10，超过即视为 Code Smell。")
table(doc,
      ["指标", "数值", "说明"],
      [
          ["文件数 / 总行数", "46 / 11 367", "含维护新增的 7 个类与 3 个测试类"],
          ["方法总数", "524", "按方法签名 + 花括号配对识别"],
          ["平均方法长度", "13.7 行", "中位数 6 行，整体偏短"],
          ["最长方法", "132 行", "SqlNote.setContent"],
          ["超过 50 行的方法", "19 个", "占 3.6%，集中在 gtask 与 ui"],
          ["平均圈复杂度", "3.22", "整体可控"],
          ["最高圈复杂度", "53", "SqlNote.setContent"],
          ["圈复杂度 > 10 的方法", "26 个", "占 5.0%"],
          ["TODO / FIXME", "12 处", "多为空实现与待补功能"],
          ["printStackTrace", "42 处", "异常处理不规范"],
          ["catch (Exception)", "8 处", "吞异常风险"],
          ["硬编码字符串", "605 处", "应逐步迁入资源文件"],
      ],
      widths=[5.4, 4.2, 6.4],
      caption_text="表 3  静态分析整体指标")

h(doc, 2, "4.2  典型问题")
para(doc, "按方法长度与圈复杂度排序，问题最集中的两个类都是同步模块的核心类，具体如表 4、表 5 所示。")
table(doc,
      ["排名", "类.方法", "行数"],
      [
          ["1", "SqlNote.setContent", "132"],
          ["2", "GTaskManager.syncFolder", "124"],
          ["3", "GTaskManager.syncContent", "103"],
          ["4", "NotesListActivity.showCreateOrModifyFolderDialog", "84"],
          ["5", "NoteEditActivity.initActivityState", "82"],
      ],
      widths=[1.6, 11.4, 2.0],
      caption_text="表 4  最长的 5 个方法")
figure(doc, "fig_metrics.png", "图 1  最长方法与圈复杂度对比", 13.5)
table(doc,
      ["排名", "类.方法", "圈复杂度"],
      [
          ["1", "SqlNote.setContent", "53"],
          ["2", "GTaskManager.syncFolder", "30"],
          ["3", "GTaskManager.syncContent", "21"],
          ["4", "SqlNote.commit", "20"],
          ["5", "DateTimePicker.onValueChange", "18"],
      ],
      widths=[1.6, 11.4, 2.0],
      caption_text="表 5  圈复杂度最高的 5 个方法")

para(doc, "结合代码阅读，可以把工具发现的问题归为四类：")
bullet(doc, "（1）长方法：同步与对话框逻辑把「取数据、判状态、写库、刷新 UI」揉在一个方法里，"
            "建议按职责拆成 3～5 个私有方法，并用参数对象传递中间结果；")
bullet(doc, "（2）重复分支：SqlNote.setContent 的「取字段-比较-写 diff」重复 10 次，"
            "建议抽取 setIfChanged(JSONObject, key, current) 统一处理；")
bullet(doc, "（3）异常吞掉：printStackTrace 与 catch(Exception) 使失败不可观测，"
            "建议统一封装 Logger，并在关键路径向上抛出或返回错误码；")
bullet(doc, "（4）硬编码：字符串、颜色、尺寸散落在 Java 代码中，建议迁移到资源文件，便于国际化与主题化。")

h(doc, 2, "4.3  修复与改进建议")
para(doc, "针对上述问题，建议按优先级推进：")
bullet(doc, "P0（已在本维护完成）：修复会导致崩溃或数据错误的缺陷，补齐 Android 12+ 兼容性；")
bullet(doc, "P1：拆分 SqlNote.setContent 与 GTaskManager 的三个长方法，补充针对同步冲突的单元测试；")
bullet(doc, "P2：统一异常处理与日志，替换 42 处 printStackTrace；为 ContentProvider 增加 SQL 注入防护测试；")
bullet(doc, "P3：清理 12 处 TODO 与 605 处硬编码字符串，补齐 Checkstyle 规则并接入 CI。")

h(doc, 1, "5  结论")
para(doc, "小米便签是一份「设计思路清晰、工程细节粗糙」的代码。它的分层、Provider 契约、触发器一致性与同步状态机"
          "值得学习；但长方法、重复分支、异常吞噬、资源泄漏与旧 API 依赖，说明它长期缺乏重构与自动化测试。"
          "本次维护修复了 6 个会导致崩溃或数据错误的问题，新增了 2 个功能，并用 22 个单元测试覆盖了新增的纯 Java 逻辑；"
          "但 gtask 模块的复杂度与 UI 层的越层访问仍需在后续迭代中持续治理。")

doc.save(os.path.join(DOC, "开源软件质量分析报告.docx"))
print("report2 saved")
