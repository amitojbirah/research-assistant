from fastapi import FastAPI
import requests
import xml.etree.ElementTree as ET
from urllib.parse import unquote, quote

app = FastAPI()

@app.get("/")
def root():
    return {"message": "running"}

@app.get("/search")
def search_papers(q: str):
    q = q.replace("+", " AND ")
    q_encoded = quote(q)
    url = f"http://export.arxiv.org/api/query?search_query=all:{q_encoded}&max_results=5"
    response = requests.get(url)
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