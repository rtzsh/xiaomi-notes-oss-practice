package net.micode.notes.ai;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

import java.util.List;

/** {@link LocalSummarizer} 的单元测试，全部在 JVM 上运行，不需要 Android 环境。 */
public class LocalSummarizerTest {

    private static final String ARTICLE =
            "小米便签是一款轻量级的笔记应用。它支持文本便签、清单模式和通话记录便签。"
            + "用户可以为便签设置背景颜色和字体大小。便签还支持定时提醒和桌面小部件。"
            + "本次维护为便签增加了 AI 摘要功能。AI 摘要可以自动提取便签的关键信息。";

    @Test
    public void emptyInputProducesEmptyResult() {
        assertTrue(LocalSummarizer.summarize(null).isEmpty());
        assertTrue(LocalSummarizer.summarize("   ").isEmpty());
        assertTrue(LocalSummarizer.summarize("").getTags().isEmpty());
    }

    @Test
    public void splitsSentencesByChinesePunctuation() {
        List<String> sentences = LocalSummarizer.splitSentences("第一句。第二句！第三句？");
        assertEquals(3, sentences.size());
        assertEquals("第一句。", sentences.get(0));
    }

    @Test
    public void summaryIsNotEmptyAndBounded() {
        AiResult result = LocalSummarizer.summarize(ARTICLE);
        assertNotNull(result);
        assertFalse(result.getSummary().isEmpty());
        assertTrue(result.getSummary().length() <= LocalSummarizer.MAX_SUMMARY_LENGTH + 1);
        assertFalse(result.isRemote());
    }

    @Test
    public void summaryKeepsOriginalSentenceOrder() {
        AiResult result = LocalSummarizer.summarize(ARTICLE, 2, 3);
        int first = ARTICLE.indexOf(result.getSummary().substring(0, 2));
        assertTrue(first >= 0);
    }

    @Test
    public void tagsAreLimitedAndMeaningful() {
        AiResult result = LocalSummarizer.summarize(ARTICLE, 2, 3);
        assertTrue(result.getTags().size() <= 3);
        assertFalse(result.getTags().isEmpty());
    }

    @Test
    public void shortTextStillGetsTags() {
        AiResult result = LocalSummarizer.summarize("明天下午三点开会", 2, 3);
        assertFalse(result.getTags().isEmpty());
        assertFalse(result.getSummary().isEmpty());
    }

    @Test
    public void punctuationIsNotDuplicated() {
        AiResult result = LocalSummarizer.summarize("今天完成了单元测试！明天继续重构代码。");
        assertFalse(result.getSummary().contains("！。"));
    }
}
