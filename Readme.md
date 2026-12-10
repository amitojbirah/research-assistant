# AI Research Paper Assistant

AI Research Paper Assistant

A full stack application for asking questions about research papers in plain language. It finds the most relevant papers for a question and passes them to an LLM, so answers stay grounded in the papers instead of the model's memory.

How it works
You ask a question in the React front end.
The Spring Boot REST API checks your login with JWT and forwards the request.
A Python FastAPI service embeds the question, searches a ChromaDB vector store for the closest paper abstracts, and sends the best matches to a Groq-hosted LLM.
The answer comes back to the front end along with the papers it was based on.

Tech stack
Layer	            Tools
Front end	        React, JavaScript
API	Spring        Boot, JWT authentication, REST
Retrieval service	Python, FastAPI, ChromaDB, Groq LLM
Databases	        MySQL, MongoDB
Deployment	      Docker, Docker Compose

Evaluation

The dev branch includes an offline evaluation harness with a 40-question golden set. It scores retrieval with recall@3 and MRR, and scores answer faithfulness with an LLM judge from a different model family. Current results are 0.94 recall@3, 0.90 MRR and 4.75 out of 5 faithfulness, so every change to the pipeline is measured instead of guessed.
