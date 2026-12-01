/*
 * Copyright (c) 2010-2011, The MiCode Open Source Community (www.micode.net)
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *        http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

package net.micode.notes.tool;

/**
 * 电话号码归一化与比较工具。
 *
 * <p>原实现依赖 SQLite 的 {@code PHONE_NUMBERS_EQUAL()} 函数，该函数只有 Android 的
 * {@code SQLiteDatabase} 才注册，通过 {@code ContentResolver} 查询时并不存在；同时原查询
 * 只传了两个占位符却给了三个参数。这里改为先在 Java 层归一化号码，再用游标逐条比较，
 * 既修复了崩溃，也能正确处理 {@code +86}、空格、短横线等常见写法。</p>
 *
 * <p>本类不依赖 Android API，可在 JVM 单元测试中直接验证。</p>
 */
public final class PhoneNumberMatcher {
    /** 中国大陆的国际区号。 */
    private static final String COUNTRY_CODE_CN = "86";

    private PhoneNumberMatcher() {
    }

    /**
     * 归一化电话号码：只保留数字，去掉空白、括号、短横线，统一去掉国际前缀。
     *
     * @param number 原始号码，可为 {@code null}
     * @return 归一化后的号码；输入为空时返回空串
     */
    public static String normalize(String number) {
        if (number == null) {
            return "";
        }
        StringBuilder digits = new StringBuilder(number.length());
        for (int i = 0; i < number.length(); i++) {
            char c = number.charAt(i);
            if (c >= '0' && c <= '9') {
                digits.append(c);
            }
        }
        String result = digits.toString();
        // 去掉国际拨号前缀 00
        if (result.startsWith("00")) {
            result = result.substring(2);
        }
        // 去掉中国大陆区号 86，例如 +8613800138000 与 13800138000 视为同一号码
        if (result.length() > 11 && result.startsWith(COUNTRY_CODE_CN)) {
            String withoutCode = result.substring(COUNTRY_CODE_CN.length());
            if (withoutCode.length() == 11) {
                result = withoutCode;
            }
        }
        return result;
    }

    /**
     * 判断两个号码是否指向同一个电话。
     *
     * @return 两者归一化后非空且相等时返回 {@code true}
     */
    public static boolean matches(String first, String second) {
        String a = normalize(first);
        String b = normalize(second);
        return a.length() > 0 && a.equals(b);
    }
}
