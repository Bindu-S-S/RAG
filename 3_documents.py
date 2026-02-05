from langchain_text_splitters import CharacterTextSplitter, RecursiveCharacterTextSplitter
SAMPLE_DOCUMENT = '\nIntroduction to Artificial Intelligence\n\nArtificial Intelligence (AI) is a branch of computer science that aims to create intelligent machines that can perform tasks that typically require human intelligence. These tasks include learning, reasoning, problem-solving, perception, and language understanding.\n\nHistory of AI\n\nThe field of AI was founded in 1956 at a conference at Dartmouth College. Early AI research focused on symbolic methods and problem-solving. In the 1980s, expert systems became popular. The 1990s and 2000s saw the rise of machine learning. Today, deep learning and neural networks dominate the field.\n\nTypes of Artificial Intelligence\n\nThere are three main types of AI:\n\n1. Narrow AI (Weak AI): This is AI that is designed to perform a specific task. Examples include virtual assistants like Siri and Alexa, recommendation systems on Netflix and Spotify, and image recognition systems. Narrow AI is the only type of AI that exists today.\n\n2. General AI (Strong AI): This is AI that has the ability to understand, learn, and apply knowledge across different domains, similar to human intelligence. General AI does not exist yet and remains a goal for future research.\n\n3. Super AI: This is hypothetical AI that would surpass human intelligence in all aspects. It remains in the realm of science fiction for now.\n\nMachine Learning\n\nMachine learning is a subset of AI that enables computers to learn from data without being explicitly programmed. There are three main types of machine learning:\n\nSupervised Learning: The algorithm learns from labeled training data. Examples include classification (spam detection) and regression (price prediction).\n\nUnsupervised Learning: The algorithm finds patterns in unlabeled data. Examples include clustering (customer segmentation) and dimensionality reduction.\n\nReinforcement Learning: The algorithm learns by interacting with an environment and receiving rewards or penalties. This is used in game playing and robotics.\n\nDeep Learning\n\nDeep learning is a subset of machine learning that uses neural networks with many layers (hence "deep"). These networks can automatically learn features from raw data. Deep learning has achieved remarkable success in:\n\n- Image recognition and computer vision\n- Natural language processing\n- Speech recognition\n- Game playing (AlphaGo, etc.)\n\nApplications of AI\n\nAI is being used in many industries today:\n\nHealthcare: AI helps in diagnosing diseases, discovering drugs, and personalizing treatment plans. Medical imaging AI can detect cancer in X-rays and MRIs.\n\nFinance: AI is used for fraud detection, algorithmic trading, credit scoring, and customer service chatbots.\n\nTransportation: Self-driving cars use AI for perception, decision-making, and control. AI also optimizes traffic flow and logistics.\n\nEducation: AI tutoring systems provide personalized learning experiences. AI can also automate grading and identify students who need help.\n\nConclusion\n\nArtificial Intelligence is transforming every aspect of our lives. While we have made tremendous progress, we are still far from achieving general AI. The future of AI holds both great promise and significant challenges that we must address responsibly.\n'

def demo_character_splitter():
    splitter = CharacterTextSplitter(separator='\n\n', chunk_size=500, chunk_overlap=50, length_function=len)
    chunks = splitter.split_text(SAMPLE_DOCUMENT)
    for i, chunk in enumerate(chunks[:2]):
    return chunks

def demo_recursive_splitter():
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50, length_function=len, separators=['\n\n', '\n', ' ', ''])
    chunks = splitter.split_text(SAMPLE_DOCUMENT)
    for i, chunk in enumerate(chunks[:2]):
    return chunks

def compare_chunk_sizes():
    chunk_sizes = [200, 500, 1000, 2000]
    for size in chunk_sizes:
        overlap = size // 10
        splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap)
        chunks = splitter.split_text(SAMPLE_DOCUMENT)
        avg_size = sum((len(c) for c in chunks)) / len(chunks)

def compare_overlap():
    overlaps = [0, 50, 100, 200]
    chunk_size = 500
    for overlap in overlaps:
        splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
        chunks = splitter.split_text(SAMPLE_DOCUMENT)
        overlap_percent = overlap / chunk_size * 100
        if overlap == 0:
            notes = 'Risk of losing boundary info'
        elif overlap_percent <= 10:
            notes = 'Minimal redundancy'
        elif overlap_percent <= 20:
            notes = 'Good balance ✓'
        else:
            notes = 'High redundancy'

def visualize_overlap():
    sample = 'AAAA BBBB CCCC DDDD EEEE FFFF GGGG HHHH IIII JJJJ'
    splitter_no_overlap = RecursiveCharacterTextSplitter(chunk_size=20, chunk_overlap=0, separators=[' ', ''])
    chunks = splitter_no_overlap.split_text(sample)
    for i, chunk in enumerate(chunks):
    splitter_overlap = RecursiveCharacterTextSplitter(chunk_size=20, chunk_overlap=5, separators=[' ', ''])
    chunks = splitter_overlap.split_text(sample)
    for i, chunk in enumerate(chunks):

def demo_chunking_with_metadata():
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    documents = splitter.create_documents(texts=[SAMPLE_DOCUMENT], metadatas=[{'source': 'ai_intro.pdf', 'page': 1, 'author': 'Tutorial'}])

def main():
    demo_character_splitter()
    demo_recursive_splitter()
    compare_chunk_sizes()
    compare_overlap()
    visualize_overlap()
    demo_chunking_with_metadata()
if __name__ == '__main__':
    main()
