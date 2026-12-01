package net.micode.notes.tool;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

/** {@link PhoneNumberMatcher} 的单元测试。 */
public class PhoneNumberMatcherTest {

    @Test
    public void normalizeRemovesSeparators() {
        assertEquals("13800138000", PhoneNumberMatcher.normalize("138-0013-8000"));
        assertEquals("13800138000", PhoneNumberMatcher.normalize(" 138 0013 8000 "));
        assertEquals("01088886666", PhoneNumberMatcher.normalize("(010) 8888-6666"));
    }

    @Test
    public void normalizeStripsChinaCountryCode() {
        assertEquals("13800138000", PhoneNumberMatcher.normalize("+86 13800138000"));
        assertEquals("13800138000", PhoneNumberMatcher.normalize("008613800138000"));
    }

    @Test
    public void normalizeHandlesNullAndEmpty() {
        assertEquals("", PhoneNumberMatcher.normalize(null));
        assertEquals("", PhoneNumberMatcher.normalize(""));
        assertEquals("", PhoneNumberMatcher.normalize("---"));
    }

    @Test
    public void matchesSameNumberInDifferentFormats() {
        assertTrue(PhoneNumberMatcher.matches("+86 138-0013-8000", "13800138000"));
        assertTrue(PhoneNumberMatcher.matches("0086 13800138000", "138 0013 8000"));
    }

    @Test
    public void doesNotMatchDifferentNumbers() {
        assertFalse(PhoneNumberMatcher.matches("13800138000", "13800138001"));
    }

    @Test
    public void doesNotMatchEmptyNumbers() {
        assertFalse(PhoneNumberMatcher.matches(null, "13800138000"));
        assertFalse(PhoneNumberMatcher.matches("", ""));
    }

    @Test
    public void keepsLocalNumberThatStartsWith86() {
        // 86 开头的 11 位本地号码不应被误当作国际区号
        assertEquals("86123456789", PhoneNumberMatcher.normalize("86123456789"));
    }
}
