import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI

load_dotenv()



app = FastAPI(title="LLM API")

@app.get("/")
async def read_root():
  return {"message":"guys"}

client = OpenAI(
  api_key=os.getenv("OPENROUTER_API_KEY"),
  base_url="https://openrouter.ai/api/v1"
  
)

class ChatRequest(BaseModel):
  message:str


@app.post("/chat")
def chat(request: ChatRequest):
  
  response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    message=[
      {
        "role":"user",
        "content": request.message
      }
    ]
  )
  
  return {
    "response":response.choices[0].message.content
  }
  