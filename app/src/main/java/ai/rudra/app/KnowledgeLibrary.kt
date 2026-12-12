package ai.rudra.app

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

data class KnowledgeDocument(
    val id: String,
    val title: String,
    val sizeBytes: Long,
    val lineCount: Int,
    val sha256: String,
    val importedAt: String
)

data class KnowledgeHit(
    val document: String,
    val line: Int,
    val excerpt: String,
    val score: Int
)

/**
 * Small, private, on-device text library. Files are copied into app-private
 * storage; no network access or model training is performed.
 */
class KnowledgeLibrary(context: Context) {
    private val directory = File(context.filesDir, "knowledge").apply { mkdirs() }

    companion object {
        const val MAX_FILE_BYTES = 20L * 1024L * 1024L
        const val MAX_TOTAL_BYTES = 100L * 1024L * 1024L
        const val MAX_DOCUMENTS = 50
        private val SUPPORTED = setOf("txt", "md", "markdown", "csv", "json", "jsonl", "ndjson")
        private val TEXT_KEYS = listOf(
            "text", "content", "sentence", "document", "prompt", "question",
            "instruction", "input", "response", "answer", "output"
        )
    }

    fun import(uri: Uri): String {
        val resolver = directoryContextResolver ?: return "Knowledge storage is unavailable."
        return try {
            val title = displayName(resolver, uri)
            val extension = title.substringAfterLast('.', "").lowercase(Locale.ROOT)
            if (extension !in SUPPORTED) {
                return "Unsupported file. Choose TXT, Markdown, CSV, JSON or JSONL."
            }
            val raw = resolver.openInputStream(uri)?.use { input ->
                val output = java.io.ByteArrayOutputStream()
                val buffer = ByteArray(8192)
                var total = 0L
                while (true) {
                    val read = input.read(buffer)
                    if (read < 0) break
                    total += read
                    if (total > MAX_FILE_BYTES) {
                        return "File is larger than the 20 MiB import limit."
                    }
                    output.write(buffer, 0, read)
                }
                output.toByteArray()
            } ?: return "Could not read the selected file."
            if (raw.isEmpty()) return "The selected file is empty."
            val text = raw.toString(Charsets.UTF_8)
            val extracted = if (extension == "jsonl" || extension == "ndjson") {
                extractJsonLines(text)
            } else if (extension == "json") {
                extractJsonDocument(text)
            } else text
            if (extracted.isBlank()) {
                return "No readable text was found. Dataset manifests are metadata, not training examples."
            }
            val clean = extracted.replace("\u0000", "").trim()
            val cleanBytes = clean.toByteArray(Charsets.UTF_8)
            if (cleanBytes.size > MAX_FILE_BYTES) return "Extracted text exceeds the 20 MiB limit."
            val existing = directory.listFiles()?.filter { it.extension == "txt" } ?: emptyList()
            val currentTotal = existing.sumOf { it.length() }
            if (existing.size >= MAX_DOCUMENTS) return "Knowledge library is full (maximum 50 documents)."
            if (currentTotal + cleanBytes.size > MAX_TOTAL_BYTES) {
                return "Knowledge library would exceed its 100 MiB storage limit."
            }
            val hash = sha256(raw)
            val dataFile = File(directory, "$hash.txt")
            val metadataFile = File(directory, "$hash.json")
            if (dataFile.exists()) return "This file is already in your knowledge library."
            val temp = File(directory, "$hash.tmp")
            temp.writeBytes(cleanBytes)
            if (!temp.renameTo(dataFile)) {
                temp.delete()
                return "Could not safely save the imported file."
            }
            val date = SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.ROOT).format(Date())
            val lineCount = clean.count { it == '\n' } + 1
            val metadata = JSONObject().apply {
                put("id", hash)
                put("title", title.take(180))
                put("sizeBytes", cleanBytes.size)
                put("lineCount", lineCount)
                put("sha256", hash)
                put("importedAt", date)
                put("origin", "user-selected local file")
                put("trainingPerformed", false)
            }
            metadataFile.writeText(metadata.toString(), Charsets.UTF_8)
            "Imported $title ($lineCount lines) into private on-device knowledge. No model training was performed."
        } catch (_: SecurityException) {
            "Android did not grant access to this file. Please select it again."
        } catch (_: Exception) {
            "Import failed. The original file was not changed."
        }
    }

    fun list(): List<KnowledgeDocument> {
        return (directory.listFiles()?.filter { it.extension == "json" } ?: emptyList())
            .mapNotNull { file ->
                try {
                    val json = JSONObject(file.readText(Charsets.UTF_8))
                    KnowledgeDocument(
                        id = json.getString("id"),
                        title = json.getString("title"),
                        sizeBytes = json.getLong("sizeBytes"),
                        lineCount = json.getInt("lineCount"),
                        sha256 = json.getString("sha256"),
                        importedAt = json.getString("importedAt")
                    )
                } catch (_: Exception) { null }
            }.sortedByDescending { it.importedAt }
    }

    fun search(query: String, limit: Int = 5): List<KnowledgeHit> {
        val terms = query.lowercase(Locale.ROOT)
            .split(Regex("[^\\p{L}\\p{N}]+"))
            .filter { it.length >= 2 }
            .distinct()
            .take(12)
        if (terms.isEmpty()) return emptyList()
        val hits = mutableListOf<KnowledgeHit>()
        for (document in list()) {
            val file = File(directory, "${document.id}.txt")
            if (!file.isFile) continue
            file.useLines(Charsets.UTF_8) { lines ->
                lines.forEachIndexed { index, line ->
                    val lower = line.lowercase(Locale.ROOT)
                    val score = terms.sumOf { term -> if (lower.contains(term)) 1 else 0 }
                    if (score > 0) {
                        val excerpt = if (line.length > 260) line.take(257) + "…" else line
                        hits.add(KnowledgeHit(document.title, index + 1, excerpt, score))
                    }
                }
            }
        }
        return hits.sortedWith(compareByDescending<KnowledgeHit> { it.score }.thenBy { it.document })
            .take(limit)
    }

    private fun displayName(resolver: android.content.ContentResolver, uri: Uri): String {
        resolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
            if (cursor.moveToFirst()) {
                val index = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                if (index >= 0) return cursor.getString(index) ?: "imported-file.txt"
            }
        }
        return uri.lastPathSegment?.substringAfterLast('/') ?: "imported-file.txt"
    }

    private fun extractJsonLines(input: String): String {
        val output = StringBuilder()
        input.lineSequence().take(200_000).forEachIndexed { index, row ->
            if (row.isBlank()) return@forEachIndexed
            if (row.length > 200_000) return@forEachIndexed
            try {
                val json = JSONObject(row)
                val values = TEXT_KEYS.mapNotNull { key ->
                    val value = json.opt(key)
                    when (value) {
                        is String -> value.takeIf { it.isNotBlank() }?.let { "$key: $it" }
                        is Number, is Boolean -> "$key: $value"
                        else -> null
                    }
                }
                if (values.isNotEmpty()) {
                    output.append(values.joinToString(" | ")).append('\n')
                }
            } catch (_: Exception) {
                // Skip malformed JSONL rows instead of indexing arbitrary payloads.
            }
            if (output.length > MAX_FILE_BYTES) throw IllegalArgumentException("Extracted data too large")
        }
        return output.toString()
    }

    private fun extractJsonDocument(input: String): String {
        val json = JSONObject(input)
        val values = TEXT_KEYS.mapNotNull { key ->
            val value = json.opt(key)
            if (value is String && value.isNotBlank()) "$key: $value" else null
        }
        return values.joinToString("\n")
    }

    private fun sha256(bytes: ByteArray): String =
        MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }

    // Set by the owning Activity immediately after construction.
    var directoryContextResolver: android.content.ContentResolver? = null
}
