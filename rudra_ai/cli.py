import argparse
import json
from .assistant import RudraAssistant
from .config import RudraConfig
from .source_catalog import list_sources


def main():
    parser=argparse.ArgumentParser(description="Rudra Punjabi-first local AI assistant")
    parser.add_argument("--once",help="Send one prompt and exit")
    parser.add_argument("--add-file",help="Add a knowledge file after interactive approval")
    parser.add_argument("--source-id",help="Catalogue source ID for an external document")
    parser.add_argument("--source-title",help="Title of the source item")
    parser.add_argument("--source-url",help="URL of the source item")
    parser.add_argument("--licence",help="Exact item licence")
    parser.add_argument("--attribution",help="Creator or publisher attribution")
    parser.add_argument("--confirm-licence-reviewed",action="store_true",help="Confirm exact item licence review")
    parser.add_argument("--search-knowledge",help="Search the local knowledge library")
    parser.add_argument("--list-knowledge",action="store_true",help="List indexed knowledge files")
    parser.add_argument("--list-sources",action="store_true",help="List curated knowledge sources (metadata only)")
    parser.add_argument("--search-sources",help="Search curated knowledge sources by name or description")
    parser.add_argument("--discover-github-data",help="Search public GitHub repositories for dataset projects (metadata only)")
    parser.add_argument("--github-results",type=int,default=10,help="Maximum GitHub discovery results (1-20)")
    parser.add_argument("--backup-knowledge",help="Back up the local knowledge database to this path")
    parser.add_argument("--backup-memory",help="Back up the local memory database to this path")
    parser.add_argument("--list-training-datasets",action="store_true",help="List reviewed training dataset options")
    parser.add_argument("--download-indiccorp",help="Download a small IndicCorp v2 text sample to a local JSONL file")
    parser.add_argument("--language-split",default="pa_Guru",choices=["pa_Guru","hi_Deva","en"],help="IndicCorp language subset")
    parser.add_argument("--max-rows",type=int,default=5000,help="Maximum dataset rows to stage")
    parser.add_argument("--max-mb",type=int,default=20,help="Maximum staged dataset size in MiB")
    args=parser.parse_args()

    if args.discover_github_data:
        from .github_discovery import discover_github_datasets, GitHubDiscoveryError
        try:
            result=discover_github_datasets(args.discover_github_data,args.github_results)
        except GitHubDiscoveryError as exc:
            parser.error(str(exc))
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return

    if args.list_training_datasets:
        from .training_data import list_training_datasets
        for item in list_training_datasets():
            print(f"{item['id']} | {item['name']} | {item['task']} | {item.get('license', 'review required')}")
        print("Listing only; no data downloaded and no model trained.")
        return
    if args.download_indiccorp:
        language={"pa_Guru":"Punjabi","hi_Deva":"Hindi","en":"English"}[args.language_split]
        print(f"Dataset: AI4Bharat IndicCorp v2 ({language}, CC0-1.0)")
        print(f"Maximum: {args.max_rows} rows or {args.max_mb} MiB. This stages text only; it does not train Rudra.")
        confirm=input("Approve this public dataset download? Type DOWNLOAD: ")
        if confirm != "DOWNLOAD":
            print("Not downloaded.")
            return
        from .training_data import download_indiccorp_sample
        result=download_indiccorp_sample(args.download_indiccorp,args.language_split,args.max_rows,args.max_mb*1024*1024,approved=True)
        print(result)
        return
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
        print(assistant.knowledge.add_file(path.name,path.read_bytes(),approved=True,source_id=args.source_id,source_title=args.source_title,source_url=args.source_url,licence=args.licence,attribution=args.attribution,licence_reviewed=args.confirm_licence_reviewed)); return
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
