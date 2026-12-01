package net.micode.notes.tool;

import java.util.ArrayList;
import java.util.List;

/**
 * 把便签渲染成 Markdown 文档。
 *
 * <p>纯 Java 实现，便于在 JVM 上做单元测试；Android 侧只负责查询数据、选择保存位置和
 * 写文件。生成的结构为：文档标题、按文件夹分组、每条便签一个三级标题，正文原样保留，
 * 只对行首的 Markdown 控制符做转义，避免便签内容破坏文档结构。</p>
 */
public final class MarkdownExporter {
    /** 一条待导出的便签。 */
    public static final class Entry {
        private final String title;

        private final String content;

        private final String date;

        private final String tags;

        public Entry(String title, String content, String date, String tags) {
            this.title = title == null ? "" : title;
            this.content = content == null ? "" : content;
            this.date = date == null ? "" : date;
            this.tags = tags == null ? "" : tags;
        }

        public String getTitle() {
            return title;
        }

        public String getContent() {
            return content;
        }

        public String getDate() {
            return date;
        }

        public String getTags() {
            return tags;
        }
    }

    /** 一个文件夹及其便签。 */
    public static final class Folder {
        private final String name;

        private final List<Entry> entries = new ArrayList<Entry>();

        public Folder(String name) {
            this.name = name == null ? "" : name;
        }

        public String getName() {
            return name;
        }

        public void add(Entry entry) {
            if (entry != null) {
                entries.add(entry);
            }
        }

        public List<Entry> getEntries() {
            return entries;
        }
    }

    private MarkdownExporter() {
    }

    /**
     * 生成完整的 Markdown 文档。
     *
     * @param title   文档标题，例如「小米便签导出」
     * @param folders 文件夹列表，允许为空
     * @return 永不为 {@code null} 的 Markdown 文本
     */
    public static String export(String title, List<Folder> folders) {
        StringBuilder sb = new StringBuilder();
        sb.append("# ").append(escapeInline(title == null ? "Notes" : title)).append("\n\n");

        if (folders == null || folders.isEmpty()) {
            sb.append("_No note to export._\n");
            return sb.toString();
        }

        for (Folder folder : folders) {
            sb.append("## ").append(escapeInline(folder.getName())).append("\n\n");
            if (folder.getEntries().isEmpty()) {
                sb.append("_Empty folder._\n\n");
                continue;
            }
            for (Entry entry : folder.getEntries()) {
                sb.append("### ").append(escapeInline(entry.getTitle())).append("\n\n");
                if (entry.getDate().length() > 0) {
                    sb.append("- Date: ").append(entry.getDate()).append("\n");
                }
                if (entry.getTags().length() > 0) {
                    sb.append("- Tags: ").append(entry.getTags()).append("\n");
                }
                if (entry.getDate().length() > 0 || entry.getTags().length() > 0) {
                    sb.append("\n");
                }
                sb.append(escapeBlock(entry.getContent())).append("\n\n---\n\n");
            }
        }
        return sb.toString();
    }

    /** 行内文本转义：反斜杠和竖线。 */
    static String escapeInline(String text) {
        return text.replace("\\", "\\\\").replace("|", "\\|").trim();
    }

    /** 正文按行处理，只转义行首可能改变结构的字符。 */
    static String escapeBlock(String content) {
        String normalized = content.replace("\r\n", "\n").replace('\r', '\n');
        String[] lines = normalized.split("\n", -1);
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < lines.length; i++) {
            String line = lines[i];
            if (line.startsWith("#") || line.startsWith(">") || line.startsWith("- ")
                    || line.startsWith("+ ") || line.startsWith("* ")) {
                sb.append('\\');
            }
            sb.append(line);
            if (i != lines.length - 1) {
                sb.append('\n');
            }
        }
        return sb.toString();
    }

    /**
     * 从正文提取标题：第一行非空文本，最多 40 个字符。
     */
    public static String extractTitle(String content) {
        if (content == null) {
            return "";
        }
        String[] lines = content.replace("\r\n", "\n").split("\n");
        for (String line : lines) {
            String trimmed = line.trim();
            if (trimmed.length() > 0) {
                return trimmed.length() > 40 ? trimmed.substring(0, 40) : trimmed;
            }
        }
        return "";
    }
}
