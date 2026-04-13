import os
import shutil
from typing import List, Dict
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Impor dari modul yang sudah terverifikasi ada di sistem Anda
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# --- CONFIGURATION ---
UPLOAD_DIR = "./knowledge_base"
DB_DIR = "./chroma_db"
MODEL_NAME = "phi3:latest" 
EMBEDDING_MODEL = "nomic-embed-text"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(DB_DIR, exist_ok=True)

app = FastAPI(title="Umbra Local Tutor", version="1.1")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# --- CORE ENGINE ---
print(">>> Mengaktifkan Neural Link ke Ollama...")
embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
llm = ChatOllama(model=MODEL_NAME, temperature=0.1)

# Inisialisasi Vector Store (ChromaDB)
vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

# --- PROMPT TEMPLATE ---
template = """Anda adalah Tutor AI yang cerdas. Gunakan konteks di bawah ini untuk menjawab pertanyaan. 
Jika tidak ada di konteks, katakan Anda tidak tahu.

Konteks:
{context}

Pertanyaan: {question}
Jawaban:"""

prompt = ChatPromptTemplate.from_template(template)

# --- LOGIC HELPERS ---
def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# --- API ENDPOINTS ---

@app.get("/")
def status():
    return {"status": "Online", "engine": "Umbra Lean RAG"}

@app.post("/ingest")
async def ingest_document(file: UploadFile = File(...)):
    try:
        path = os.path.join(UPLOAD_DIR, file.filename)
        with open(path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        loader = PyPDFLoader(path)
        docs = loader.load()
        # Chunk size 800 agar aman di RAM 8GB
        splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
        splits = splitter.split_documents(docs)
        vectorstore.add_documents(splits)
        return {"status": "Success", "filename": file.filename, "chunks": len(splits)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(question: str):
    try:
        # Jalankan RAG secara manual (Bypass langchain.chains)
        docs = retriever.invoke(question)
        context_text = format_docs(docs)
        
        # Rakit Chain secara manual (LCEL)
        chain = (
            {"context": lambda x: context_text, "question": RunnablePassthrough()}
            | prompt
            | llm
            | StrOutputParser()
        )
        
        response = chain.invoke(question)
        
        return {
            "answer": response,
            "sources": [doc.metadata.get("source") for doc in docs]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)