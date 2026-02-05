# RAG System - Retrieval Augmented Generation

A beginner-friendly RAG (Retrieval Augmented Generation) system built with Python.

## Features

- Load PDF, TXT, and PPTX documents
- Chunk documents for efficient retrieval
- Store embeddings in ChromaDB (free local vector database)
- Semantic search using SentenceTransformers (free local embeddings)
- Answer questions using Ollama (free local LLM) or OpenAI
- Simple GUI interface

## Installation

```bash
python -m venv venv
.\venv\Scripts\Activate
pip install -r requirements.txt
```

## Usage

### GUI Mode
```bash
python gui.py
```

### Terminal Mode
```bash
python 4_rag_system.py
```

## Project Structure

- `1_embeddings.py` - Learn about embeddings
- `2_vectordb.py` - Learn about vector databases
- `3_documents.py` - Learn about document chunking
- `rag_system.py` - Core RAG class
- `4_rag_system.py` - Interactive Q&A
- `gui.py` - GUI interface
- `load_my_docs.py` - Document loader utility

## Requirements

- Python 3.10+
- Ollama (optional, for free local LLM)
