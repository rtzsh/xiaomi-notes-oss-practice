package net.micode.notes.ai;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.List;

/**
 * 极简的 OpenAI 兼容 Chat Completions 客户端。
 *
 * <p>只依赖 JDK 自带的 {@link HttpURLConnection}，不引入第三方网络库，方便在旧工程里
 * 直接使用。请求体通过 {@link JSONObject} 构造，响应解析出 {@code choices[0].message.content}
 * 后再解析其中的 JSON；模型偶尔会附带 markdown 代码围栏，这里做了容错。</p>
 */
public class AiClient {
    private static final int CONNECT_TIMEOUT_MS = 8000;

    private static final int READ_TIMEOUT_MS = 20000;

    private static final String SYSTEM_PROMPT =
            "你是一个中文便签整理助手。请阅读用户提供的便签，输出严格 JSON（不要 markdown 围栏），"
            + "格式为 {\"summary\":\"不超过80字的摘要\",\"tags\":[\"标签1\",\"标签2\",\"标签3\"]}。"
            + "标签为 2-6 个汉字的名词短语，最多 3 个。";

    private final String mEndpoint;

    private final String mApiKey;

    private final String mModel;

    public AiClient(String endpoint, String apiKey, String model) {
        mEndpoint = endpoint;
        mApiKey = apiKey;
        mModel = model;
    }

    /**
     * 调用远程模型生成摘要。
     *
     * @throws IOException 网络错误或服务端返回非 2xx
     * @throws JSONException 响应格式不符合预期
     */
    public AiResult summarize(String text) throws IOException, JSONException {
        JSONObject body = new JSONObject();
        body.put("model", mModel);
        body.put("temperature", 0.3);

        JSONArray messages = new JSONArray();
        messages.put(new JSONObject().put("role", "system").put("content", SYSTEM_PROMPT));
        messages.put(new JSONObject().put("role", "user").put("content", text));
        body.put("messages", messages);

        HttpURLConnection connection = (HttpURLConnection) new URL(mEndpoint).openConnection();
        connection.setRequestMethod("POST");
        connection.setConnectTimeout(CONNECT_TIMEOUT_MS);
        connection.setReadTimeout(READ_TIMEOUT_MS);
        connection.setDoOutput(true);
        connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
        connection.setRequestProperty("Authorization", "Bearer " + mApiKey);

        try {
            byte[] payload = body.toString().getBytes("UTF-8");
            OutputStream out = connection.getOutputStream();
            try {
                out.write(payload);
            } finally {
                out.close();
            }

            int code = connection.getResponseCode();
            InputStream stream = code >= 200 && code < 300
                    ? connection.getInputStream() : connection.getErrorStream();
            String response = readAll(stream);
            if (code < 200 || code >= 300) {
                throw new IOException("HTTP " + code + ": " + response);
            }

            JSONObject json = new JSONObject(response);
            JSONArray choices = json.getJSONArray("choices");
            if (choices.length() == 0) {
                throw new JSONException("empty choices");
            }
            String content = choices.getJSONObject(0).getJSONObject("message").getString("content");
            return parseContent(content);
        } finally {
            connection.disconnect();
        }
    }

    /** 解析模型返回的内容，兼容带 ```json 围栏和直接返回纯文本的情况。 */
    static AiResult parseContent(String content) {
        String cleaned = content == null ? "" : content.trim();
        if (cleaned.startsWith("```")) {
            int firstNewline = cleaned.indexOf('\n');
            int lastFence = cleaned.lastIndexOf("```");
            if (firstNewline >= 0 && lastFence > firstNewline) {
                cleaned = cleaned.substring(firstNewline + 1, lastFence).trim();
            }
        }

        try {
            JSONObject json = new JSONObject(cleaned);
            String summary = json.optString("summary", "").trim();
            List<String> tags = new ArrayList<String>();
            JSONArray array = json.optJSONArray("tags");
            if (array != null) {
                for (int i = 0; i < array.length(); i++) {
                    String tag = array.optString(i, "").trim();
                    if (tag.length() > 0) {
                        tags.add(tag);
                    }
                }
            }
            if (summary.length() > 0 || !tags.isEmpty()) {
                return new AiResult(summary, tags, true);
            }
        } catch (JSONException ignored) {
            // 模型没有按 JSON 输出时退化为纯文本摘要
        }

        AiResult fallback = LocalSummarizer.summarize(cleaned);
        return new AiResult(cleaned.length() > 0 ? cleaned : fallback.getSummary(),
                fallback.getTags(), true);
    }

    private static String readAll(InputStream stream) throws IOException {
        if (stream == null) {
            return "";
        }
        BufferedReader reader = new BufferedReader(new InputStreamReader(stream, "UTF-8"));
        StringBuilder sb = new StringBuilder();
        String line;
        while ((line = reader.readLine()) != null) {
            sb.append(line);
        }
        reader.close();
        return sb.toString();
    }
}
