from pathlib import Path
from rag_system import SimpleRAG, SAMPLE_DOCUMENTS


def load_folder_documents(rag):
    folder = Path(".")
    files = list(folder.glob("*.pdf")) + list(folder.glob("*.txt")) + list(folder.glob("*.pptx"))
    if files:
        for f in files:
            try:
                rag.add_document(str(f))
            except Exception:
                pass
        return
    if rag.collection.count() == 0:
        for name, content in SAMPLE_DOCUMENTS.items():
            rag.add_text(content, source_name=f"{name}.txt")


def interactive_qa():
    rag = SimpleRAG(collection_name="demo_rag", chunk_size=500, chunk_overlap=50, use_ollama=True)
    load_folder_documents(rag)
    while True:
        user_input = input("🙋 Your question: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "quit":
            break
        if user_input.lower() == "clear":
            confirm = input("Are you sure you want to clear all documents? (yes/no): ")
            if confirm.lower() == "yes":
                rag.clear_collection()
            continue
        if user_input.lower() == "stats":
            rag.get_stats()
            continue
        try:
            rag.ask(user_input)
        except Exception:
            pass


def main():
    interactive_qa()


if __name__ == "__main__":
    main()
