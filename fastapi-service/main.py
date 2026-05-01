# TODO 1: Import FastAPI
from fastapi import FastAPI
import requests
import xml.etree.ElementTree as ET
from urllib.parse import unquote, quote 
# TODO 2: Create the FastAPI app instance
# Hint: similar to how Spring Boot has a main application class
# app = ???
app= FastAPI()

# TODO 3: Create a GET endpoint at path "/"
# that returns {"message": "FastAPI is running!"}
# Hint: use @app.get("/")
@app.get("/")
def root():
    return {"message": "running "}


@app.get("/search")
def search_papers(q: str):
    q= q.replace("+", " AND ")
    q_encoded = quote(q)  # encode spaces properly for URL
    url = f"http://export.arxiv.org/api/query?search_query=all:{q_encoded}&max_results=5"
    
    # TODO 5: Call the ArXiv API using requests
    # Hint: response = requests.get(url)
    response = requests.get(url)
    
    # TODO 6: Parse the XML response
    # Hint: root = ET.fromstring(response.content)
    root = ET.fromstring(response.content)
    
    # TODO 7: Extract papers from XML
    # This is provided for you - XML parsing is tricky!
    namespace = {"atom": "http://www.w3.org/2005/Atom"}
    papers = []
    for entry in root.findall("atom:entry", namespace):
        papers.append({
            "title": entry.find("atom:title", namespace).text,
            "summary": entry.find("atom:summary", namespace).text,
            "published": entry.find("atom:published", namespace).text,
        })
    
    # TODO 8: Return the papers list
    return papers
    