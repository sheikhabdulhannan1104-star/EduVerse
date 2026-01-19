import ollama
import chromadb
from chromadb.utils import embedding_functions
import re

# Extract Q&A pairs from document
def extract_qa_pairs(text):
    qa_pairs = []
    pattern = r'(Q\d+\.\s*[^\n?]+\??)(.*?)(?=Q\d+\.|\Z)'
    matches = re.findall(pattern, text, re.DOTALL)
    
    for match in matches:
        question = match[0].strip()
        answer = match[1].split('A:', 1)[-1].strip()
        qa_pairs.append((question, answer))
    return qa_pairs

# Load document
with open('cs_qa.txt', 'r', encoding='utf-8') as f:
    document = f.read()

# Extract QA pairs
qa_pairs = extract_qa_pairs(document)

# Create ChromaDB collection
client = chromadb.PersistentClient(path="./chroma_db")
ollama_ef = embedding_functions.OllamaEmbeddingFunction(
    model_name="nomic-embed-text",
    #api_base="http://localhost:11434/api"
)
collection = client.get_or_create_collection(
    name="cs_faq",
    embedding_function=ollama_ef
)

# Add documents to ChromaDB
ids = [f"id{i}" for i in range(len(qa_pairs))]
documents = [q for q, _ in qa_pairs]
metadatas = [{"answer": a} for _, a in qa_pairs]

collection.add(
    ids=ids,
    documents=documents,
    metadatas=metadatas
)

from langchain_community.llms import Ollama  

# Initialize LLM
llm = Ollama(model="llama3.2", temperature=0.3)

# Create retrieval function
def retrieve_answer(query):
    results = collection.query(
        query_texts=[query],
        n_results=3,
        include=["documents", "metadatas", "distances"]
    )
    
    context = "\n\n".join([
        f"Q: {doc}\nA: {meta['answer']}" 
        for doc, meta in zip(results['documents'][0], results['metadatas'][0])
    ])
    
    return context

# Create response generator
def generate_response(query):
    context = retrieve_answer(query)
    
    prompt = f"""
    You're a university Computer Science department advisor. Answer the student's question
    using ONLY the following context. Be precise and factual. If unsure, say you don't know.
    
    Context:
    {context}
    
    Question: {query}
    
    Answer in 2-3 sentences max:
    """
    
    response = llm.invoke(prompt)
    return response.strip()

def chat_interface():
    print("University CS Advisor Bot (type 'exit' to quit)")
    while True:
        query = input("\nStudent: ")
        if query.lower() == 'exit':
            break
            
        response = generate_response(query)
        print(f"\nAdvisor: {response}")

if __name__ == "__main__":
    chat_interface()