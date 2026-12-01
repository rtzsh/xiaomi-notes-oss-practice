package net.micode.notes.ai;

import android.content.Context;
import android.content.SharedPreferences;
import android.preference.PreferenceManager;
import android.text.TextUtils;

/**
 * 大模型接入配置，保存在默认 SharedPreferences 中。
 *
 * <p>兼容 OpenAI Chat Completions 协议，默认指向 DeepSeek；只要服务端兼容该协议，
 * 把 endpoint 换成任意地址即可。API Key 为空时 {@link NoteAiService} 会自动退回
 * {@link LocalSummarizer}，保证离线也能演示。</p>
 */
public final class AiConfig {
    public static final String DEFAULT_ENDPOINT = "https://api.deepseek.com/chat/completions";

    public static final String DEFAULT_MODEL = "deepseek-chat";

    public static final String KEY_ENDPOINT = "pref_ai_endpoint";

    public static final String KEY_API_KEY = "pref_ai_api_key";

    public static final String KEY_MODEL = "pref_ai_model";

    private AiConfig() {
    }

    public static String getEndpoint(Context context) {
        String value = prefs(context).getString(KEY_ENDPOINT, DEFAULT_ENDPOINT);
        return TextUtils.isEmpty(value) ? DEFAULT_ENDPOINT : value.trim();
    }

    public static String getApiKey(Context context) {
        String value = prefs(context).getString(KEY_API_KEY, "");
        return value == null ? "" : value.trim();
    }

    public static String getModel(Context context) {
        String value = prefs(context).getString(KEY_MODEL, DEFAULT_MODEL);
        return TextUtils.isEmpty(value) ? DEFAULT_MODEL : value.trim();
    }

    /** 是否配置了可用的远程模型。 */
    public static boolean isRemoteEnabled(Context context) {
        return getApiKey(context).length() > 0;
    }

    public static void save(Context context, String endpoint, String apiKey, String model) {
        prefs(context).edit()
                .putString(KEY_ENDPOINT, endpoint == null ? "" : endpoint.trim())
                .putString(KEY_API_KEY, apiKey == null ? "" : apiKey.trim())
                .putString(KEY_MODEL, model == null ? "" : model.trim())
                .apply();
    }

    private static SharedPreferences prefs(Context context) {
        return PreferenceManager.getDefaultSharedPreferences(context.getApplicationContext());
    }
}
