from fastapi import FastAPI
import requests
import xml.etree.ElementTree as ET
from urllib.parse import unquote, quote
# TODO 1: Import Groq library
# TODO 2: Import os (to read .env variables)
# TODO 3: Import load_dotenv from dotenv library
from groq import Groq
import os
from dotenv import load_dotenv


# TODO 4: Call load_dotenv() to load .env file
load_dotenv()
app = FastAPI()

# TODO 5: Create Groq client
# Hint: client = Groq(api_key=os.getenv("GROQ_API_KEY"))
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

@app.get("/")
def root():
    return {"message": "running"}

@app.get("/search")
def search_papers(q: str):
    q = q.replace("+", " AND ")
    q_encoded = quote(q)
    url = f"http://export.arxiv.org/api/query?search_query=all:{q_encoded}&max_results=5"
    response = requests.get(url)
    print("STATUS:", response.status_code)  # ← add this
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
    return papers


# TODO 6: Create a new GET endpoint at "/summarize"
# that takes a text parameter
# calls Groq to summarize it
# returns the summary
@app.get("/summarize")
def summarize(text: str):           
    
    # TODO 7: Call Groq API
    # Hint:
    # completion = client.chat.completions.create(
    #     model="llama-3.1-8b-instant",
    #     messages=[{"role": "user", "content": f"Summarize this research paper abstract in 3 sentences: {text}"}]
    # )
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": f"Summarize this research paper abstract in 3 sentences: {text}"}]
    )
    
    # TODO 8: Extract and return the summary
    # Hint: completion.choices[0].message.content
    return {"summary": completion.choices[0].message.content}