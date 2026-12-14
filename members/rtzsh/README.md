# 王陈业（rtzsh）

## 角色
课程实践小组组长，负责项目统筹与版本库管理。

## 负责内容
- 创建并维护 GitHub 仓库、`master`/`develop`/成员分支与协作者
- 搭建 Gradle 与命令行两套构建脚本
- Android 12+ 兼容性迁移：组件 `exported` 声明、通知 API 迁移、Apache HttpClient 依赖处理
- 数据层 5 处缺陷修复：通话便签查询崩溃、批量删除失效、版本号更新空指针/SQL 注入、游标泄漏、新建便签 NPE
- 汇总并整合两份报告、汇报 PPT、团队自评表与提交材料

## 关键代码位置
- `src/main/java/net/micode/notes/data/NotesProvider.java`
- `src/main/java/net/micode/notes/tool/DataUtils.java`
- `src/main/java/net/micode/notes/tool/PhoneNumberMatcher.java`
- `src/main/java/net/micode/notes/gtask/remote/GTaskASyncTask.java`
- `src/main/java/net/micode/notes/model/Note.java`

## 验证
- 22 个 JUnit 用例全部通过
- APK 在 Android 16（API 36）模拟器上安装运行，AI 摘要、Markdown 导出均走通
