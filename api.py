from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel

from agent import agent

app = FastAPI(title="AI SQL Analyst")

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask(q: Question):
    result = agent.invoke({"question": q.question})
    if result["error"]:
        raise HTTPException(422, "Could not answer that question")
    return jsonable_encoder(
        {k: result[k] for k in ("sql", "headers", "rows")})