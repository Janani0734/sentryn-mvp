"""
Sentryn API — thin HTTP wrapper around core.py

Run with:
    uvicorn api:app --reload --port 8000
"""

from fastapi import FastAPI
from pydantic import BaseModel, field_validator

from core import evaluate, Verdict

app = FastAPI(title="Sentryn — AI Agent Loop Guard")

history_store = {}


class ActionRequest(BaseModel):
    agent_id: str
    action_verb: str
    target_resource: str
    reasoning: str

    @field_validator("agent_id")
    @classmethod
    def agent_id_not_empty(cls, v):
        if not v.strip():
            raise ValueError("agent_id cannot be empty")
        if len(v) > 100:
            raise ValueError("agent_id too long")
        return v.strip()

    @field_validator("action_verb")
    @classmethod
    def action_verb_not_empty(cls, v):
        if not v.strip():
            raise ValueError("action_verb cannot be empty")
        if len(v) > 50:
            raise ValueError("action_verb too long")
        return v.strip().upper()

    @field_validator("target_resource")
    @classmethod
    def target_resource_not_empty(cls, v):
        if not v.strip():
            raise ValueError("target_resource cannot be empty")
        if len(v) > 300:
            raise ValueError("target_resource too long")
        return v.strip()

    @field_validator("reasoning")
    @classmethod
    def reasoning_length_check(cls, v):
        if len(v) > 1000:
            raise ValueError("reasoning exceeds maximum length")
        return v.strip()


@app.post("/evaluate")
def evaluate_action(request: ActionRequest):
    action_text = f"{request.action_verb} {request.target_resource}: {request.reasoning}"
    result = evaluate(request.agent_id, action_text, history_store)

    status_code = 200 if result["verdict"] == Verdict.PROCEED else 423
    return {**result, "status": status_code}


@app.get("/health")
def health():
    return {"status": "Sentryn API online", "agents_tracked": len(history_store)}


@app.get("/")
def root():
    return {"message": "Sentryn — AI Agent Loop Guard", "docs": "/docs"}