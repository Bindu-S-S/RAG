from pathlib import Path
from rag_system import SimpleRAG

def main():
    rag = SimpleRAG(collection_name='demo_rag', use_ollama=True)
    folder = Path('.')
    files = list(folder.glob('*.pdf')) + list(folder.glob('*.txt')) + list(folder.glob('*.pptx'))
    ignore_names = {'requirements.txt', 'load_my_docs.py'}
    files = [f for f in files if f.name not in ignore_names]
    if not files:
        return
    for f in files:
    for f in files:
        try:
            rag.add_document(str(f))
        except Exception as e:
if __name__ == '__main__':
    main()
