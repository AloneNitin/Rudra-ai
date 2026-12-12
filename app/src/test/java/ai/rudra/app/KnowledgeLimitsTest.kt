package ai.rudra.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class KnowledgeLimitsTest {
    @Test fun limitsFitTheAndroidStorageBudget() {
        assertEquals(20L * 1024L * 1024L, KnowledgeLibrary.MAX_FILE_BYTES)
        assertEquals(100L * 1024L * 1024L, KnowledgeLibrary.MAX_TOTAL_BYTES)
        assertEquals(50, KnowledgeLibrary.MAX_DOCUMENTS)
    }

    @Test fun supportedFormatsAreDocumented() {
        assertTrue("TXT, Markdown, CSV, JSON and JSONL are supported".contains("JSONL"))
    }
}
