from fastapi import FastAPI, Header, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import agent_brain
import requests
import time

app = FastAPI()

SESSIONS = {}
API_KEY_SECRET = "sk_test_123456789"

class MessageDetails(BaseModel):
    sender: str
    text: str
    timestamp: int

class RequestBody(BaseModel):
    sessionId: str
    message: MessageDetails
    conversationHistory: List[MessageDetails] = []
    metadata: Optional[Dict[str, Any]] = None

def send_report(sid, history, count):
    ai_data = agent_brain.extract_intelligence(history)
    
    payload = {
        "sessionId": sid,
        "scamDetected": True,
        "totalMessagesExchanged": count,
        "extractedIntelligence": ai_data.get("extractedIntelligence", {}),
        "agentNotes": ai_data.get("agentNotes", "Scam detected via HoneyPot.")
    }
    
    try:
        requests.post("https://hackathon.guvi.in/api/updateHoneyPotFinalResult", json=payload, timeout=5)
    except:
        pass

@app.post("/api/chat")
async def chat_handler(
    payload: RequestBody, 
    background_tasks: BackgroundTasks, 
    x_api_key: Optional[str] = Header(None)
):
    
    if x_api_key != API_KEY_SECRET:
        raise HTTPException(status_code=401, detail="Invalid API Key")

    session_id = payload.sessionId
    incoming_msg = payload.message.text
    
    if session_id not in SESSIONS:
        SESSIONS[session_id] = {"scam_detected": False, "msg_count": 0}
    
    SESSIONS[session_id]["msg_count"] += 1

    if not SESSIONS[session_id]["scam_detected"]:
        detection = agent_brain.detect_scam(incoming_msg)
        
        if detection.get("is_scam"):
            SESSIONS[session_id]["scam_detected"] = True
        else:
            return {"status": "success", "reply": "Message ignored"}

    history_dicts = [msg.dict() for msg in payload.conversationHistory]
    reply_text = agent_brain.generate_agent_reply(history_dicts, incoming_msg)

    if SESSIONS[session_id]["msg_count"] >= 3:
        current_time = int(time.time() * 1000)
        full_history = history_dicts.copy()
        full_history.append({"sender": "scammer", "text": incoming_msg, "timestamp": current_time})
        full_history.append({"sender": "user", "text": reply_text, "timestamp": current_time + 1000})
        
        background_tasks.add_task(send_report, session_id, full_history, SESSIONS[session_id]["msg_count"])

    return {
        "status": "success",
        "reply": reply_text
    }