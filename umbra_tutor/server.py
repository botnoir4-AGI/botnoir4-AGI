import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# --- CONFIG ---
UPLOAD_DIR = "./knowledge_base"
DB_DIR = "./chroma_db"
MODEL_NAME = "llama3.2:1b" 
EMBEDDING_MODEL = "nomic-embed-text"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(DB_DIR, exist_ok=True)

app = FastAPI(title="Umbra Lean")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

print(">>> Memulai Neural Link... Tunggu sebentar.")
embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
llm = ChatOllama(model=MODEL_NAME, temperature=0.1) # Temp rendah agar tidak halusinasi
vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

# --- PROMPT SEDERHANA (HANYA FAKTA) ---
template = """Gunakan konteks di bawah untuk menjawab pertanyaan secara singkat dan jelas.
Jika jawaban tidak ada di konteks, katakan saja Anda tidak tahu.

Konteks:
{context}

Pertanyaan: {question}
Jawaban:"""

prompt = ChatPromptTemplate.from_template(template)

@app.get("/")
def home(): return {"status": "Ready"}

@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    try:
        path = os.path.join(UPLOAD_DIR, file.filename)
        with open(path, "wb") as f: shutil.copyfileobj(file.file, f)
        loader = PyPDFLoader(path)
        # Chunk 800 lebih seimbang untuk CPU NUC
        splits = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100).split_documents(loader.load())
        vectorstore.add_documents(splits)
        return {"status": "Done"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(question: str):
    try:
        # Ambil data dari buku
        docs = retriever.invoke(question)
        context = "\n\n".join(d.page_content for d in docs)
        
        # Debug di terminal server
        print(f"\n[DEBUG] Pertanyaan: {question}")
        print(f"[DEBUG] Menemukan data buku...")
        
        chain = ({"context": lambda x: context, "question": RunnablePassthrough()} | prompt | llm | StrOutputParser())
        return {"answer": chain.invoke(question)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)