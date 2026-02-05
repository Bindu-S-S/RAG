import os
from pathlib import Path
from dotenv import load_dotenv
import chromadb
from chromadb.utils import embedding_functions
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader
from pptx import Presentation

load_dotenv()


class SimpleRAG:

    def __init__(self, collection_name: str="my_rag_collection", persist_directory: str="./chroma_db", chunk_size: int=500, chunk_overlap: int=50, use_ollama: bool=True):
        self.use_ollama = use_ollama
        if use_ollama:
            self._setup_ollama()
        else:
            self._setup_openai()
        self.text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap, length_function=len, separators=["\n\n", "\n", ". ", " ", ""])
        self.chroma_client = chromadb.PersistentClient(path=persist_directory)
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        self.collection = self.chroma_client.get_or_create_collection(name=collection_name, embedding_function=self.embedding_function)

    def _setup_ollama(self):
        try:
            import requests
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            self.ollama_available = response.status_code == 200
        except Exception:
            self.ollama_available = False

    def _setup_openai(self):
        from openai import OpenAI
        self.openai_client = OpenAI()
        self.ollama_available = False

    def load_pdf_pages(self, file_path: str):
        reader = PdfReader(file_path)
        pages = []
        for i, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text()
            if page_text:
                pages.append((i, page_text))
        return pages

    def load_text_file(self, file_path: str) -> str:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    def load_pptx(self, file_path: str) -> str:
        presentation = Presentation(file_path)

        def extract_shape_text(shape):
            texts = []
            if hasattr(shape, "text") and shape.text:
                texts.append(shape.text)
            if hasattr(shape, "has_table") and shape.has_table:
                for row in shape.table.rows:
                    row_text = []
                    for cell in row.cells:
                        if cell.text:
                            row_text.append(cell.text)
                    if row_text:
                        texts.append(" | ".join(row_text))
            if hasattr(shape, "shapes"):
                for subshape in shape.shapes:
                    texts.extend(extract_shape_text(subshape))
            return texts

        lines = []
        for slide in presentation.slides:
            for shape in slide.shapes:
                lines.extend(extract_shape_text(shape))
            if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                notes_text = slide.notes_slide.notes_text_frame.text
                if notes_text:
                    lines.append(notes_text)
        return "\n".join(lines).strip()

    def add_document(self, file_path: str) -> int:
        path = Path(file_path)
        if path.suffix.lower() == ".pdf":
            pages = self.load_pdf_pages(file_path)
            all_chunks = []
            all_meta = []
            for page_num, page_text in pages:
                page_chunks = self.text_splitter.split_text(page_text)
                for idx, chunk in enumerate(page_chunks):
                    all_chunks.append(chunk)
                    all_meta.append({"source": path.name, "page": page_num, "chunk_index": idx, "total_chunks": len(page_chunks)})
            chunks = all_chunks
            metadatas = all_meta
        elif path.suffix.lower() == ".txt":
            text = self.load_text_file(file_path)
            chunks = self.text_splitter.split_text(text)
            metadatas = [{"source": path.name, "chunk_index": i, "total_chunks": len(chunks)} for i in range(len(chunks))]
        elif path.suffix.lower() == ".pptx":
            text = self.load_pptx(file_path)
            chunks = self.text_splitter.split_text(text)
            metadatas = [{"source": path.name, "chunk_index": i, "total_chunks": len(chunks)} for i in range(len(chunks))]
        else:
            raise ValueError(f"Unsupported file type: {path.suffix}")
        existing_count = self.collection.count()
        ids = [f"doc_{existing_count + i}" for i in range(len(chunks))]
        self.collection.add(ids=ids, documents=chunks, metadatas=metadatas)
        return len(chunks)

    def add_text(self, text: str, source_name: str="direct_input") -> int:
        chunks = self.text_splitter.split_text(text)
        existing_count = self.collection.count()
        ids = [f"doc_{existing_count + i}" for i in range(len(chunks))]
        metadatas = [{"source": source_name, "chunk_index": i, "total_chunks": len(chunks)} for i in range(len(chunks))]
        self.collection.add(ids=ids, documents=chunks, metadatas=metadatas)
        return len(chunks)

    def retrieve(self, query: str, n_results: int=3) -> list[dict]:
        results = self.collection.query(query_texts=[query], n_results=n_results, include=["documents", "metadatas", "distances"])
        retrieved = []
        for i in range(len(results["documents"][0])):
            retrieved.append({"content": results["documents"][0][i], "source": results["metadatas"][0][i]["source"], "similarity": 1 - results["distances"][0][i]})
        return retrieved

    def generate_answer(self, query: str, context: list[dict]) -> str:
        context_text = "\n\n---\n\n".join([f"[Source: {doc['source']}]\n{doc['content']}" for doc in context])
        prompt = f"You are a helpful assistant that answers questions based on the provided context.\n\nIMPORTANT RULES:\n1. ONLY use information from the provided context to answer\n2. If the context doesn't contain the answer, say \"I don't have enough information to answer this question based on the provided documents.\"\n3. Cite the source when possible\n4. Be concise but thorough\n\nContext documents:\n{context_text}\n\n---\n\nQuestion: {query}\n\nPlease answer the question based ONLY on the context provided above."
        if self.use_ollama and self.ollama_available:
            return self._generate_with_ollama(prompt)
        if not self.use_ollama:
            return self._generate_with_openai(prompt)
        return self._generate_simple_response(context)

    def _generate_with_ollama(self, prompt: str) -> str:
        import requests
        response = requests.post("http://localhost:11434/api/generate", json={"model": "llama3.2", "prompt": prompt, "stream": False}, timeout=60)
        if response.status_code == 200:
            return response.json()["response"]
        return f"Error generating response: {response.text}"

    def _generate_with_openai(self, prompt: str) -> str:
        response = self.openai_client.chat.completions.create(model="gpt-3.5-turbo", messages=[{"role": "user", "content": prompt}], temperature=0.7, max_tokens=500)
        return response.choices[0].message.content

    def _generate_simple_response(self, context: list[dict]) -> str:
        response = ""
        for doc in context:
            response += f"[{doc['source']}] {doc['content'][:500]}\n\n"
        return response.strip()

    def ask(self, question: str, n_results: int=3) -> str:
        context = self.retrieve(question, n_results)
        return self.generate_answer(question, context)

    def get_stats(self) -> dict:
        return {"total_documents": self.collection.count(), "collection_name": self.collection.name}

    def clear_collection(self):
        all_ids = self.collection.get()["ids"]
        if all_ids:
            self.collection.delete(ids=all_ids)


SAMPLE_DOCUMENTS = {
    "python_guide": "\nPython Programming Guide\n\nChapter 1: Introduction to Python\n\nPython is a high-level, interpreted programming language created by Guido van Rossum and first released in 1991. Python's design philosophy emphasizes code readability with its notable use of significant whitespace.\n\nPython is dynamically typed and garbage-collected. It supports multiple programming paradigms, including structured, object-oriented, and functional programming.\n\nChapter 2: Python Data Types\n\nPython has several built-in data types:\n\n1. Numeric Types: int, float, complex\n2. Sequence Types: list, tuple, range\n3. Text Type: str\n4. Mapping Type: dict\n5. Set Types: set, frozenset\n6. Boolean Type: bool\n\nLists are mutable sequences, typically used to store collections of homogeneous items. Tuples are immutable sequences, typically used to store collections of heterogeneous data.\n\nChapter 3: Functions in Python\n\nFunctions in Python are defined using the 'def' keyword. Functions can accept parameters and return values using the 'return' statement.\n\nExample:\ndef greet(name):\n    return f\"Hello, {name}!\"\n\nPython also supports lambda functions for small anonymous functions, decorators for modifying function behavior, and generators for creating iterators.\n\nChapter 4: Object-Oriented Programming\n\nPython supports object-oriented programming with classes and objects. Classes are defined using the 'class' keyword. Python supports inheritance, encapsulation, and polymorphism.\n\nKey OOP concepts in Python:\n- __init__ method for initialization\n- self parameter for instance reference\n- Inheritance using class Child(Parent)\n- Multiple inheritance is supported\n",
    "machine_learning": "\nIntroduction to Machine Learning\n\nWhat is Machine Learning?\n\nMachine learning is a subset of artificial intelligence that focuses on building systems that can learn from and make decisions based on data. Instead of being explicitly programmed to perform a task, these systems learn patterns from examples.\n\nTypes of Machine Learning\n\n1. Supervised Learning\nSupervised learning uses labeled training data to learn a mapping from inputs to outputs. Common algorithms include:\n- Linear Regression: For predicting continuous values\n- Logistic Regression: For binary classification\n- Decision Trees: For both classification and regression\n- Random Forests: Ensemble of decision trees\n- Support Vector Machines: For classification with maximum margin\n\n2. Unsupervised Learning\nUnsupervised learning finds patterns in unlabeled data. Common techniques:\n- K-Means Clustering: Groups similar data points\n- Hierarchical Clustering: Creates a tree of clusters\n- Principal Component Analysis: Reduces dimensionality\n- Autoencoders: Neural networks for representation learning\n\n3. Reinforcement Learning\nThe agent learns by interacting with an environment and receiving rewards or penalties. Used in:\n- Game playing (AlphaGo, Chess)\n- Robotics\n- Autonomous vehicles\n- Resource management\n\nDeep Learning\n\nDeep learning uses neural networks with many layers. Key architectures:\n- Convolutional Neural Networks (CNNs): Image processing\n- Recurrent Neural Networks (RNNs): Sequential data\n- Transformers: State-of-the-art for NLP\n- GANs: Generating new data\n\nModel Evaluation\n\nImportant metrics for evaluating models:\n- Accuracy: Correct predictions / Total predictions\n- Precision: True positives / Predicted positives\n- Recall: True positives / Actual positives\n- F1 Score: Harmonic mean of precision and recall\n- AUC-ROC: Area under the ROC curve\n",
    "company_policy": "\nTechCorp Employee Handbook 2024\n\nWork Hours and Attendance\n\nStandard work hours are 9:00 AM to 5:00 PM, Monday through Friday. Employees may request flexible working arrangements with manager approval. Core hours when all employees should be available are 10:00 AM to 3:00 PM.\n\nRemote Work Policy\n\nEmployees may work remotely up to 3 days per week with manager approval. Remote workers must:\n- Be available during core hours\n- Have reliable internet connection\n- Attend mandatory in-person meetings\n- Use company VPN for all work activities\n\nPaid Time Off (PTO)\n\nFull-time employees receive:\n- 15 days of PTO in years 1-3\n- 20 days of PTO in years 4-7\n- 25 days of PTO after year 7\n\nPTO requests must be submitted at least 2 weeks in advance for vacations longer than 3 days.\n\nHealth Benefits\n\nTechCorp offers comprehensive health benefits including:\n- Medical insurance (PPO and HMO options)\n- Dental insurance\n- Vision insurance\n- Mental health support program\n- Gym membership reimbursement ($50/month)\n\nProfessional Development\n\nThe company supports employee growth through:\n- Annual learning budget of $2,000\n- Conference attendance (1 per year)\n- Internal training programs\n- Mentorship programs\n- Tuition reimbursement for relevant degrees\n\nPerformance Reviews\n\nPerformance reviews are conducted semi-annually in June and December. Reviews include:\n- Self-assessment\n- Manager assessment\n- Peer feedback (360 review)\n- Goal setting for next period\n",
}
