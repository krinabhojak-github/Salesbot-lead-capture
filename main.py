import os
import uuid
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse

from schemas import ChatRequest, ChatResponse
from agent import run_agent, add_message, get_history

app = FastAPI(title="SalesBot Lead Capture Assistant")

@app.get("/")
async def root():
    return RedirectResponse(url="/docs")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        session_id = "demo-session"   # You can improve this later

        add_message(session_id, "user", request.message)
        
        reply, lead_result = run_agent(get_history(session_id))
        
        add_message(session_id, "assistant", reply)

        return ChatResponse(
            reply=reply,
            lead=lead_result
        )

    except Exception as e:
        print("Error:", e)
        raise HTTPException(status_code=500, detail=str(e))