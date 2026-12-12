package ai.rudra.app

data class VoiceLanguage(val tag: String, val label: String)

object VoiceLanguages {
    val supported = listOf(
        VoiceLanguage("pa-IN", "ਪੰਜਾਬੀ"),
        VoiceLanguage("hi-IN", "हिन्दी"),
        VoiceLanguage("en-IN", "English")
    )

    fun isSupported(tag: String): Boolean = supported.any { it.tag == tag }

    fun resolve(tag: String): VoiceLanguage =
        supported.firstOrNull { it.tag == tag } ?: supported.first()
}
