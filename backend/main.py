from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
import openai
from openai import OpenAI
import requests

#Load .env (LOCAL ONLY) -> .env should contain OPENAI_API_KEY=sk-...
load_dotenv()

OPENROUTER_KEY = os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_KEY:
    raise RuntimeError("Set OPENROUTER_API_KEY in your environment or .env")


#OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
#if not OPENAI_API_KEY:
#    raise RuntimeError("Set OPENAI_API_KEY in your environment or .env")

#openai.api_key = OPENAI_API_KEY

app = FastAPI(title="AI Summarizer API")
#client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Allow the React dev server origin during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SummarizeRequest(BaseModel):
    text: str
    max_tokens: int = 300   # limit summary length
    length: str = "medium"   # 'short'|'medium'|'long'

@app.post("/summarize")
def summarize(req: SummarizeRequest):
    if not req.text or len(req.text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Please provide a longer text to summarize.")
    # Build a clean prompt + system instruction
    system_msg = "You are a concise professional summarizer. Provide clear, factual summaries."
    user_msg = (
        f"Summarize the text below into a {req.length} summary. "
        f"Keep it concise and factual. Output plain text only.\n\nText:\n{req.text}"
    )

    headers = {
        "Authorization": f"Bearer {OPENROUTER_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5173",  # required by OpenRouter
        "X-Title": "AI Summarizer API",
    }

    payload = {
        "model": "deepseek/deepseek-chat-v3.1:free",  # ✅ valid OpenRouter model
        "messages": [
            {"role": "system", "content": system_msg},
            {"role": "user", "content": user_msg},
        ],
        "max_tokens": req.max_tokens,
        "temperature": 0.7,
    }

    resp = requests.post("https://openrouter.ai/api/v1/chat/completions", json=payload, headers=headers)
    print("STATUS:", resp.status_code)
    print("TEXT:", resp.text[:300])

    if resp.status_code != 200:
        raise HTTPException(status_code=500, detail=f"Openrouter Error: {resp.text}")
    
    try:
        result = resp.json()
        summary = result["choices"][0]["message"]["content"]
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Invalid response: {e}")