package ai.rudra.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.Button
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { RudraApp() }
    }
}

@Composable
private fun RudraApp() {
    var prompt by remember { mutableStateOf("") }
    var status by remember { mutableStateOf("Android interface shell — local model integration pending.") }
    val messages = remember { mutableStateListOf("ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਮੈਂ ਰੁਦ੍ਰ ਹਾਂ। Ask me in Punjabi, Hindi or English.") }

    MaterialTheme {
        Surface(modifier = Modifier.fillMaxSize()) {
            Column(
                modifier = Modifier.fillMaxSize().padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                Text("Rudra AI", style = MaterialTheme.typography.headlineLarge)
                Text("Punjabi-first • Private • Local inference in progress", style = MaterialTheme.typography.bodyMedium)
                Card(modifier = Modifier.fillMaxWidth()) {
                    Text(status, modifier = Modifier.padding(14.dp), style = MaterialTheme.typography.bodySmall)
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
                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                    Button(onClick = {
                        val question = prompt.trim()
                        if (question.isNotEmpty()) {
                            messages.add("You: $question")
                            messages.add("Rudra: Local AI model is not connected in this build yet.")
                            prompt = ""
                            status = "UI ready • Inference integration pending"
                        }
                    }) { Text("Send") }
                }
            }
        }
    }
}
