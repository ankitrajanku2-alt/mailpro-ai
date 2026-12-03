import os
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = FastAPI(title="MailPro AI", version="2.0.0")

class EmailRequest(BaseModel):
    notes: str = Field(min_length=3, max_length=12000)
    tone: str = "Professional"
    category: str = "General"
    language: Literal["English", "Hindi", "Hinglish"] = "English"
    greeting: str = "Standard corporate"
    recipient: str = ""
    action: Literal["generate", "improve", "shorten", "expand", "translate"] = "generate"

class EmailResponse(BaseModel):
    subject: str
    body: str

@app.get("/api/health")
def health():
    return {"status": "ok", "ai_configured": bool(os.getenv("OPENAI_API_KEY"))}

@app.post("/api/generate", response_model=EmailResponse)
def generate_email(payload: EmailRequest):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="OpenAI API key is not configured. Add OPENAI_API_KEY to your .env file and restart the server."
        )

    client = OpenAI(api_key=api_key)
    instructions = """
You are MailPro AI, an expert corporate email writing assistant.
Turn rough notes into clear, natural, accurate business emails.
Preserve the user's intended facts. Never invent dates, amounts, commitments,
attachments, approvals, timelines, names, or promises. If information is missing,
use neutral wording rather than making it up. Correct grammar and spelling.
Understand Hindi and Hinglish notes fluently. Do not mention that you are an AI.
Return only a valid JSON object with exactly two string keys: subject and body.
The body should include an appropriate greeting and professional closing, unless
the requested style clearly calls for a very short message. Do not include the
subject inside the body.
"""
    user_input = f"""
Task: {payload.action}
Rough notes (may be Hindi, Hinglish, or English):
{payload.notes}

Email tone: {payload.tone}
Email category: {payload.category}
Output language: {payload.language}
Greeting preference: {payload.greeting}
Recipient/context: {payload.recipient or "Not specified"}

Instructions for this task:
- generate: create a complete ready-to-send email.
- improve: preserve meaning, improve clarity, grammar, and professionalism.
- shorten: make the email concise without losing key information.
- expand: make it more complete, but do not invent facts.
- translate: express the same meaning naturally in the selected output language.
"""
    try:
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-6.2-astra"),
            instructions=instructions,
            input=user_input,
            text={"format": {"type": "json_object"}},
        )
        import json
        result = json.loads(response.output_text)
        subject = str(result.get("subject", "")).strip()
        body = str(result.get("body", "")).strip()
        if not subject or not body:
            raise ValueError("The model returned an incomplete email.")
        return EmailResponse(subject=subject, body=body)
    except HTTPException:
        raise
    except Exception as exc:
        # Avoid returning credentials or internal stack traces to the browser.
        raise HTTPException(status_code=502, detail=f"AI generation failed: {type(exc).__name__}. Please check server logs.") from exc

@app.get("/")
def home():
    return FileResponse(os.path.join(BASE_DIR, "index.html"))
