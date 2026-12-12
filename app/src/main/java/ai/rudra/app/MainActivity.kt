package ai.rudra.app

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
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
import java.util.Locale

class MainActivity : ComponentActivity(), TextToSpeech.OnInitListener {
    private var speechRecognizer: SpeechRecognizer? = null
    private var textToSpeech: TextToSpeech? = null
    private var ttsReady = false
    private var pendingVoiceStart: (() -> Unit)? = null

    private val microphonePermission = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { granted ->
        if (granted) pendingVoiceStart?.invoke()
        else voiceStatus?.invoke("Microphone permission was denied.")
        pendingVoiceStart = null
    }

    private var voiceStatus: ((String) -> Unit)? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        textToSpeech = TextToSpeech(this, this)
        setContent {
            RudraApp(
                onListen = { language, onText, onStatus ->
                    voiceStatus = onStatus
                    startVoiceInput(language, onText, onStatus)
                },
                onSpeak = { text, language, onStatus ->
                    speakReply(text, language, onStatus)
                }
            )
        }
    }

    override fun onInit(status: Int) {
        ttsReady = status == TextToSpeech.SUCCESS
        if (!ttsReady) voiceStatus?.invoke("Text-to-speech engine could not start.")
    }

    private fun startVoiceInput(
        languageTag: String,
        onText: (String) -> Unit,
        onStatus: (String) -> Unit
    ) {
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO)
            != PackageManager.PERMISSION_GRANTED
        ) {
            pendingVoiceStart = { startVoiceInput(languageTag, onText, onStatus) }
            microphonePermission.launch(Manifest.permission.RECORD_AUDIO)
            return
        }
        if (!SpeechRecognizer.isRecognitionAvailable(this)) {
            onStatus("No speech recognition service is installed on this device.")
            return
        }

        try {
            speechRecognizer?.destroy()
            speechRecognizer = SpeechRecognizer.createSpeechRecognizer(this).also { recognizer ->
                recognizer.setRecognitionListener(object : RecognitionListener {
                    override fun onReadyForSpeech(params: Bundle?) = onStatus("Listening…")
                    override fun onBeginningOfSpeech() = onStatus("Hearing your voice…")
                    override fun onRmsChanged(rmsdB: Float) = Unit
                    override fun onBufferReceived(buffer: ByteArray?) = Unit
                    override fun onEndOfSpeech() = onStatus("Processing speech…")
                    override fun onError(error: Int) {
                        onStatus("Voice recognition error ($error). Check language and offline speech settings.")
                    }
                    override fun onResults(results: Bundle?) {
                        val spoken = results
                            ?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)
                            ?.firstOrNull()
                        if (!spoken.isNullOrBlank()) {
                            onText(spoken)
                            onStatus("Voice captured.")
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

    private fun speakReply(text: String, languageTag: String, onStatus: (String) -> Unit) {
        val engine = textToSpeech
        if (!ttsReady || engine == null) {
            onStatus("Text-to-speech is not ready on this device.")
            return
        }
        val languageResult = engine.setLanguage(Locale.forLanguageTag(languageTag))
        if (languageResult == TextToSpeech.LANG_MISSING_DATA ||
            languageResult == TextToSpeech.LANG_NOT_SUPPORTED
        ) {
            onStatus("This voice is not installed. Install the language voice in Android settings.")
            return
        }
        engine.speak(text, TextToSpeech.QUEUE_FLUSH, null, "rudra_reply")
        onStatus("Speaking…")
    }

    override fun onDestroy() {
        speechRecognizer?.destroy()
        speechRecognizer = null
        textToSpeech?.stop()
        textToSpeech?.shutdown()
        textToSpeech = null
        super.onDestroy()
    }
}

@Composable
private fun RudraApp(
    onListen: (String, (String) -> Unit, (String) -> Unit) -> Unit,
    onSpeak: (String, String, (String) -> Unit) -> Unit
) {
    var prompt by remember { mutableStateOf("") }
    var status by remember { mutableStateOf("Voice input and spoken replies are available when supported by your Android speech services.") }
    var language by remember { mutableStateOf("pa-IN") }
    val messages = remember {
        mutableStateListOf("ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਰੁਦ੍ਰ ਹਾਂ। Ask me in Punjabi, Hindi or English.")
    }
    val lastReply = messages.lastOrNull { it.startsWith("Rudra:") }

    MaterialTheme {
        Surface(modifier = Modifier.fillMaxSize()) {
            Column(
                modifier = Modifier.fillMaxSize().padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Text("Rudra AI", style = MaterialTheme.typography.headlineLarge)
                Text("Punjabi-first • Private • Voice-enabled interface", style = MaterialTheme.typography.bodyMedium)
                Card(modifier = Modifier.fillMaxWidth()) {
                    Text(status, modifier = Modifier.padding(14.dp), style = MaterialTheme.typography.bodySmall)
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = { language = "pa-IN" }) { Text("ਪੰਜਾਬੀ") }
                    Button(onClick = { language = "hi-IN" }) { Text("हिन्दी") }
                    Button(onClick = { language = "en-IN" }) { Text("English") }
                }
                LazyColumn(
                    modifier = Modifier.weight(1f).fillMaxWidth(),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(messages) { message ->
                        Card(modifier = Modifier.fillMaxWidth()) {
                            Text(message, modifier = Modifier.padding(12.dp))
                        }
                    }
                }
                OutlinedTextField(
                    value = prompt,
                    onValueChange = { prompt = it },
                    modifier = Modifier.fillMaxWidth(),
                    label = { Text("Message Rudra") },
                    placeholder = { Text("ਆਪਣਾ ਸਵਾਲ ਲਿਖੋ…") }
                )
                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Button(onClick = {
                        onListen(language, { recognized -> prompt = recognized }, { status = it })
                    }) { Text("🎙 Speak") }
                    Button(onClick = {
                        val question = prompt.trim()
                        if (question.isNotEmpty()) {
                            messages.add("You: $question")
                            val reply = "Rudra: Local AI model is not connected in this build yet."
                            messages.add(reply)
                            prompt = ""
                            status = "Voice UI ready • Local inference integration pending"
                        }
                    }) { Text("Send") }
                }
                if (lastReply != null) {
                    Button(onClick = {
                        onSpeak(lastReply.removePrefix("Rudra:").trim(), language) { status = it }
                    }, modifier = Modifier.fillMaxWidth()) {
                        Text("🔊 Speak last reply")
                    }
                }
            }
        }
    }
}
