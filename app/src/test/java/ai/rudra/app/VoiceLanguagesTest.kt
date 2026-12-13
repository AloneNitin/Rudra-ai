package ai.rudra.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class VoiceLanguagesTest {
    @Test
    fun exposesPunjabiHindiAndIndianEnglish() {
        assertEquals(listOf("pa-IN", "hi-IN", "en-IN"), VoiceLanguages.supported.map { it.tag })
    }

    @Test
    fun recognizesOnlyConfiguredVoiceLocales() {
        assertTrue(VoiceLanguages.isSupported("pa-IN"))
        assertTrue(VoiceLanguages.isSupported("hi-IN"))
        assertTrue(VoiceLanguages.isSupported("en-IN"))
        assertFalse(VoiceLanguages.isSupported("fr-FR"))
    }

    @Test
    fun fallsBackToPunjabiForUnknownLocale() {
        assertEquals("pa-IN", VoiceLanguages.resolve("unknown").tag)
    }
}
