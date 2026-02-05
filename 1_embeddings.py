import numpy as np
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')

def get_embedding(text: str) -> np.ndarray:
    embedding = model.encode(text)
    return embedding

def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    dot_product = np.dot(vec1, vec2)
    magnitude1 = np.linalg.norm(vec1)
    magnitude2 = np.linalg.norm(vec2)
    similarity = dot_product / (magnitude1 * magnitude2)
    return similarity

def main():
    words = ['king', 'queen', 'prince', 'banana', 'apple', 'fruit']
    embeddings = {}
    for word in words:
        embeddings[word] = get_embedding(word)
    pairs_to_compare = [('king', 'queen'), ('king', 'prince'), ('queen', 'prince'), ('king', 'banana'), ('banana', 'apple'), ('banana', 'fruit'), ('king', 'fruit')]
    for word1, word2 in pairs_to_compare:
        similarity = cosine_similarity(embeddings[word1], embeddings[word2])
        if similarity > 0.7:
            interpretation = 'Very Similar! 🟢'
        elif similarity > 0.5:
            interpretation = 'Similar 🟡'
        elif similarity > 0.3:
            interpretation = 'Somewhat related 🟠'
        else:
            interpretation = 'Not related 🔴'
    sentences = ['The king sat on his throne', 'The queen ruled the kingdom', 'I love eating bananas for breakfast']
    sentence_embeddings = {}
    for sentence in sentences:
        sentence_embeddings[sentence] = get_embedding(sentence)
    sim1 = cosine_similarity(sentence_embeddings['The king sat on his throne'], sentence_embeddings['The queen ruled the kingdom'])
    sim2 = cosine_similarity(sentence_embeddings['The king sat on his throne'], sentence_embeddings['I love eating bananas for breakfast'])
if __name__ == '__main__':
    main()
