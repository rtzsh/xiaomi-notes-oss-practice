# 龚健（Mr-ship）

## 角色
课程实践小组成员，负责便签 Markdown 导出、AI 设置入口、列表页集成与质量分析数据整理。

## 负责内容
- **Markdown 导出（SAF）**：实现纯 Java 渲染器 `MarkdownExporter`，将全部便签按文件夹分组导出为标准 Markdown 文档（支持首行标题提取与 40 字符截断、修改时间与 AI 标签输出、行内与行首控制符转义、空文件夹与空内容边界处理），通过 Android Storage Access Framework（`ACTION_CREATE_DOCUMENT`）异步写入用户指定文件，无需额外存储权限
- **AI 设置入口**：在列表页提供 AI 参数设置对话框，支持配置并持久化 OpenAI 兼容大模型的 Endpoint、API Key 与模型名（API Key 为空时自动降级为本地摘要）
- **列表页集成**：在 `NotesListActivity` 与 `menu/note_list.xml` 中集成「导出 Markdown」与「AI 设置」菜单入口，完成文件夹与便签的异步数据库查询、内容组装及游标安全关闭
- **单元测试编写**：为 `MarkdownExporter` 编写 8 个 JUnit 4 单元测试用例，覆盖文档结构、Markdown 块级前缀转义、空行保留、空文件夹占位、标题提取与截断及空内容边界场景
- **质量分析数据整理**：基于代码规模统计与静态质量分析脚本整理质量指标（代码行数、注释率、方法长度、圈复杂度、TODO/异常处理/硬编码等），支撑《开源软件质量分析报告》的数据整理与汇总

## 关键文件
- `src/main/java/net/micode/notes/tool/MarkdownExporter.java`
- `src/main/java/net/micode/notes/ui/NotesListActivity.java`
- `src/main/res/menu/note_list.xml`
- `src/main/res/layout/dialog_ai_settings.xml`
- `src/test/java/net/micode/notes/tool/MarkdownExporterTest.java`
- `tools/metrics.py`
- `tools/static_analysis.py`
- `doc/开源软件质量分析报告.docx`

## 验证方式
- **单元测试**：执行 `powershell -ExecutionPolicy Bypass -File tools/run_tests.ps1 -ProjectRoot .` 运行 JUnit 4 测试套件，验证 `MarkdownExporterTest` 的 8 个测试用例（及项目全部 22 个单元测试用例）均通过
- **应用运行验证**：通过 `powershell -ExecutionPolicy Bypass -File tools/build_apk.ps1` 构建 Debug APK 并安装至 Android 设备/模拟器：
  1. 在便签列表页打开菜单选择 **AI settings**，输入并保存 Endpoint、API Key、模型名，验证参数持久化及空 Key 时的本地摘要降级；
  2. 在便签列表页打开菜单选择 **Export Markdown**，使用系统文件选择器（SAF）保存 `.md` 文件，确认导出的文件按文件夹分组且正确包含标题、时间、AI 标签和正文内容
- **质量数据核验**：通过 `tools/metrics.py` 与 `tools/static_analysis.py` 核对代码度量及静态分析指标，确认新增代码结构清晰、方法复杂度受控
