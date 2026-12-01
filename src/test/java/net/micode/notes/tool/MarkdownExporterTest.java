package net.micode.notes.tool;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

import java.util.ArrayList;
import java.util.List;

/** {@link MarkdownExporter} 的单元测试。 */
public class MarkdownExporterTest {

    private static MarkdownExporter.Entry entry(String title, String content) {
        return new MarkdownExporter.Entry(title, content, "2026-12-01 10:00", "工作,计划");
    }

    @Test
    public void exportsDocumentStructure() {
        MarkdownExporter.Folder folder = new MarkdownExporter.Folder("工作");
        folder.add(entry("周报", "完成单元测试"));

        String markdown = MarkdownExporter.export("小米便签导出",
                java.util.Collections.singletonList(folder));

        assertTrue(markdown.startsWith("# 小米便签导出"));
        assertTrue(markdown.contains("## 工作"));
        assertTrue(markdown.contains("### 周报"));
        assertTrue(markdown.contains("- Date: 2026-12-01 10:00"));
        assertTrue(markdown.contains("- Tags: 工作,计划"));
        assertTrue(markdown.contains("完成单元测试"));
        assertTrue(markdown.contains("---"));
    }

    @Test
    public void escapesMarkdownBlockPrefixes() {
        MarkdownExporter.Folder folder = new MarkdownExporter.Folder("F");
        folder.add(entry("T", "# not a heading\n> not a quote\nnormal"));
        String markdown = MarkdownExporter.export("Doc",
                java.util.Collections.singletonList(folder));

        assertTrue(markdown.contains("\\# not a heading"));
        assertTrue(markdown.contains("\\> not a quote"));
        assertTrue(markdown.contains("normal"));
    }

    @Test
    public void keepsBlankLinesInContent() {
        MarkdownExporter.Folder folder = new MarkdownExporter.Folder("F");
        folder.add(entry("T", "line1\n\nline2"));
        String markdown = MarkdownExporter.export("Doc",
                java.util.Collections.singletonList(folder));
        assertTrue(markdown.contains("line1\n\nline2"));
    }

    @Test
    public void emptyFoldersProducePlaceholder() {
        String markdown = MarkdownExporter.export("Doc", new ArrayList<MarkdownExporter.Folder>());
        assertTrue(markdown.contains("No note to export"));
    }

    @Test
    public void extractsTitleFromFirstNonEmptyLine() {
        assertEquals("标题", MarkdownExporter.extractTitle("\n\n标题\n正文"));
        assertEquals("", MarkdownExporter.extractTitle("\n\n"));
    }

    @Test
    public void titleIsTruncatedToFortyCharacters() {
        String longLine = "0123456789012345678901234567890123456789EXTRA";
        assertEquals(40, MarkdownExporter.extractTitle(longLine).length());
    }

    @Test
    public void emptyContentIsHandled() {
        MarkdownExporter.Folder folder = new MarkdownExporter.Folder(null);
        folder.add(new MarkdownExporter.Entry(null, null, null, null));
        String markdown = MarkdownExporter.export(null,
                java.util.Collections.singletonList(folder));
        assertFalse(markdown.isEmpty());
    }

    @Test
    public void foldersWithNoEntryStillRender() {
        List<MarkdownExporter.Folder> folders = new ArrayList<MarkdownExporter.Folder>();
        folders.add(new MarkdownExporter.Folder("空文件夹"));
        String markdown = MarkdownExporter.export("Doc", folders);
        assertTrue(markdown.contains("空文件夹"));
        assertTrue(markdown.contains("Empty folder"));
    }
}
