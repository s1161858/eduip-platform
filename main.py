from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests
import os
from dotenv import load_dotenv

# 載入環境變數
load_dotenv()
API_KEY = os.getenv("DEEPSEEK_API_KEY")

app = FastAPI()

# 掛載靜態檔案目錄 (讓前端能讀取 HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

# 定義首頁路由 (數據大堂)
@app.get("/")
async def serve_index():
    return FileResponse("static/index.html")

# 定義工作檯路由
@app.get("/workspace")
async def serve_workspace():
    return FileResponse("static/workspace.html")

# 接收前端對話請求的模型
class ChatRequest(BaseModel):
    messages: list

# 建立一個 API 端點，專門幫前端呼叫 DeepSeek
@app.post("/api/chat")
async def chat_with_ai(request: ChatRequest):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "deepseek-chat",
        "messages": request.messages,
        "temperature": 0.7,
        "max_tokens": 2500
    }

    try:
        response = requests.post("https://api.deepseek.com/chat/completions", headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=str(e))