package ai.rudra.app

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import android.speech.tts.UtteranceProgressListener
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.lifecycle.lifecycleScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.util.Locale

class MainActivity : ComponentActivity(), TextToSpeech.OnInitListener {
    private var speechRecognizer: SpeechRecognizer? = null
    private var textToSpeech: TextToSpeech? = null
    private var ttsReady = false
    private var pendingVoiceStart: (() -> Unit)? = null
    private var voiceStatus: ((String) -> Unit)? = null
    private lateinit var knowledgeLibrary: KnowledgeLibrary
    private var knowledgeDocuments by mutableStateOf<List<KnowledgeDocument>>(emptyList())
    private var knowledgeStatus by mutableStateOf("Knowledge stays in this app's private storage.")

    private val knowledgePicker = registerForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            lifecycleScope.launch {
                knowledgeStatus = "Importing selected file…"
                val result = withContext(Dispatchers.IO) { knowledgeLibrary.import(uri) }
                knowledgeDocuments = knowledgeLibrary.list()
                knowledgeStatus = result
            }
        }
    }

    private val microphonePermission = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) pendingVoiceStart?.invoke()
        else voiceStatus?.invoke("Microphone permission was denied. You can still type messages.")
        pendingVoiceStart = null
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        knowledgeLibrary = KnowledgeLibrary(this)
        knowledgeDocuments = knowledgeLibrary.list()
        textToSpeech = TextToSpeech(this, this)
        setContent {
            RudraApp(
                knowledgeDocuments = knowledgeDocuments,
                knowledgeStatus = knowledgeStatus,
                onImportKnowledge = {
                    knowledgePicker.launch(arrayOf(
                        "text/plain", "text/markdown", "text/csv", "application/json",
                        "application/x-ndjson", "application/jsonl", "*/*"
                    ))
                },
                onSearchKnowledge = { query -> knowledgeLibrary.search(query) },
                onListen = { language, onText, onStatus ->
                    voiceStatus = onStatus
                    startVoiceInput(language, onText, onStatus)
                },
                onStopListening = { stopVoiceInput() },
                onSpeak = { text, language, onStatus -> speakReply(text, language, onStatus) },
                onStopSpeaking = { stopSpeaking() }
            )
        }
    }

    override fun onInit(status: Int) {
        ttsReady = status == TextToSpeech.SUCCESS
        textToSpeech?.setOnUtteranceProgressListener(object : UtteranceProgressListener() {
            override fun onStart(utteranceId: String?) { runOnUiThread { voiceStatus?.invoke("Speaking…") } }
            override fun onDone(utteranceId: String?) { runOnUiThread { voiceStatus?.invoke("Finished speaking.") } }
            @Deprecated("Deprecated by Android")
            override fun onError(utteranceId: String?) { runOnUiThread { voiceStatus?.invoke("Speech output failed.") } }
            override fun onError(utteranceId: String?, errorCode: Int) {
                runOnUiThread { voiceStatus?.invoke("Speech output failed (code $errorCode).") }
            }
        })
        if (!ttsReady) voiceStatus?.invoke("Text-to-speech engine could not start.")
    }

    private fun startVoiceInput(languageTag: String, onText: (String) -> Unit, onStatus: (String) -> Unit) {
        if (!VoiceLanguages.isSupported(languageTag)) {
            onStatus("Choose Punjabi, Hindi or English before speaking.")
            return
        }
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            pendingVoiceStart = { startVoiceInput(languageTag, onText, onStatus) }
            microphonePermission.launch(Manifest.permission.RECORD_AUDIO)
            return
        }
        if (!SpeechRecognizer.isRecognitionAvailable(this)) {
            onStatus("No speech recognition service is installed. You can type instead.")
            return
        }
        try {
            speechRecognizer?.cancel()
            speechRecognizer?.destroy()
            speechRecognizer = SpeechRecognizer.createSpeechRecognizer(this).also { recognizer ->
                recognizer.setRecognitionListener(object : RecognitionListener {
                    override fun onReadyForSpeech(params: Bundle?) = onStatus("Listening…")
                    override fun onBeginningOfSpeech() = onStatus("Hearing your voice…")
                    override fun onRmsChanged(rmsdB: Float) = Unit
                    override fun onBufferReceived(buffer: ByteArray?) = Unit
                    override fun onEndOfSpeech() = onStatus("Processing speech…")
                    override fun onError(error: Int) {
                        val message = when (error) {
                            SpeechRecognizer.ERROR_AUDIO -> "Microphone audio error. Try again."
                            SpeechRecognizer.ERROR_CLIENT -> "Voice input was cancelled or unavailable."
                            SpeechRecognizer.ERROR_INSUFFICIENT_PERMISSIONS -> "Microphone permission is required."
                            SpeechRecognizer.ERROR_NETWORK, SpeechRecognizer.ERROR_NETWORK_TIMEOUT -> "Speech service needs a network connection or offline language pack."
                            SpeechRecognizer.ERROR_NO_MATCH, SpeechRecognizer.ERROR_SPEECH_TIMEOUT -> "No speech detected. Please try again."
                            SpeechRecognizer.ERROR_RECOGNIZER_BUSY -> "Voice recognition is busy. Try again shortly."
                            else -> "Voice recognition failed (code $error)."
                        }
                        onStatus(message)
                    }
                    override fun onResults(results: Bundle?) {
                        val spoken = results?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull()
                        if (!spoken.isNullOrBlank()) {
                            onText(spoken)
                            onStatus("Voice captured. Review the text before sending.")
                        } else onStatus("No speech was recognized. Please try again.")
                    }
                    override fun onPartialResults(partialResults: Bundle?) = Unit
                    override fun onEvent(eventType: Int, params: Bundle?) = Unit
                })
                val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
                    putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                    putExtra(RecognizerIntent.EXTRA_LANGUAGE, languageTag)
                    putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, languageTag)
                    putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE, true)
                    putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, false)
                    putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1)
                }
                recognizer.startListening(intent)
            }
        } catch (_: Exception) {
            onStatus("Could not start speech recognition. Check the device speech service.")
        }
    }

    private fun stopVoiceInput() {
        speechRecognizer?.stopListening()
        voiceStatus?.invoke("Stopped listening.")
    }

    private fun speakReply(text: String, languageTag: String, onStatus: (String) -> Unit) {
        if (!VoiceLanguages.isSupported(languageTag)) {
            onStatus("Choose Punjabi, Hindi or English for voice output.")
            return
        }
        val engine = textToSpeech
        if (!ttsReady || engine == null) {
            onStatus("Text-to-speech is not ready on this device.")
            return
        }
        val result = engine.setLanguage(Locale.forLanguageTag(languageTag))
        if (result == TextToSpeech.LANG_MISSING_DATA || result == TextToSpeech.LANG_NOT_SUPPORTED) {
            onStatus("This voice is not installed. Install the language voice in Android settings.")
            return
        }
        if (result == TextToSpeech.LANG_AVAILABLE || result == TextToSpeech.LANG_COUNTRY_AVAILABLE || result == TextToSpeech.LANG_COUNTRY_VAR_AVAILABLE) {
            engine.speak(text, TextToSpeech.QUEUE_FLUSH, null, "rudra_reply")
            onStatus("Preparing voice reply…")
        }
    }

    private fun stopSpeaking() {
        textToSpeech?.stop()
        voiceStatus?.invoke("Speech stopped.")
    }

    override fun onDestroy() {
        speechRecognizer?.cancel()
        speechRecognizer?.destroy()
        speechRecognizer = null
        textToSpeech?.stop()
        textToSpeech?.shutdown()
        textToSpeech = null
        pendingVoiceStart = null
        voiceStatus = null
        super.onDestroy()
    }
}

@Composable
private fun RudraApp(
    knowledgeDocuments: List<KnowledgeDocument>,
    knowledgeStatus: String,
    onImportKnowledge: () -> Unit,
    onSearchKnowledge: (String) -> List<KnowledgeHit>,
    onListen: (String, (String) -> Unit, (String) -> Unit) -> Unit,
    onStopListening: () -> Unit,
    onSpeak: (String, String, (String) -> Unit) -> Unit,
    onStopSpeaking: () -> Unit
) {
    val scope = rememberCoroutineScope()
    var prompt by remember { mutableStateOf("") }
    var status by remember { mutableStateOf("Private voice assistant • Punjabi, Hindi and English") }
    var language by remember { mutableStateOf(VoiceLanguages.supported.first().tag) }
    var knowledgeQuery by remember { mutableStateOf("") }
    var knowledgeHits by remember { mutableStateOf(emptyList<KnowledgeHit>()) }
    var selectedTab by remember { mutableStateOf("Chat") }
    val messages = remember {
        mutableStateListOf("ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਰੁਦ੍ਰ ਹਾਂ। Ask me anything in Punjabi, Hindi or English.")
    }
    val lastReply = messages.lastOrNull { it.startsWith("Rudra:") }
    val suggestions = listOf("Explain a difficult topic", "Write something for me", "Help me learn Punjabi", "Summarise my documents")
    val ink = androidx.compose.ui.graphics.Color(0xFF172033)
    val muted = androidx.compose.ui.graphics.Color(0xFF68748A)
    val accent = androidx.compose.ui.graphics.Color(0xFF6658D3)
    val canvas = androidx.compose.ui.graphics.Color(0xFFF5F6FA)

    MaterialTheme(
        colorScheme = androidx.compose.material3.lightColorScheme(
            primary = accent,
            onPrimary = androidx.compose.ui.graphics.Color.White,
            background = canvas,
            surface = androidx.compose.ui.graphics.Color.White,
            onSurface = ink
        )
    ) {
        Surface(modifier = Modifier.fillMaxSize(), color = canvas) {
            Column(
                modifier = Modifier.fillMaxSize().padding(horizontal = 16.dp, vertical = 10.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Row(
                    modifier = Modifier.fillMaxWidth().padding(vertical = 5.dp),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        Text("RUDRA", style = MaterialTheme.typography.labelLarge, color = accent)
                        Text("Your AI companion", style = MaterialTheme.typography.titleLarge, color = ink)
                    }
                    Card(shape = androidx.compose.foundation.shape.RoundedCornerShape(18.dp)) {
                        Text("✦  AI", modifier = Modifier.padding(horizontal = 14.dp, vertical = 9.dp), color = accent)
                    }
                }
                Text(status, style = MaterialTheme.typography.bodySmall, color = muted)
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    VoiceLanguages.supported.forEach { voice ->
                        androidx.compose.material3.FilterChip(
                            selected = language == voice.tag,
                            onClick = { language = voice.tag },
                            label = { Text(voice.label) }
                        )
                    }
                }

                when (selectedTab) {
                    "Chat" -> {
                        if (messages.size == 1) {
                            Column(
                                modifier = Modifier.weight(1f).fillMaxWidth(),
                                verticalArrangement = Arrangement.Center
                            ) {
                                Text("ਸਤ ਸ੍ਰੀ ਅਕਾਲ 👋", style = MaterialTheme.typography.headlineMedium, color = ink)
                                Text("What would you like to explore today?", style = MaterialTheme.typography.titleMedium, color = muted)
                                androidx.compose.foundation.layout.Spacer(Modifier.padding(8.dp))
                                suggestions.forEach { suggestion ->
                                    Card(
                                        modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp).clickable(onClick = { prompt = suggestion }),
                                        shape = androidx.compose.foundation.shape.RoundedCornerShape(18.dp)
                                    ) {
                                            Text("✧   $suggestion", modifier = Modifier.fillMaxWidth().padding(16.dp), color = ink)
                                        }
                                    }
                                }
                            }
                        } else {
                            LazyColumn(
                                modifier = Modifier.weight(1f).fillMaxWidth(),
                                verticalArrangement = Arrangement.spacedBy(9.dp)
                            ) {
                                items(messages) { message ->
                                    val isUser = message.startsWith("You:")
                                    Row(
                                        modifier = Modifier.fillMaxWidth(),
                                        horizontalArrangement = if (isUser) Arrangement.End else Arrangement.Start
                                    ) {
                                        Card(
                                            modifier = Modifier.fillMaxWidth(if (isUser) 0.88f else 1f),
                                            shape = androidx.compose.foundation.shape.RoundedCornerShape(18.dp),
                                            colors = androidx.compose.material3.CardDefaults.cardColors(
                                                containerColor = if (isUser) androidx.compose.ui.graphics.Color(0xFFEAE8FF) else androidx.compose.ui.graphics.Color.White
                                            )
                                        ) {
                                            Text(
                                                message.removePrefix("You: ").removePrefix("Rudra: "),
                                                modifier = Modifier.padding(14.dp),
                                                color = ink
                                            )
                                        }
                                    }
                                }
                            }
                        }
                        if (lastReply != null) {
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                androidx.compose.material3.OutlinedButton(onClick = {
                                    onSpeak(lastReply.removePrefix("Rudra:").trim(), language) { status = it }
                                }) { Text("🔊 Read aloud") }
                                androidx.compose.material3.OutlinedButton(onClick = onStopSpeaking) { Text("Stop voice") }
                            }
                        }
                    }
                    "Explore" -> {
                        Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text("Explore with Rudra", style = MaterialTheme.typography.headlineSmall, color = ink)
                            Text("Choose a starting point. Rudra will be honest when a feature or model is not available.", color = muted)
                            suggestions.forEach { item ->
                                Card(
                                    shape = androidx.compose.foundation.shape.RoundedCornerShape(18.dp),
                                    modifier = Modifier.fillMaxWidth().clickable(onClick = { selectedTab = "Chat"; prompt = item })
                                ) {
                                    Text("✦   $item", modifier = Modifier.fillMaxWidth().padding(17.dp), color = ink)
                                }
                            }
                            Card(shape = androidx.compose.foundation.shape.RoundedCornerShape(18.dp)) {
                                Column(Modifier.padding(16.dp)) {
                                    Text("Voice chat", style = MaterialTheme.typography.titleMedium, color = ink)
                                    Text("Speak in Punjabi, Hindi or English using the speech services installed on your Android phone.", color = muted)
                                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                        Button(onClick = { selectedTab = "Chat"; onListen(language, { prompt = it }, { status = it }) }) { Text("🎙 Start") }
                                        androidx.compose.material3.OutlinedButton(onClick = onStopListening) { Text("Stop") }
                                    }
                                }
                            }
                        }
                    }
                    "Library" -> {
                        Column(modifier = Modifier.weight(1f).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                            Text("Your private knowledge", style = MaterialTheme.typography.headlineSmall, color = ink)
                            Text("${knowledgeDocuments.size} / 50 files • Stored on this device", color = muted)
                            Button(onClick = onImportKnowledge) { Text("＋ Add documents") }
                            Text(knowledgeStatus, style = MaterialTheme.typography.bodySmall, color = muted)
                            OutlinedTextField(
                                value = knowledgeQuery, onValueChange = { knowledgeQuery = it },
                                modifier = Modifier.fillMaxWidth(), label = { Text("Search your files") },
                                shape = androidx.compose.foundation.shape.RoundedCornerShape(16.dp)
                            )
                            Button(onClick = {
                                val query = knowledgeQuery
                                scope.launch { knowledgeHits = withContext(Dispatchers.IO) { onSearchKnowledge(query) } }
                            }) { Text("Search library") }
                            LazyColumn(verticalArrangement = Arrangement.spacedBy(7.dp)) {
                                items(knowledgeHits) { hit ->
                                    Card(shape = androidx.compose.foundation.shape.RoundedCornerShape(14.dp)) {
                                        Column(Modifier.padding(12.dp)) {
                                            Text(hit.document, style = MaterialTheme.typography.labelLarge, color = accent)
                                            Text("Line ${hit.line}", style = MaterialTheme.typography.labelSmall, color = muted)
                                            Text(hit.excerpt, color = ink)
                                        }
                                    }
                                }
                                items(knowledgeDocuments) { document ->
                                    Text("📄  ${document.title}", color = muted)
                                }
                            }
                        }
                    }
                    else -> {
                        Column(modifier = Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text("Rudra settings", style = MaterialTheme.typography.headlineSmall, color = ink)
                            Card(shape = androidx.compose.foundation.shape.RoundedCornerShape(18.dp)) {
                                Column(Modifier.padding(16.dp)) {
                                    Text("Privacy first", style = MaterialTheme.typography.titleMedium, color = ink)
                                    Text("Your imported documents remain in this app's private storage. No automatic upload or model training.", color = muted)
                                }
                            }
                            Card(shape = androidx.compose.foundation.shape.RoundedCornerShape(18.dp)) {
                                Column(Modifier.padding(16.dp)) {
                                    Text("Current capability", style = MaterialTheme.typography.titleMedium, color = ink)
                                    Text("Document search and Android voice services are available. A local generative AI model is not connected yet.", color = muted)
                                }
                            }
                            Text("Selected language: $language", color = muted)
                        }
                    }
                }

                if (selectedTab == "Chat") {
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalAlignment = androidx.compose.ui.Alignment.CenterVertically
                    ) {
                        androidx.compose.material3.OutlinedTextField(
                            value = prompt, onValueChange = { prompt = it },
                            modifier = Modifier.weight(1f),
                            placeholder = { Text("Ask Rudra anything…") },
                            shape = androidx.compose.foundation.shape.RoundedCornerShape(22.dp),
                            maxLines = 4
                        )
                        Button(onClick = {
                            onListen(language, { prompt = it }, { status = it })
                        }) { Text("🎙") }
                        Button(onClick = {
                            val question = prompt.trim()
                            if (question.isNotEmpty()) {
                                messages.add("You: $question")
                                prompt = ""
                                scope.launch {
                                    val matches = withContext(Dispatchers.IO) { onSearchKnowledge(question) }
                                    if (matches.isEmpty()) {
                                        messages.add("Rudra: I cannot generate an answer yet because the local AI model is not connected. You can still search your private library.")
                                    } else {
                                        messages.add("Rudra: I found matching passages in your files. These are retrieved excerpts, not a generated answer.")
                                        matches.forEach { hit -> messages.add("Source: ${hit.document}, line ${hit.line}\n${hit.excerpt}") }
                                    }
                                }
                            }
                        }) { Text("↑") }
                    }
                }

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceAround
                ) {
                    listOf("Chat", "Explore", "Library", "Profile").forEach { tab ->
                        androidx.compose.material3.TextButton(onClick = { selectedTab = tab }) {
                            Text(
                                text = (if (selectedTab == tab) "● " else "") + when (tab) {
                                    "Chat" -> "⌂ Chat"
                                    "Explore" -> "✧ Explore"
                                    "Library" -> "▤ Library"
                                    else -> "◉ Profile"
                                },
                                color = if (selectedTab == tab) accent else muted
                            )
                        }
                    }
                }
            }
        }
    }
}
