package net.micode.notes.ai;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;

/**
 * 纯 Java 的本地摘要器，作为大模型不可用时的兜底实现。
 *
 * <p>算法是经典的无监督抽取式摘要：先按标点切句，再统计中文二元词与英文单词的词频，
 * 用「句子关键词权重之和 / 句子长度平方根」给句子打分，最后按原文顺序输出得分最高的
 * 若干句。标签则取词频最高的若干实词。整个类不依赖 Android，可在 JVM 上单元测试。</p>
 */
public final class LocalSummarizer {
    /** 摘要最多保留的字符数，避免把整篇便签塞进弹窗。 */
    public static final int MAX_SUMMARY_LENGTH = 160;

    private static final int DEFAULT_MAX_SENTENCES = 2;

    private static final int DEFAULT_MAX_TAGS = 3;

    /** 常见虚词，不参与关键词统计。 */
    private static final String[] STOP_WORDS = {
            "的", "了", "是", "在", "我", "有", "和", "就", "不", "人", "都", "一", "一个",
            "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好",
            "自己", "这", "那", "他", "她", "它", "们", "与", "及", "或", "但", "而", "被",
            "把", "让", "从", "对", "为", "以", "于", "之", "其", "中", "下", "个", "可以",
            "the", "and", "for", "that", "this", "with", "you", "are", "was", "have", "not"
    };

    private LocalSummarizer() {
    }

    /**
     * 生成摘要与标签。
     *
     * @param text 便签正文，可为 {@code null}
     * @return 永不为 {@code null}；正文为空时返回空摘要、空标签
     */
    public static AiResult summarize(String text) {
        return summarize(text, DEFAULT_MAX_SENTENCES, DEFAULT_MAX_TAGS);
    }

    public static AiResult summarize(String text, int maxSentences, int maxTags) {
        String normalized = text == null ? "" : text.trim();
        if (normalized.length() == 0) {
            return new AiResult("", Collections.<String>emptyList(), false);
        }

        List<String> sentences = splitSentences(normalized);
        Map<String, Integer> frequency = countTerms(normalized);
        List<String> summarySentences = pickSentences(sentences, frequency, maxSentences);
        String summary = truncate(join(summarySentences), MAX_SUMMARY_LENGTH);
        List<String> tags = pickTags(frequency, maxTags);
        return new AiResult(summary, tags, false);
    }

    /** 按中英文标点切句，保留句末标点。 */
    static List<String> splitSentences(String text) {
        List<String> result = new ArrayList<String>();
        StringBuilder current = new StringBuilder();
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            current.append(c);
            if (c == '。' || c == '！' || c == '？' || c == '；'
                    || c == '!' || c == '?' || c == ';' || c == '\n') {
                String sentence = current.toString().trim();
                if (sentence.length() > 0) {
                    result.add(sentence);
                }
                current.setLength(0);
            }
        }
        String tail = current.toString().trim();
        if (tail.length() > 0) {
            result.add(tail);
        }
        return result;
    }

    /**
     * 统计候选词：中文按二元组切分，英文/数字按连续串切分。
     */
    static Map<String, Integer> countTerms(String text) {
        Map<String, Integer> frequency = new HashMap<String, Integer>();
        StringBuilder cjkRun = new StringBuilder();
        StringBuilder latinRun = new StringBuilder();

        for (int i = 0; i <= text.length(); i++) {
            char c = i < text.length() ? text.charAt(i) : ' ';
            if (isCjk(c)) {
                flushLatin(latinRun, frequency);
                cjkRun.append(c);
            } else if (Character.isLetterOrDigit(c)) {
                flushCjk(cjkRun, frequency);
                latinRun.append(Character.toLowerCase(c));
            } else {
                flushCjk(cjkRun, frequency);
                flushLatin(latinRun, frequency);
            }
        }
        return frequency;
    }

    private static void flushCjk(StringBuilder run, Map<String, Integer> frequency) {
        if (run.length() == 0) {
            return;
        }
        if (run.length() == 1) {
            addTerm(run.toString(), frequency);
        } else {
            for (int i = 0; i + 1 < run.length(); i++) {
                addTerm(run.substring(i, i + 2), frequency);
            }
        }
        run.setLength(0);
    }

    private static void flushLatin(StringBuilder run, Map<String, Integer> frequency) {
        if (run.length() >= 3) {
            addTerm(run.toString(), frequency);
        }
        run.setLength(0);
    }

    private static void addTerm(String term, Map<String, Integer> frequency) {
        if (isStopWord(term)) {
            return;
        }
        Integer old = frequency.get(term);
        frequency.put(term, old == null ? 1 : old + 1);
    }

    private static boolean isStopWord(String term) {
        for (String stop : STOP_WORDS) {
            if (stop.equals(term)) {
                return true;
            }
        }
        return false;
    }

    private static boolean isCjk(char c) {
        return c >= 0x4E00 && c <= 0x9FFF;
    }

    /** 给句子打分并选出得分最高的若干句，输出时恢复原文顺序。 */
    static List<String> pickSentences(List<String> sentences, Map<String, Integer> frequency,
            int maxSentences) {
        if (sentences.size() <= maxSentences) {
            return new ArrayList<String>(sentences);
        }

        final Map<Integer, Double> scores = new HashMap<Integer, Double>();
        for (int i = 0; i < sentences.size(); i++) {
            String sentence = sentences.get(i);
            List<String> terms = new ArrayList<String>();
            Map<String, Integer> local = countTerms(sentence);
            terms.addAll(local.keySet());
            double score = 0;
            for (String term : terms) {
                Integer f = frequency.get(term);
                if (f != null) {
                    score += f;
                }
            }
            // 长度归一化，避免长句仅因为词多而胜出
            score = score / Math.sqrt(Math.max(1, terms.size()));
            if (i == 0) {
                score *= 1.2;
            }
            scores.put(i, score);
        }

        List<Integer> indexes = new ArrayList<Integer>(scores.keySet());
        Collections.sort(indexes, new Comparator<Integer>() {
            public int compare(Integer a, Integer b) {
                int byScore = Double.compare(scores.get(b), scores.get(a));
                return byScore != 0 ? byScore : a.compareTo(b);
            }
        });

        List<Integer> chosen = new ArrayList<Integer>(indexes.subList(0,
                Math.min(maxSentences, indexes.size())));
        Collections.sort(chosen);
        List<String> result = new ArrayList<String>();
        for (Integer index : chosen) {
            result.add(sentences.get(index));
        }
        return result;
    }

    static List<String> pickTags(Map<String, Integer> frequency, int maxTags) {
        List<Map.Entry<String, Integer>> entries =
                new ArrayList<Map.Entry<String, Integer>>(frequency.entrySet());
        Collections.sort(entries, new Comparator<Map.Entry<String, Integer>>() {
            public int compare(Map.Entry<String, Integer> a, Map.Entry<String, Integer> b) {
                int byCount = b.getValue().compareTo(a.getValue());
                if (byCount != 0) {
                    return byCount;
                }
                return a.getKey().compareTo(b.getKey());
            }
        });

        LinkedHashSet<String> tags = new LinkedHashSet<String>();
        for (Map.Entry<String, Integer> entry : entries) {
            if (tags.size() >= maxTags) {
                break;
            }
            if (entry.getValue() >= 2 && entry.getKey().length() >= 2) {
                tags.add(entry.getKey());
            }
        }
        // 短便签里词频往往只有 1，此时退化为取出现过的词，保证标签不为空
        if (tags.isEmpty()) {
            for (Map.Entry<String, Integer> entry : entries) {
                if (tags.size() >= maxTags) {
                    break;
                }
                if (entry.getKey().length() >= 2) {
                    tags.add(entry.getKey());
                }
            }
        }
        return new ArrayList<String>(tags);
    }

    private static String join(List<String> sentences) {
        StringBuilder sb = new StringBuilder();
        for (String sentence : sentences) {
            sb.append(sentence);
            if (!sentence.endsWith("。") && !sentence.endsWith("！") && !sentence.endsWith("？")
                    && !sentence.endsWith("；") && !sentence.endsWith("!")
                    && !sentence.endsWith("?") && !sentence.endsWith(";")) {
                sb.append('。');
            }
        }
        return sb.toString();
    }

    private static String truncate(String text, int maxLength) {
        if (text.length() <= maxLength) {
            return text;
        }
        return text.substring(0, maxLength) + "…";
    }
}
