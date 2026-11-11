from fastapi import FastAPI
import requests
import xml.etree.ElementTree as ET
from urllib.parse import quote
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

GEN_MODEL = "qwen/qwen3.8-27b"
ASK_PROMPT = "Answer the following question based on the context:\n\nContext:\n{context}\n\nQuestion: {question}"
SUMMARIZE_PROMPT = "Summarize this research paper abstract in 3 sentences: {text}"


def _chat(prompt, temperature=None, max_tokens=None):
    kwargs = {"model": GEN_MODEL, "messages": [{"role": "user", "content": prompt}]}
    if temperature is not None:  # live endpoints pass nothing -> same request as before
        kwargs["temperature"] = temperature
    if max_tokens is not None:
        kwargs["max_completion_tokens"] = max_tokens
    return client.chat.completions.create(**kwargs).choices[0].message.content


def paper_text(paper):
    """The text we embed for a paper. Shared by /search and the eval indexer."""
    return paper["title"] + " " + paper["summary"]


def retrieve(question, k=3, coll=None):
    """Return the metadata dicts of the k papers most similar to the question."""
    coll = coll or collection
    question_embedding = embedding_model.encode(question).tolist()
    results = coll.query(query_embeddings=[question_embedding], n_results=k)
    return results["metadatas"][0]


def generate(question, docs, temperature=None, max_tokens=None):
    """Answer the question using only the given papers' summaries as context."""
    context = "\n".join(d["summary"] for d in docs)
    return _chat(ASK_PROMPT.format(context=context, question=question), temperature, max_tokens)


def summarize_text(text, temperature=None, max_tokens=None):
    return _chat(SUMMARIZE_PROMPT.format(text=text), temperature, max_tokens)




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
        combined_text = paper_text(paper)
        embedding = embedding_model.encode(combined_text).tolist()
        collection.upsert(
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
    return {"answer": generate(question, retrieve(question, k=3))}


@app.get("/summarize")
def summarize(text: str):
    return {"summary": summarize_text(text)}