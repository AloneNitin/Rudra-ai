package ai.rudra.app

import java.io.File
import java.security.MessageDigest

/**
 * Contract for a future on-device inference backend.
 * Implementations must run inference off the main thread and release native resources in close().
 */
interface LocalInferenceEngine : AutoCloseable {
    val isLoaded: Boolean
    suspend fun load(modelFile: File)
    suspend fun generate(prompt: String, systemInstruction: String? = null): String
    override fun close()
}

data class ModelAssetCheck(
    val accepted: Boolean,
    val reason: String,
    val sha256: String? = null,
    val sizeBytes: Long = 0L
)

/**
 * Validates a user-supplied GGUF file without loading model weights into memory.
 * A matching checksum proves file identity only; it does not prove licence or safety.
 */
object ModelAssetVerifier {
    const val MAX_MODEL_BYTES: Long = 1_350_000_000L

    fun inspect(
        modelFile: File,
        expectedSha256: String,
        maxBytes: Long = MAX_MODEL_BYTES
    ): ModelAssetCheck {
        if (!modelFile.exists() || !modelFile.isFile) {
            return ModelAssetCheck(false, "Model file is missing.")
        }
        if (!modelFile.name.endsWith(".gguf", ignoreCase = true)) {
            return ModelAssetCheck(false, "Only GGUF model files are accepted by this initial model path.")
        }
        if (maxBytes <= 0L || modelFile.length() <= 0L || modelFile.length() > maxBytes) {
            return ModelAssetCheck(false, "Model file is empty or exceeds the configured size limit.", sizeBytes = modelFile.length())
        }
        val expected = expectedSha256.trim().lowercase()
        if (!expected.matches(Regex("^[a-f0-9]{64}$"))) {
            return ModelAssetCheck(false, "A valid 64-character SHA-256 checksum is required.", sizeBytes = modelFile.length())
        }

        val digest = MessageDigest.getInstance("SHA-256")
        modelFile.inputStream().buffered().use { input ->
            val buffer = ByteArray(DEFAULT_BUFFER_SIZE)
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                digest.update(buffer, 0, count)
            }
        }
        val actual = digest.digest().joinToString("") { "%02x".format(it) }
        if (actual != expected) {
            return ModelAssetCheck(false, "Model checksum does not match the approved manifest.", actual, modelFile.length())
        }
        return ModelAssetCheck(true, "Model file checksum and size are valid.", actual, modelFile.length())
    }
}
