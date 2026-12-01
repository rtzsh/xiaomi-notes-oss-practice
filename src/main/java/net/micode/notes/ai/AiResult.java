package net.micode.notes.ai;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * AI 摘要与标签的结果对象。
 *
 * <p>同时携带来源标记，UI 可以据此提示用户当前结果来自大模型还是本地兜底算法。</p>
 */
public final class AiResult {
    private final String summary;

    private final List<String> tags;

    private final boolean remote;

    public AiResult(String summary, List<String> tags, boolean remote) {
        this.summary = summary == null ? "" : summary;
        this.tags = tags == null ? Collections.<String>emptyList()
                : Collections.unmodifiableList(new ArrayList<String>(tags));
        this.remote = remote;
    }

    public String getSummary() {
        return summary;
    }

    public List<String> getTags() {
        return tags;
    }

    public boolean isRemote() {
        return remote;
    }

    public boolean isEmpty() {
        return summary.length() == 0 && tags.isEmpty();
    }
}
