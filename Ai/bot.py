from langchain_community.llms import Ollama

# Initialize LLM
llm = Ollama(model="llama3", temperature=0.3)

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