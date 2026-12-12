import tempfile
import unittest
from pathlib import Path
from rudra_ai.assistant import RudraAssistant
from rudra_ai.config import RudraConfig
from rudra_ai.language import detect_language
from rudra_ai.memory import MemoryStore

class FakeProvider:
    def __init__(self): self.calls=[]
    def chat(self, messages):
        self.calls.append(messages)
        return "Sat Sri Akal ji! Main Rudra haan."

class RudraTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=str(Path(self.tmp.name)/"memory.db")
    def tearDown(self): self.tmp.cleanup()
    def test_language_detection(self):
        self.assertEqual(detect_language("ਸਤ ਸ੍ਰੀ ਅਕਾਲ"),"pa")
        self.assertEqual(detect_language("नमस्ते"),"hi")
        self.assertEqual(detect_language("hello world"),"en")
        self.assertEqual(detect_language("ki haal veere"),"pa-Latn")
    def test_memory_round_trip_and_delete(self):
        memory=MemoryStore(self.path)
        memory.add("user","I live in Amritsar")
        self.assertEqual(memory.recent()[0]["content"],"I live in Amritsar")
        memory.delete_all()
        self.assertEqual(memory.recent(),[])
    def test_memory_requires_approval(self):
        assistant=RudraAssistant(RudraConfig(memory_path=self.path),provider=FakeProvider())
        with self.assertRaises(PermissionError): assistant.remember("fact")
        assistant.remember("approved fact",approved=True)
        self.assertEqual(assistant.memory.recent()[0]["content"],"approved fact")
    def test_chat_and_history(self):
        provider=FakeProvider()
        assistant=RudraAssistant(RudraConfig(memory_path=self.path),provider=provider)
        result=assistant.chat("ਸਤ ਸ੍ਰੀ ਅਕਾਲ")
        self.assertEqual(result["language"],"pa")
        self.assertIn("Rudra",result["answer"])
        self.assertEqual(len(assistant.memory.recent()),2)
        self.assertEqual(provider.calls[0][-1]["content"],"ਸਤ ਸ੍ਰੀ ਅਕਾਲ")
    def test_empty_message_rejected(self):
        assistant=RudraAssistant(RudraConfig(memory_path=self.path),provider=FakeProvider())
        with self.assertRaises(ValueError): assistant.chat("  ")

if __name__ == "__main__": unittest.main()
