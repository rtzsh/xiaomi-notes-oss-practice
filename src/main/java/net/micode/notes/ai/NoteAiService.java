package net.micode.notes.ai;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * AI 摘要服务：把网络请求放到后台线程，并把结果切回主线程。
 *
 * <p>调用策略：配置了 API Key 时优先走大模型，任何异常（断网、超时、返回格式错误）
 * 都自动降级到 {@link LocalSummarizer}，保证用户始终能得到结果。这样既展示了 LLM
 * 集成，也让功能在离线环境下可用、可测试。</p>
 */
public final class NoteAiService {
    private static final String TAG = "NoteAiService";

    private static final ExecutorService EXECUTOR = Executors.newSingleThreadExecutor();

    private static final Handler MAIN_HANDLER = new Handler(Looper.getMainLooper());

    public interface Callback {
        void onResult(AiResult result);
    }

    private NoteAiService() {
    }

    public static void summarize(final Context context, final String text, final Callback callback) {
        final Context appContext = context.getApplicationContext();
        if (text == null || text.trim().length() == 0) {
            callback.onResult(LocalSummarizer.summarize(""));
            return;
        }

        if (!AiConfig.isRemoteEnabled(appContext)) {
            callback.onResult(LocalSummarizer.summarize(text));
            return;
        }

        EXECUTOR.execute(new Runnable() {
            public void run() {
                AiResult result;
                try {
                    AiClient client = new AiClient(AiConfig.getEndpoint(appContext),
                            AiConfig.getApiKey(appContext), AiConfig.getModel(appContext));
                    result = client.summarize(text);
                } catch (Exception e) {
                    Log.w(TAG, "remote summarization failed, fallback to local", e);
                    result = LocalSummarizer.summarize(text);
                }
                final AiResult finalResult = result;
                MAIN_HANDLER.post(new Runnable() {
                    public void run() {
                        callback.onResult(finalResult);
                    }
                });
            }
        });
    }
}
