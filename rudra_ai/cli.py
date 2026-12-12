import argparse
from .assistant import RudraAssistant
from .config import RudraConfig

def main():
    parser = argparse.ArgumentParser(description="Rudra Punjabi-first AI assistant")
    parser.add_argument("--once", help="Send one prompt and exit")
    args = parser.parse_args()
    assistant = RudraAssistant(RudraConfig.from_env())
    if args.once:
        print(assistant.chat(args.once)["answer"])
        return
    print("ਸਤ ਸ੍ਰੀ ਅਕਾਲ! Rudra ready. Type /exit to quit, /forget to clear memory.")
    while True:
        try:
            message = input("You: ").strip()
            if message == "/exit": break
            if message == "/forget":
                confirm = input("Delete all saved memory? Type DELETE: ")
                if confirm == "DELETE": assistant.forget(); print("Memory cleared.")
                continue
            if message:
                print("Rudra:", assistant.chat(message)["answer"])
        except (KeyboardInterrupt, EOFError):
            print("\nSat Sri Akal!"); break
        except Exception as exc:
            print(f"Rudra error: {exc}")

if __name__ == "__main__": main()
