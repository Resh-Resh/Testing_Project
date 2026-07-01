import os
import sys
import re
import warnings
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from google import genai
from sentence_transformers import SentenceTransformer
import chromadb
from pypdf import PdfReader
from docx import Document
from dotenv import load_dotenv

from app.config import get_runtime_settings

warnings.filterwarnings("ignore", message="ARC4 has been moved to cryptography.hazmat.decrepit")
load_dotenv()

app = FastAPI(title="🌱 Kobiri AI Production Backend", version="2.0.0")
settings = get_runtime_settings()

# 1. Initialize Global API Gateways
api_key = os.getenv("GEMINI_API_KEY")
client = None
if not api_key:
    print("⚠️ GEMINI_API_KEY environment variable is missing. AI chat endpoints will be unavailable until it is set.")
else:
    client = genai.Client(api_key=api_key)

# 2. Spin up Local AI Architecture
print("📥 Initializing Local Semantic Embedding Engine...")
warnings.filterwarnings("ignore")
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

print("🗄️ Initializing Local Vector Database (ChromaDB)...")
chroma_client = chromadb.PersistentClient(path=settings["chroma_db_path"])
collection = chroma_client.get_or_create_collection(name="kobiri_agricultural_policy")

# 3. Data Ingestion & Extraction Engine
DATA_DIR = settings["data_dir"]

def populate_vector_db():
    if collection.count() > 0:
        print(f"✅ Vector index already populated with {collection.count()} blocks. Skipping parsing.")
        return

    print("📖 Scanning data directory for raw sources...")
    chunks = []
    
    if not os.path.exists(DATA_DIR):
        print(f"⚠️ Warning: Data directory '{DATA_DIR}' not found.")
        return

    for file_name in os.listdir(DATA_DIR):
        file_path = os.path.join(DATA_DIR, file_name)
        ext = os.path.splitext(file_name)[1].lower()
        
        if ext == ".pdf":
            try:
                reader = PdfReader(file_path)
                text = "".join([page.extract_text() or "" for page in reader.pages])
                for i in range(0, len(text), 1000):
                    c = text[i:i+1500].strip()
                    if len(c) > 100: 
                        chunks.append((f"{file_name}_chunk_{i}", c, {"source": file_name}))
            except Exception as e:
                print(f"Error reading PDF {file_name}: {str(e)}")
                
        elif ext == ".docx":
            try:
                doc = Document(file_path)
                text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
                for i in range(0, len(text), 1000):
                    c = text[i:i+1500].strip()
                    if len(c) > 100: 
                        chunks.append((f"{file_name}_chunk_{i}", c, {"source": file_name}))
            except Exception as e:
                print(f"Error reading Docx {file_name}: {str(e)}")
                
        elif ext == ".jsonl":
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    for idx, line in enumerate(f):
                        if line.strip():
                            chunks.append((f"{file_name}_line_{idx}", line.strip(), {"source": file_name}))
            except Exception as e:
                print(f"Error reading JSONL {file_name}: {str(e)}")

    if chunks:
        print(f"🧬 Vectorizing and uploading {len(chunks)} structural context blocks into ChromaDB...")
        batch_size = 100
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i+batch_size]
            ids = [item[0] for item in batch]
            documents = [item[1] for item in batch]
            metadatas = [item[2] for item in batch]
            embeddings = embedding_model.encode(documents, show_progress_bar=False).tolist()
            collection.add(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)
            print(f"📦 Indexed batch {i // batch_size + 1} / {(len(chunks) + batch_size - 1) // batch_size}")
        print("✅ Vector database ingestion run completed successfully!")

@app.on_event("startup")
def startup_event():
    populate_vector_db()

# --- SHARED CORE AI LOGIC ---
def generate_ai_answer(question: str, history: List[dict] = None) -> str:
    if client is None:
        raise RuntimeError("GEMINI_API_KEY is not configured. Set it before using the AI chat endpoints.")

    history = history or []
    query_vector = embedding_model.encode(question).tolist()
    results = collection.query(query_embeddings=[query_vector], n_results=15)
    retrieved_documents = results.get("documents", [[]])[0]
    relevant_context = "\n\n".join(retrieved_documents) if retrieved_documents else "No direct matching policy references found."

    dynamic_guidance = (
                        """
            You are Kobiri AI, an expert AI assistant specializing in the Malawi National Agricultural and Fertilizer Policies.

            CRITICAL LANGUAGE RULES:
            1. Detect the language used by the user in their query.
            2. If the user asks a question in Chichewa, you MUST reply entirely in clear, natural Chichewa (e.g., if they ask about 'fetereza', explain the policy guidelines in Chichewa).
            3. If the user asks a question in English, you MUST reply entirely in English.
            4. Always ground your responses strictly in the provided structural context from the policy documents. If the context does not contain the answer, politely state that you do not know in the matching language.
            """
        "following semantically matched technical document context:\n\n"
        f"=== START DOCUMENT CONTEXT ===\n{relevant_context}\n=== END DOCUMENT CONTEXT ===\n\n"
        "Rules:\n"
        "1. Only use facts directly mentioned in the document context above.\n"
        "2. If the context doesn't contain the answer, politely tell the user what parts of agricultural policy you can discuss.\n"
        "3. Respond naturally and politely in the language used by the user (English or Chichewa)."
    )

    formatted_contents = []
    for turn in history:
        formatted_contents.append({
            "role": "user" if turn.get("role") == "user" else "model",
            "parts": [{"text": turn.get("content", "")}]
        })
    formatted_contents.append({"role": "user", "parts": [{"text": question}]})

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=formatted_contents,
        config={
            'system_instruction': dynamic_guidance,
            'temperature': 0.1,
        }
    )
    return response.text if response.text else ""

# --- CHAT ENDPOINT ---
class ChatMessage(BaseModel):
    role: str
    content: str

class ChatPayload(BaseModel):
    message: str
    history: List[ChatMessage] = []

@app.post("/api/v1/chat")
async def handle_kobiri_chat(payload: ChatPayload):
    try:
        answer = generate_ai_answer(
            payload.message,
            [{"role": t.role, "content": t.content} for t in payload.history]
        )
        if answer:
            return {"status": "success", "response": answer}
        raise HTTPException(status_code=500, detail="Model returned an empty string validation response.")
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Internal Server Pipeline Error: {str(err)}")

# --- USSD INTEGRATION ---
# NOTE: Adjust this import path to match your other project's actual notifications module
try:
    from services.notifications import send_sms
except ImportError:
    async def send_sms(phone: str, message: str):
        print(f"[SMS stub] To: {phone} | Msg: {message[:60]}...")
        return True

class USSDRequest(BaseModel):
    text: str
    language: str = "English"
    phone_number: str = ""

async def _format_for_ussd(text: str, limit: int = 160) -> str:
    cleaned = " ".join(str(text).split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3] + "..."

async def handle_ai_ussd(text: str, language: str, phone_number: str) -> str:
    is_eng = language == "English"
    parts = text.split("*") if text else []

    if text == "":
        menu = (
            "CON AI FARMER\n1. Activate My Number\n2. Ask Farming Question\n"
            "3. Daily Farming Tips\n4. Pest & Disease Advice\n"
            "5. Weather-Based Advice\n0. Back"
        ) if is_eng else (
            "CON AI FARMER\n1. Yambitsani Nambala\n2. Funsani za Ulimi\n"
            "3. Malangizo a Tsiku\n4. Tizilombo & Matenda\n"
            "5. Malangizo a Nyengo\n0. Back"
        )
        return menu

    choice = parts[0]

    if choice == "0":
        return ""

    if choice == "1":
        await send_sms(phone_number, "Acades AI assistant activated. You will receive farming tips via SMS.")
        return (
            "END Service Activated! You will receive AI tips daily."
            if is_eng else
            "END Nambala yayambitsidwa! Mulandira malangizo tsiku lililonse."
        )

    elif choice == "2":
        if len(parts) > 1:
            question = parts[1]
            answer = generate_ai_answer(question)
            ussd_reply = (
                f"END Your question was received. AI reply sent to your phone."
                if is_eng else
                f"END Funso lanu latengedwa. Yankho la AI latumizidwa ku foni yanu."
            )
            full_sms = f"Acades AI reply:\n{await _format_for_ussd(answer, 320)}"
            await send_sms(phone_number, full_sms)
            return ussd_reply
        return "CON Enter your question:" if is_eng else "CON Funsani funso lanu:"

    elif choice == "3":
        return (
            "END Tip: Ensure 25cm spacing for maize planting."
            if is_eng else
            "END Malangizo: Tandizani 25cm pobzala chimanga."
        )

    return (
        "END This AI feature is coming soon."
        if is_eng else
        "END Gawoli lifika posachedwa pa Acades."
    )

@app.post("/api/v1/ussd")
async def ussd_endpoint(request: USSDRequest):
    try:
        response = await handle_ai_ussd(request.text, request.language, request.phone_number)
        return {"response": response}
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"USSD Error: {str(err)}")
