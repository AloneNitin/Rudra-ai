import argparse
from .assistant import RudraAssistant
from .config import RudraConfig
from .source_catalog import list_sources

def main():
    parser=argparse.ArgumentParser(description="Rudra Punjabi-first local AI assistant")
    parser.add_argument("--once",help="Send one prompt and exit")
    parser.add_argument("--add-file",help="Add a knowledge file after interactive approval")
    parser.add_argument("--search-knowledge",help="Search the local knowledge library")
    parser.add_argument("--list-knowledge",action="store_true",help="List indexed knowledge files")
    parser.add_argument("--list-sources",action="store_true",help="List curated knowledge sources (metadata only)")
    parser.add_argument("--search-sources",help="Search curated knowledge sources by name or description")
    parser.add_argument("--backup-knowledge",help="Back up the local knowledge database to this path")
    parser.add_argument("--backup-memory",help="Back up the local memory database to this path")
    args=parser.parse_args()
    assistant=RudraAssistant(RudraConfig.from_env())
    if args.list_sources or args.search_sources:
        for item in list_sources(query=args.search_sources):
            print(f"{item['id']} | {item['name']} | {item['category']} | {item['status']} | {item['licence']}")
        print("Catalogue only: no source content was downloaded or indexed.")
        return
    if args.add_file:
        confirm=input(f"Approve indexing {args.add_file} into local Rudra knowledge? Type ADD: ")
        if confirm!="ADD": print("Not added."); return
        from pathlib import Path
        path=Path(args.add_file)
        print(assistant.knowledge.add_file(path.name,path.read_bytes(),approved=True)); return
    if args.search_knowledge:
        for item in assistant.knowledge.search(args.search_knowledge):
            page=f", page {item['page']}" if item["page"] else ""
            print(f"Source: {item['document']}{page}\n{item['content']}\n")
        return
    if args.list_knowledge:
        for item in assistant.knowledge.list_documents(): print(item)
        return
    if args.backup_knowledge:
        print("Knowledge backup:",assistant.knowledge.backup(args.backup_knowledge)); return
    if args.backup_memory:
        print("Memory backup:",assistant.memory.backup(args.backup_memory)); return
    if args.once:
        print(assistant.chat(args.once)["answer"]); return
    print("ਸਤ ਸ੍ਰੀ ਅਕਾਲ! Rudra ready. Type /exit to quit, /forget to clear memory.")
    while True:
        try:
            message=input("You: ").strip()
            if message=="/exit": break
            if message=="/forget":
                confirm=input("Delete all saved memory? Type DELETE: ")
                if confirm=="DELETE": assistant.forget(); print("Memory cleared.")
                continue
            if message: print("Rudra:",assistant.chat(message)["answer"])
        except (KeyboardInterrupt,EOFError):
            print("\nSat Sri Akal!"); break
        except Exception as exc: print(f"Rudra error: {exc}")

if __name__=="__main__": main()
