from fastapi import FastAPI
import requests
import xml.etree.ElementTree as ET
from urllib.parse import unquote, quote
from groq import Groq
import os
from dotenv import load_dotenv
import chromadb
from sentence_transformers import SentenceTransformer

# TODO 1: import chromadb
# TODO 2: import SentenceTransformer from sentence_transformers

load_dotenv()
app = FastAPI()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# TODO 3: create a ChromaDB client (use chromadb.PersistentClient with path="./chroma_db")
# TODO 4: create or get a collection called "papers" from the client
# TODO 5: create a SentenceTransformer model using "all-MiniLM-L6-v2"
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="papers")
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")




@app.get("/")
def root():
    return {"message": "running"}

@app.get("/search")
def search_papers(q: str):
    q = q.replace("+", " AND ")
    q_encoded = quote(q)
    url = f"http://export.arxiv.org/api/query?search_query=all:{q_encoded}&max_results=5"
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0 research-assist/1.0"})
    print("STATUS:", response.status_code)
    print("CONTENT:", response.content[:500])
    root = ET.fromstring(response.content)
    namespace = {"atom": "http://www.w3.org/2005/Atom"}
    papers = []
    for entry in root.findall("atom:entry", namespace):
        papers.append({
            "title": entry.find("atom:title", namespace).text,
            "summary": entry.find("atom:summary", namespace).text,
            "published": entry.find("atom:published", namespace).text,
        })

    # TODO 6: loop through papers, for each paper:
    #         - combine title + summary into one string
    #         - embed it using the model
    #         - store in ChromaDB collection with a unique id and the paper as metadata

    for paper in papers:
        combined_text = paper["title"] + " " + paper["summary"]
        embedding = embedding_model.encode(combined_text).tolist()
        collection.add(
            ids=[paper["title"]],  # using title as unique id for simplicity
            embeddings=[embedding],
            metadatas=[paper]
        )

    return papers

# TODO 7: create a new GET endpoint "/ask" that takes a question: str parameter
#         - embed the question
#         - query ChromaDB for 3 most relevant results
#         - build a prompt with those results as context
#         - send to Groq and return the answer

@app.get("/ask")
def ask(question: str):
    question_embedding = embedding_model.encode(question).tolist()
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3
    )
    context = "\n".join([m["summary"] for m in results["metadatas"][0]])
    prompt = f"Answer the following question based on the context:\n\nContext:\n{context}\n\nQuestion: {question}"
    
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )
    return {"answer": completion.choices[0].message.content}


@app.get("/summarize")
def summarize(text: str):
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": f"Summarize this research paper abstract in 3 sentences: {text}"}]
    )
    return {"summary": completion.choices[0].message.content}