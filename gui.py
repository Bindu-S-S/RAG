import tkinter as tk
from tkinter import scrolledtext
from pathlib import Path
from queue import Queue
import threading
from rag_system import SimpleRAG, SAMPLE_DOCUMENTS


def load_folder_documents(rag):
    folder = Path(".")
    files = list(folder.glob("*.pdf")) + list(folder.glob("*.txt")) + list(folder.glob("*.pptx"))
    ignore_names = {".env", ".env.template", ".gitignore", "requirements.txt", "load_my_docs.py", "gui.py"}
    files = [f for f in files if not f.name.startswith("~$") and f.name not in ignore_names]
    loaded = []
    failed = []
    if files:
        for f in files:
            try:
                rag.add_document(str(f))
                loaded.append(f.name)
            except Exception:
                failed.append(f.name)
        return loaded, failed
    if rag.collection.count() == 0:
        for name, content in SAMPLE_DOCUMENTS.items():
            rag.add_text(content, source_name=f"{name}.txt")
        return ["sample_documents"], []
    return [], []


class RAGApp:

    def __init__(self, root):
        self.root = root
        self.root.title("RAG GUI")
        self.rag = SimpleRAG(collection_name="demo_rag", chunk_size=500, chunk_overlap=50, use_ollama=True)
        self.queue = Queue()

        self.top_frame = tk.Frame(root)
        self.top_frame.pack(fill=tk.X, padx=10, pady=10)

        self.load_btn = tk.Button(self.top_frame, text="Load Folder Docs", command=self.load_docs)
        self.load_btn.pack(side=tk.LEFT)

        self.ask_btn = tk.Button(self.top_frame, text="Ask", command=self.ask_question)
        self.ask_btn.pack(side=tk.LEFT, padx=10)

        self.status_label = tk.Label(root, text="")
        self.status_label.pack(fill=tk.X, padx=10)

        self.main_frame = tk.Frame(root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.left_frame = tk.Frame(self.main_frame)
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        self.right_frame = tk.Frame(self.main_frame)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.files_label = tk.Label(self.left_frame, text="Loaded Files")
        self.files_label.pack(anchor="w")

        self.files_list = tk.Listbox(self.left_frame, width=35, height=20)
        self.files_list.pack(fill=tk.Y, expand=True)

        self.question_entry = tk.Entry(self.right_frame, width=80)
        self.question_entry.pack(fill=tk.X, pady=5)

        self.output = scrolledtext.ScrolledText(self.right_frame, wrap=tk.WORD, height=20)
        self.output.pack(fill=tk.BOTH, expand=True)
        self.root.after(100, self.process_queue)

    def load_docs(self):
        self.set_busy(True, "Loading documents...")
        threading.Thread(target=self._load_docs_worker, daemon=True).start()

    def ask_question(self):
        question = self.question_entry.get().strip()
        if not question:
            return
        self.set_busy(True, "Answering...")
        threading.Thread(target=self._ask_worker, args=(question,), daemon=True).start()

    def _load_docs_worker(self):
        loaded, failed = load_folder_documents(self.rag)
        self.queue.put(("loaded", loaded, failed))

    def _ask_worker(self, question):
        if self.rag.collection.count() == 0:
            self.queue.put(("error", "No documents loaded. Click 'Load Folder Docs' first."))
            return
        try:
            answer = self.rag.ask(question)
            self.queue.put(("answer", question, answer))
        except Exception as e:
            self.queue.put(("error", str(e)))

    def process_queue(self):
        while not self.queue.empty():
            item = self.queue.get()
            if item[0] == "loaded":
                loaded, failed = item[1], item[2]
                msg = "Loaded documents from folder."
                if loaded:
                    msg += f" ({len(loaded)} loaded)"
                if failed:
                    msg += f" ({len(failed)} failed)"
                self.append_output(msg)
                if loaded:
                    self.files_list.delete(0, tk.END)
                    for name in loaded:
                        self.files_list.insert(tk.END, name)
                if failed:
                    self.append_output("Failed files:")
                    for name in failed:
                        self.append_output(f" - {name}")
            elif item[0] == "answer":
                question, answer = item[1], item[2]
                self.append_output(f"\nQ: {question}\nA: {answer}\n")
            elif item[0] == "error":
                self.append_output(f"\nError: {item[1]}\n")
            self.set_busy(False, "")
        self.root.after(100, self.process_queue)

    def append_output(self, text):
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)

    def set_busy(self, busy, message):
        state = tk.DISABLED if busy else tk.NORMAL
        self.load_btn.config(state=state)
        self.ask_btn.config(state=state)
        self.status_label.config(text=message)


def main():
    root = tk.Tk()
    app = RAGApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
