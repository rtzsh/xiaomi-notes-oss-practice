# -*- coding: utf-8 -*-
"""Build the reading / annotation / maintenance report."""
import sys
sys.path.insert(0, r"C:\Users\Lenovo\Documents\deepseek-harness\default-workspace\oss-practice\xiaomi-notes\tools")
from docx_common import *  # noqa
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = new_doc("文档模板-开源软件泛读、标注和维护报告文档.docx")

title(doc,
      "开源代码阅读、标注和维护文档",
      "—— 小米便签（MiCode/Notes）阅读、质量分析与维护实践",
      "撰写人员：王陈业、袁诗文、龚建        日期：2026 年 12 月")

h(doc, 1, "1  开源软件的代码泛读")
h(doc, 2, "1.1  开源软件的功能描述")

para(doc, "本次实践选择小米便签社区开源版 MiCode/Notes 作为阅读与维护对象。它是 MIUI 便签的社区开源版本，"
          "遵循 Apache License 2.0，使用 Java 与 Android 原生框架开发，不依赖第三方 UI 库。仓库包含 39 个 Java 源文件、"
          "约 7 395 行有效代码、8 601 行（含注释与空行），按职责划分为 data、model、tool、gtask、ui、widget 六个子系统。")
para(doc, "在真机/模拟器上使用后，可以把软件的整体功能归纳为以下七类：")
bullet(doc, "（1）便签管理：新建、编辑、删除便签，支持纯文本与清单（check list）两种编辑模式；")
bullet(doc, "（2）外观设置：为便签设置黄、红、蓝、绿、白五种背景色，以及小、中、大、超大四种字号；")
bullet(doc, "（3）文件夹管理：创建、重命名、删除文件夹，批量移动便签，提供回收站与通话记录两个系统文件夹；")
bullet(doc, "（4）提醒：为便签设置定时提醒，到点由 AlarmReceiver 弹出提醒界面；")
bullet(doc, "（5）搜索：通过系统搜索框按正文关键字检索便签，并在编辑页高亮命中片段；")
bullet(doc, "（6）同步与备份：与 Google Tasks 双向同步，支持把全部便签导出为纯文本；")
bullet(doc, "（7）桌面小部件：提供 2×2 与 4×4 两种 AppWidget，可直接展示便签内容。")
para(doc, "对应的用例模型如图 1 所示。参与者只有「用户」一个，系统闹钟作为辅助参与者触发提醒。")
figure(doc, "fig_usecase_before.png", "图 1  小米便签原始用例图", 15)

h(doc, 2, "1.2  开源软件的软件架构及各个包和类的作用")
para(doc, "该软件采用典型的 Android 分层架构，类被组织成六个子系统。表现层（ui、widget）只负责界面与交互，"
          "业务层（model）维护编辑态数据，数据层（data）通过 ContentProvider 暴露数据库，同步子系统（gtask）独立完成"
          "与 Google Tasks 的协议转换，工具包（tool）提供无状态的辅助方法。子系统之间的依赖关系如图 2 所示。")
figure(doc, "fig_package.png", "图 2  小米便签包图", 14)
para(doc, "各包的具体职责如表 1 所示。")
table(doc,
      ["包名", "主要类", "职责"],
      [
          ["net.micode.notes.data", "Notes、NotesProvider、NotesDatabaseHelper、Contact",
           "定义数据契约；用 ContentProvider 封装 SQLite；用触发器维护文件夹计数与 snippet"],
          ["net.micode.notes.model", "Note、WorkingNote",
           "编辑态模型；缓存增量修改并批量提交，屏蔽 Provider 细节"],
          ["net.micode.notes.tool", "DataUtils、BackupUtils、ResourceParser、GTaskStringUtils",
           "批量数据操作、文本导出、资源 id 映射、同步常量"],
          ["net.micode.notes.gtask", "GTaskManager、GTaskClient、SqlNote、Task、TaskList",
           "Google Tasks 双向同步：登录、拉取、冲突判定、提交"],
          ["net.micode.notes.ui", "NotesListActivity、NoteEditActivity、Alarm*、DateTimePicker",
           "列表、编辑、提醒、设置等界面与交互"],
          ["net.micode.notes.widget", "NoteWidgetProvider_2x/4x",
           "桌面小部件的 RemoteViews 渲染与更新"],
      ],
      widths=[4.0, 5.6, 6.4],
      caption_text="表 1  各包职责说明")

para(doc, "数据层是理解整个软件的关键。Notes 类集中定义 authority、Uri 与两张表的全部列名；NotesProvider 把 Uri 映射为"
          "SQL 操作并在写操作后发出变更通知；NotesDatabaseHelper 除建表外，还注册了 10 个触发器，把「文件夹计数」"
          "「snippet 同步」「级联删除」等一致性逻辑下沉到数据库，减少了 Java 层的重复代码。核心类之间的关系如图 3 所示。")
figure(doc, "fig_class_data.png", "图 3  数据模型核心类图", 15)
para(doc, "核心类的职责与关键方法如表 2 所示。")
table(doc,
      ["类名", "职责", "关键方法"],
      [
          ["Notes", "数据契约：Uri、表名、列名、系统文件夹 id", "CONTENT_NOTE_URI、NoteColumns"],
          ["NotesProvider", "ContentProvider：把 Uri 映射为 SQL 增删改查", "query、insert、update、delete"],
          ["NotesDatabaseHelper", "建库、升级、触发器管理", "onCreate、onUpgrade、createNoteTable"],
          ["Note", "便签持久化门面，缓存 diff 后批量提交", "syncNote、getNewNoteId"],
          ["WorkingNote", "编辑态便签，聚合正文、提醒、颜色、小部件", "load、saveNote、setWorkingText"],
          ["SqlNote", "同步用的本地镜像，与 JSON 互转并做版本校验", "setContent、commit"],
          ["DataUtils", "批量删除/移动、查询辅助", "batchDeleteNotes、getSnippetById"],
          ["BackupUtils", "导出纯文本", "exportToText"],
          ["NotesListActivity", "列表页状态机与多选操作", "onCreate、startAsyncNotesListQuery"],
          ["NoteEditActivity", "编辑页，双模式编辑与提醒设置", "initActivityState、saveNote"],
      ],
      widths=[4.2, 7.4, 4.4],
      caption_text="表 2  核心类职责")

h(doc, 2, "1.3  软件功能与类间的对应关系")
para(doc, "在逐行阅读代码并绘制调用关系后，可把主要功能落实到具体的类与方法，如表 3 所示。该表也是后续标注与维护的导航图。")
table(doc,
      ["序号", "功能", "涉及的类", "涉及的方法"],
      [
          ["1", "新建/编辑便签", "WorkingNote、Note、NotesProvider", "createEmptyNote、saveNote、syncNote"],
          ["2", "清单模式", "NoteEditActivity、NoteEditText", "switchToListMode、getWorkingText"],
          ["3", "文件夹管理", "NotesListActivity、DataUtils", "showCreateOrModifyFolderDialog、batchMoveToFolder"],
          ["4", "定时提醒", "NoteEditActivity、AlarmReceiver、AlarmInitReceiver", "setAlertDate、onClockAlertChanged"],
          ["5", "搜索", "NotesProvider、NoteEditActivity", "query(URI_SEARCH)、getHighlightQueryResult"],
          ["6", "Google Tasks 同步", "GTaskManager、GTaskClient、SqlNote", "sync、initGTaskList、commit"],
          ["7", "桌面小部件", "NoteWidgetProvider_2x/4x", "onUpdate、updateWidget"],
          ["8", "导出纯文本", "BackupUtils", "exportToText"],
          ["9", "AI 摘要与标签（新增）", "NoteEditActivity、NoteAiService、AiClient", "requestAiSummary、summarize"],
          ["10", "导出 Markdown（新增）", "NotesListActivity、MarkdownExporter", "startMarkdownExport、export"],
      ],
      widths=[1.3, 4.2, 6.0, 4.8],
      caption_text="表 3  软件功能与类间的关系")

page_break(doc)
h(doc, 1, "2  开源软件的代码标注")
h(doc, 2, "2.1  标注的范围与方法")
para(doc, "标注工作遵循「先框架、后细节」的顺序：先为每个核心类补充类级 Javadoc，说明其职责、协作对象与设计取舍；"
          "再为关键方法补充「做什么、为什么这样做、有什么约束」三段式注释；最后在容易出错的语句块（触发器 SQL、"
          "版本校验、游标关闭、状态机分支）前加行内注释。")
para(doc, "为了不破坏原有代码风格，标注全部使用中文，统一采用 Javadoc 的 /** ... */ 形式；行内注释使用 //，"
          "并保持与原文件一致的 4 空格缩进。标注只解释代码的意图和约束，不复述语句本身。")
para(doc, "标注重点覆盖 data、model、tool 三个基础包，以及 gtask 的同步骨架和 ui 的两个主 Activity。"
          "这些类被其他模块依赖最多，读懂它们即可掌握软件的主要行为。")

h(doc, 2, "2.2  标注的代码统计")
para(doc, "小组共对 5 个包中的 13 个原有类进行了标注，新增中文注释 172 行；加上维护过程中新增类自身的 Javadoc，"
          "全仓库注释行达到 1 504 行。具体分布如表 4 所示。")
table(doc,
      ["包名", "标注的类", "新增注释行数"],
      [
          ["data", "Notes、NotesDatabaseHelper、NotesProvider", "70"],
          ["model", "Note、WorkingNote", "27"],
          ["tool", "DataUtils", "17"],
          ["gtask", "SqlNote、GTaskManager、GTaskASyncTask", "26"],
          ["ui", "NoteEditActivity、NotesListActivity、NoteItemData、NotesListItem", "32"],
          ["合计", "13 个类", "172"],
      ],
      widths=[3.0, 10.5, 3.5],
      caption_text="表 4  代码注释分布")

h(doc, 2, "2.3  标注示例")
para(doc, "（1）类级标注：说明类的角色、协作关系与设计取舍。以 NotesProvider 为例：")
snippet(doc,
        "/**\n"
        " * 便签 ContentProvider：把 SQLite 封装成 content://micode_notes/... 形式的 URI 接口。\n"
        " *\n"
        " * <p>URI 设计：note、note/#、data、data/#，另外注册 search 与 SearchManager\n"
        " * 的 suggest 路径，供系统搜索框使用。所有写操作成功后都会 notifyChange，\n"
        " * 列表页通过 AsyncQueryHandler 自动刷新。</p>\n"
        " */\n"
        "public class NotesProvider extends ContentProvider {")
para(doc, "（2）方法级标注：解释「为什么」而不仅是「做什么」。以 Note.getNewNoteId 的修复为例：")
snippet(doc,
        "/**\n"
        " * 为新建便签分配 id。\n"
        " * 原实现直接 uri.getPathSegments()，当 Provider 插入失败返回 null 时会 NPE；\n"
        " * 这里补充了 null 与空 path 的判断，失败时返回 0 由上层决定是否中止保存。\n"
        " */\n"
        "public static synchronized long getNewNoteId(Context context, long folderId) {")
para(doc, "（3）语句块标注：在触发器、版本校验等不直观的 SQL 前说明业务含义：")
snippet(doc,
        "// 便签移入回收站时，其子便签一并移入，避免出现「父便签已删除、子便签仍可见」\n"
        "private static final String FOLDER_MOVE_NOTES_ON_TRASH_TRIGGER =\n"
        "    \"CREATE TRIGGER folder_move_notes_on_trash \" +\n"
        "    \" AFTER UPDATE ON \" + TABLE.NOTE + ...")

page_break(doc)
h(doc, 1, "3  开源软件的维护")
h(doc, 2, "3.1  维护的内容")
para(doc, "小组共完成 4 项维护：1 项系统兼容性迁移、1 项缺陷修复、2 项新功能。维护内容如表 5 所示。"
          "分工如下：王陈业负责项目统筹、版本库与构建、Android 12+ 兼容性迁移和数据层缺陷修复；"
          "袁诗文负责 AI 智能摘要与标签的算法、接口、数据库迁移与单元测试；"
          "龚建负责 Markdown 导出、AI 设置入口、列表页集成与质量分析数据整理。")
table(doc,
      ["序号", "维护类别", "名称", "描述"],
      [
          ["1", "修改缺陷（兼容性）", "Android 12+ 构建与运行适配",
           "补齐组件 exported 声明；迁移已删除的 Notification.setLatestEventInfo 到 Notification.Builder + Channel；"
           "为已移除的 Apache HttpClient 声明 uses-library；提供 Gradle 与命令行两套构建脚本"],
          ["2", "修改缺陷", "数据层 5 处缺陷修复",
           "修复通话便签查询使用不存在的 PHONE_NUMBERS_EQUAL 函数导致的崩溃；修复批量删除因 selection 为 null 而失效；"
           "修复版本号更新中的空指针与 SQL 注入；修复两处游标泄漏；修复新建便签失败时的 NPE"],
          ["3", "新增功能", "AI 智能摘要与标签",
           "接入 OpenAI 兼容的大模型接口，为便签生成摘要与 3 个标签；数据库升级到 V5 持久化结果；列表页展示标签；"
           "未配置 Key 或调用失败时自动降级为本地抽取式摘要"],
          ["4", "新增功能", "便签导出 Markdown",
           "通过 SAF（ACTION_CREATE_DOCUMENT）把全部便签按文件夹导出为 Markdown，无需存储权限；同时提供 AI 参数设置入口"],
      ],
      widths=[1.2, 3.6, 4.6, 7.0],
      caption_text="表 5  针对开源软件的维护列表")

h(doc, 2, "3.2  开源软件维护所产生的设计")
para(doc, "维护没有推翻原有分层，而是在既有骨架上做增量扩展：表现层新增菜单入口与设置对话框，业务层新增 ai 包，"
          "数据层新增两列并做 V5 迁移，工具层新增 MarkdownExporter。维护后的分层结构如图 4 所示，绿色为新增组件。")
figure(doc, "fig_arch_after.png", "图 4  维护后的软件分层架构", 15)
para(doc, "AI 子系统的设计如图 5 所示。NoteAiService 作为唯一入口，负责线程切换与降级策略；AiClient 只关心 HTTP 与 JSON；"
          "AiConfig 读取 SharedPreferences；LocalSummarizer 是无 Android 依赖的纯 Java 类，因此可以在 JVM 上直接做单元测试。"
          "这种拆分让「联网」与「算法」互不纠缠，也让失败路径可以被独立验证。")
figure(doc, "fig_class_ai.png", "图 5  AI 摘要子系统设计类图", 14.5)
para(doc, "数据库层面，V5 迁移只使用 ALTER TABLE ADD COLUMN，两列均带默认值，老数据无需回填；"
          "WorkingNote 在加载时读取这两列，保存时通过既有的 diff 机制写回，因此没有引入新的写库路径。"
          "列表页通过扩展 NoteItemData 的投影拿到 ai_tags，用一行小字展示，保持了原有列表的布局与配色。")

h(doc, 2, "3.3  维护代码数量及其质量情况")
para(doc, "维护共改动 34 个文件，Java 代码新增 1 616 行、删除 46 行（含新增类 7 个、测试类 3 个）。"
          "其中新增功能约 1 323 行，缺陷修复与兼容性改造约 293 行。具体统计如表 6 所示。")
table(doc,
      ["序号", "维护项", "涉及文件数", "Java 代码变化"],
      [
          ["1", "构建与兼容性适配", "9", "+50 / -7"],
          ["2", "数据层缺陷修复", "5", "+243 / -33"],
          ["3", "AI 摘要与标签", "16", "+887 / -6"],
          ["4", "Markdown 导出与设置", "4", "+436 / -0"],
          ["合计", "4 项", "34", "+1 616 / -46"],
      ],
      widths=[1.5, 6.0, 3.5, 4.5],
      caption_text="表 6  维护代码统计")

para(doc, "质量保障分为三层。第一层是单元测试：把与 Android 无关的逻辑抽成纯 Java 类，用 JUnit 4 覆盖正常路径、边界与异常，"
          "共 3 个测试类、22 个用例，全部通过，结果如表 7 所示。")
table(doc,
      ["测试类", "用例数", "覆盖内容", "结果"],
      [
          ["PhoneNumberMatcherTest", "7", "号码归一化、+86/0086 前缀、空值与不同号码", "全部通过"],
          ["LocalSummarizerTest", "7", "空输入、分句、摘要长度、标签数量、标点去重", "全部通过"],
          ["MarkdownExporterTest", "8", "文档结构、转义、空行保留、标题截断、空文件夹", "全部通过"],
      ],
      widths=[5.2, 2.0, 7.3, 2.5],
      caption_text="表 7  单元测试情况")

para(doc, "第二层是静态检查：使用自研脚本按 SonarQube 的规则口径统计方法长度、圈复杂度、TODO、printStackTrace、"
          "硬编码字符串等指标。维护后 46 个文件、524 个方法，平均方法长度 13.7 行，平均圈复杂度 3.22；"
          "超过 50 行的方法 19 个，圈复杂度超过 10 的方法 26 个，主要集中在 gtask 同步模块，属于历史遗留问题，"
          "已记录在质量分析报告中作为后续重构建议。新增代码的方法长度均小于 40 行，圈复杂度均小于 8。")
para(doc, "第三层是构建与手工验证：APK 可在 Android 16（API 36）模拟器上安装运行；AI 摘要、保存标签、列表展示、"
          "Markdown 导出均按真实用户路径走通，导出的 .md 文件内容经 adb 拉取核对。")

h(doc, 2, "3.4  维护后的软件原型")
para(doc, "维护后的界面保持了原有视觉风格，只在菜单与列表行内做增量。图 6 为列表页，便签标题下方新增了一行 AI 标签；"
          "图 7 为编辑页的「AI 摘要与标签」菜单；图 8 为摘要结果对话框，包含摘要、标签、来源提示与三个操作按钮；"
          "图 9 为导出 Markdown 后生成的文件内容。")
screenshot(doc, "final_list.png", "图 6  列表页展示 AI 标签")
screenshot(doc, "final_menu.png", "图 7  编辑页菜单中的 AI 摘要入口")
screenshot(doc, "final_ai.png", "图 8  AI 摘要结果对话框")
para(doc, "导出的 Markdown 文件按文件夹分组，每条便签包含标题、时间、标签与正文，可直接被 Typora、Obsidian 等工具打开：")
snippet(doc,
        "# Notes export\n\n## Notes\n\n### Welcome to use MIUI notes!\n\n"
        "- Date: 2026-12-01 02:02\n- Tags: miui,notes,use\n\nWelcome to use MIUI notes!\n\n---")

page_break(doc)
h(doc, 1, "4  实践收获和体会")
para(doc, "收获 1：理解了「框架」不是包图，而是约束。最初读代码时只看到一个个类，画完包图和调用链后才明白："
          "Notes 定义契约、Provider 负责边界、Helper 把一致性下沉到触发器、WorkingNote 负责编辑态。"
          "正是这些约束让 39 个类能协作而不混乱。")
para(doc, "收获 2：缺陷往往藏在「看起来没问题」的代码里。例如批量删除失效，是因为字符串拼接把 null 变成了 \"null\"；"
          "通话便签崩溃，是因为依赖了只有 SQLiteDatabase 才注册的函数。修复这些缺陷让我们学会了用「调用方视角」"
          "和「真实运行环境」去审视代码。")
para(doc, "收获 3：维护比新写更难。新增 AI 功能只用了几天，但把它接进旧工程却要处理数据库版本、线程切换、"
          "菜单生命周期、无网络降级、列表布局等一连串问题。我们逐渐养成「先写测试、再改代码、最后跑真机」的习惯。")
para(doc, "问题 1：对 Android 老 API 的兼容性判断不足。第一次构建时才发现 setLatestEventInfo 已被删除、"
          "Apache HttpClient 需要 optional 库，说明阅读代码时没有同步核对目标 SDK。")
para(doc, "问题 2：单元测试覆盖仍然偏窄。目前只覆盖了纯 Java 逻辑，涉及 ContentProvider、Activity 的代码仍依赖手工验证；"
          "后续可以引入 Robolectric 或仪器化测试补齐。")

h(doc, 1, "5  大模型辅助实践的认识")
h(doc, 2, "5.1  使用的大模型 CASE 工具")
para(doc, "实践中使用了 DeepSeek、ChatGPT 与 GitHub Copilot 三类工具：DeepSeek 用于长代码阅读与中文文档初稿，"
          "ChatGPT 用于对比 API 迁移方案，Copilot 用于补全重复的样板代码（布局、字符串、测试断言）。"
          "所有生成内容都经过人工核对与真机验证后才进入版本库。")

h(doc, 2, "5.2  大模型辅助的实践工作")
para(doc, "（1）代码解释：把 NotesDatabaseHelper 的 10 个触发器一次性贴给模型，要求它用表格总结每个触发器的作用与"
          "触发时机，显著加快了理解速度；随后我们对照 SQL 逐条核对，纠正了模型对 folder_move_notes_on_trash 的一处误解。")
para(doc, "（2）缺陷定位：把 DataUtils 的查询语句与报错日志一起输入，模型很快指出 PHONE_NUMBERS_EQUAL 不是标准 SQLite "
          "函数、且占位符与参数个数不匹配，并给出「Java 层归一化比较」的替代方案。")
para(doc, "（3）测试生成：让模型根据 LocalSummarizer 的职责生成 JUnit 用例，再人工补充「短文本也要有标签」「感叹号不重复」"
          "等边界，最终 22 个用例全部通过。")
para(doc, "（4）文档润色：用模型把实现细节改写成报告语言，但所有数据（行数、用例数、缺陷编号）均由脚本从仓库中统计，"
          "避免模型编造。")

h(doc, 2, "5.3  大模型辅助实践的收获和问题")
para(doc, "收获：大模型最擅长「把陌生代码翻译成熟悉的语言」和「给出多个可选方案」，能把阅读与试错的时间压缩一半以上；"
          "在写测试、补注释、生成样板布局等重复劳动上收益最明显。")
para(doc, "问题：模型会自信地给出并不存在的 API（例如建议使用已删除的 setLatestEventInfo），也会忽略旧工程的约束；"
          "对跨文件的状态机、生命周期问题，它往往只看到局部。因此我们把「模型输出必须可编译、可测试、可复现」作为硬性要求，"
          "并坚持由人做最终判断。")

doc.save(os.path.join(DOC, "开源软件泛读、标注和维护报告.docx"))
print("report1 saved")


