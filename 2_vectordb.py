import chromadb
from chromadb.utils import embedding_functions
'\nChromaDB Key Concepts:\n----------------------\n\n1. CLIENT\n   - Your connection to the database\n   - Can be "ephemeral" (in-memory, disappears when program ends)\n   - Or "persistent" (saved to disk, survives restarts)\n\n2. COLLECTION\n   - Like a "table" in a regular database\n   - Holds documents with the same theme (e.g., "recipes", "articles")\n   - Each collection has its own embedding function\n\n3. DOCUMENTS\n   - The actual text you want to store and search\n   - Each document can have:\n     * id: Unique identifier (required)\n     * document: The text content\n     * metadata: Extra info (author, date, category, etc.)\n     * embedding: The vector (auto-generated if not provided)\n\n4. EMBEDDING FUNCTION\n   - Converts text to vectors\n   - We use SentenceTransformer (FREE, local!)\n'

def create_client():
    client = chromadb.PersistentClient(path='./chroma_db')
    return client

def create_embedding_function():
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name='all-MiniLM-L6-v2')
    return sentence_transformer_ef

def create_collection(client, embedding_function):
    collection = client.get_or_create_collection(name='my_knowledge_base', embedding_function=embedding_function, metadata={'description': 'A sample knowledge base for learning RAG'})
    return collection
SAMPLE_DOCUMENTS = [{'id': 'doc1', 'text': 'Python is a high-level programming language known for its simple syntax and readability. It was created by Guido van Rossum and first released in 1991. Python is widely used for web development, data science, artificial intelligence, and automation.', 'metadata': {'category': 'technology', 'topic': 'programming'}}, {'id': 'doc2', 'text': 'Machine learning is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed. Common algorithms include neural networks, decision trees, and support vector machines.', 'metadata': {'category': 'technology', 'topic': 'AI'}}, {'id': 'doc3', 'text': 'JavaScript is the programming language of the web. It runs in browsers and enables interactive websites. With Node.js, JavaScript can also run on servers. Popular frameworks include React, Vue, and Angular.', 'metadata': {'category': 'technology', 'topic': 'programming'}}, {'id': 'doc4', 'text': 'Photosynthesis is the process by which plants convert sunlight, water, and carbon dioxide into glucose and oxygen. This process occurs in the chloroplasts of plant cells and is essential for life on Earth.', 'metadata': {'category': 'science', 'topic': 'biology'}}, {'id': 'doc5', 'text': 'Black holes are regions in space where gravity is so strong that nothing, not even light, can escape. They form when massive stars collapse at the end of their life cycle. The boundary of a black hole is called the event horizon.', 'metadata': {'category': 'science', 'topic': 'astronomy'}}, {'id': 'doc6', 'text': 'Italian cuisine is known for pasta, pizza, and risotto. Key ingredients include olive oil, tomatoes, garlic, and fresh herbs like basil and oregano. Each region of Italy has its own specialty dishes.', 'metadata': {'category': 'food', 'topic': 'cuisine'}}, {'id': 'doc7', 'text': 'Sushi is a traditional Japanese dish consisting of vinegared rice combined with various ingredients like raw fish, seafood, and vegetables. Common types include nigiri, maki rolls, and sashimi.', 'metadata': {'category': 'food', 'topic': 'cuisine'}}, {'id': 'doc8', 'text': 'The Renaissance was a cultural movement that began in Italy in the 14th century. It marked a rebirth of interest in classical Greek and Roman art, literature, and philosophy. Famous figures include Leonardo da Vinci and Michelangelo.', 'metadata': {'category': 'history', 'topic': 'art'}}]

def add_documents(collection):
    ids = [doc['id'] for doc in SAMPLE_DOCUMENTS]
    documents = [doc['text'] for doc in SAMPLE_DOCUMENTS]
    metadatas = [doc['metadata'] for doc in SAMPLE_DOCUMENTS]
    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)
    for doc in SAMPLE_DOCUMENTS:

def semantic_search(collection, query: str, n_results: int=3):
    results = collection.query(query_texts=[query], n_results=n_results, include=['documents', 'metadatas', 'distances'])
    return results

def display_results(results):
    documents = results['documents'][0]
    metadatas = results['metadatas'][0]
    distances = results['distances'][0]
    for i, (doc, meta, dist) in enumerate(zip(documents, metadatas, distances), 1):
        similarity = 1 - dist

def filtered_search(collection, query: str, category: str):
    results = collection.query(query_texts=[query], n_results=3, where={'category': category}, include=['documents', 'metadatas', 'distances'])
    return results

def main():
    client = create_client()
    embedding_function = create_embedding_function()
    collection = create_collection(client, embedding_function)
    add_documents(collection)
    results = semantic_search(collection, 'What programming language is good for beginners?')
    display_results(results)
    results = semantic_search(collection, 'How do plants make their food?')
    display_results(results)
    results = semantic_search(collection, 'Tell me about Asian food')
    display_results(results)
    results = filtered_search(collection, 'How do computers learn?', 'technology')
    display_results(results)
    results = filtered_search(collection, 'Tell me about space', 'science')
    display_results(results)
if __name__ == '__main__':
    main()
