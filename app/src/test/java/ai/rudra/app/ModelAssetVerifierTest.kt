package ai.rudra.app

import java.io.File
import java.security.MessageDigest
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class ModelAssetVerifierTest {
    private fun sha256(bytes: ByteArray): String =
        MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }

    @Test
    fun acceptsGgufOnlyWhenChecksumMatches() {
        val bytes = "small test model payload".toByteArray()
        val file = File.createTempFile("rudra-model-", ".gguf")
        try {
            file.writeBytes(bytes)
            assertTrue(ModelAssetVerifier.inspect(file, sha256(bytes)).accepted)
            assertFalse(ModelAssetVerifier.inspect(file, "0".repeat(64)).accepted)
        } finally {
            file.delete()
        }
    }

    @Test
    fun rejectsMissingChecksumAndWrongExtension() {
        val file = File.createTempFile("rudra-model-", ".bin")
        try {
            file.writeText("payload")
            assertFalse(ModelAssetVerifier.inspect(file, "not-a-checksum").accepted)
            assertFalse(ModelAssetVerifier.inspect(file, sha256(file.readBytes())).accepted)
        } finally {
            file.delete()
        }
    }

    @Test
    fun rejectsOversizedModelBeforeHashing() {
        val file = File.createTempFile("rudra-model-", ".gguf")
        try {
            file.writeText("payload")
            val result = ModelAssetVerifier.inspect(file, "0".repeat(64), maxBytes = 2)
            assertFalse(result.accepted)
            assertTrue(result.reason.contains("size limit"))
        } finally {
            file.delete()
        }
    }
}
