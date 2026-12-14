# 袁诗文（shizi-shizi）

## 角色
课程实践小组成员，负责 AI 智能摘要与标签的算法及接口、数据库 V5 迁移、编辑页与列表集成及单元测试。

## 负责内容
- **AI 智能摘要与标签算法与接口**：
  - 实现纯 Java 无监督抽取式本地摘要器 `LocalSummarizer` 作为离线兜底：支持中英文标点切句、中文二元组与英文/数字词频统计、虚词过滤、基于词频与句长平方根归一化的句子打分（首句加权并按原文顺序输出，最长保留 160 字符），以及高频实词标签提取（最多 3 个标签）
  - 实现 OpenAI Chat Completions 兼容客户端 `AiClient`（基于 JDK `HttpURLConnection` 与 `org.json`，支持解析 JSON 响应及 ` ```json ` 代码围栏容错）、配置管理 `AiConfig`（`SharedPreferences` 持久化 Endpoint、API Key 与模型名，默认指向 DeepSeek）、结果模型 `AiResult` 及异步调度服务 `NoteAiService`（后台线程执行并在未配置 Key 或远程调用异常时自动降级至 `LocalSummarizer`）
- **数据库 V5 迁移**：
  - 在 `Notes.NoteColumns` 中新增 `ai_summary` 与 `ai_tags`（英文逗号分隔）两列
  - 在 `NotesDatabaseHelper` 中将 `DB_VERSION` 由 4 升至 5，更新建表语句并实现 `upgradeToV5`，通过 `ALTER TABLE note ADD COLUMN ... TEXT NOT NULL DEFAULT ''` 完成向后兼容的增量迁移
- **编辑页与列表集成**：
  - 在 `WorkingNote` 中扩展 `mAiSummary` / `mAiTags` 字段、查询投影及 `setAiSummary` / `setAiTags` 差异写入方法
  - 在 `NoteEditActivity` 与 `menu/note_edit.xml` 中集成「AI summary & tags」菜单与异步分析流程，弹窗展示摘要、标签及结果来源（大模型/本地兜底），支持「Save to note」写回数据库及「Insert into note」插入正文（兼容普通模式与清单模式）
  - 在 `NoteItemData`、`NotesListItem` 与 `layout/note_item.xml` 中集成列表标签展示，在普通便签标题下方通过 `tv_ai_tags` 展示 `# 标签`
  - 补充 `layout/dialog_ai_settings.xml` 布局及 `values/strings.xml` 相关字符串资源
- **单元测试**：
  - 编写 `LocalSummarizerTest`（共 7 个纯 JVM JUnit 4 测试用例），覆盖空输入边界、中文标点切句、摘要长度上限与来源标记、原文句序保留、标签数量与有效性、短文本标签兜底及句末标点去重

## 关键文件
- `src/main/java/net/micode/notes/ai/AiClient.java`
- `src/main/java/net/micode/notes/ai/AiConfig.java`
- `src/main/java/net/micode/notes/ai/AiResult.java`
- `src/main/java/net/micode/notes/ai/LocalSummarizer.java`
- `src/main/java/net/micode/notes/ai/NoteAiService.java`
- `src/main/java/net/micode/notes/data/Notes.java`
- `src/main/java/net/micode/notes/data/NotesDatabaseHelper.java`
- `src/main/java/net/micode/notes/model/WorkingNote.java`
- `src/main/java/net/micode/notes/ui/NoteEditActivity.java`
- `src/main/java/net/micode/notes/ui/NoteItemData.java`
- `src/main/java/net/micode/notes/ui/NotesListItem.java`
- `src/main/res/layout/dialog_ai_settings.xml`
- `src/main/res/layout/note_item.xml`
- `src/main/res/menu/note_edit.xml`
- `src/main/res/values/strings.xml`
- `src/test/java/net/micode/notes/ai/LocalSummarizerTest.java`

## 验证方式
- **单元测试**：运行 JUnit 4 测试套件（可通过 `powershell -ExecutionPolicy Bypass -File tools/run_tests.ps1 -ProjectRoot .` 或直接以 `junit-4.12` / `hamcrest-core-1.3` 调用 `org.junit.runner.JUnitCore`），验证 `LocalSummarizerTest` 的 7 个测试用例及项目全部 22 个单元测试用例均通过（`OK (22 tests)`）
- **应用运行验证**：通过 `powershell -ExecutionPolicy Bypass -File tools/build_apk.ps1` 构建 Debug APK 并安装至 Android 设备/模拟器：
  1. 进入任意便签编辑页，打开菜单选择 **AI summary & tags**，验证未配置 API Key 时可正常生成本地摘要与标签，配置有效大模型参数后可获取远程模型返回的摘要与标签；
  2. 点击 **Save to note** 保存结果后返回便签列表页，确认条目下方正确显示 `# 标签`，重启应用后确认 V5 数据库中的摘要与标签持久化保留；
  3. 点击 **Insert into note**，验证普通文本与清单模式下均可将摘要插入正文。
