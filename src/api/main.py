import hashlib
from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel
from src.worker.celery_app import trigger_review_task, celery_app
from celery.result import AsyncResult


app = FastAPI(title="Autonomous Code Review API")

class CodeReviewRequest(BaseModel):
    code: str
    language: str

class CodeReviewResponse(BaseModel):
    task_id: str
    status: str

@app.post("/api/v1/reviews", response_model=CodeReviewResponse, status_code=status.HTTP_202_ACCEPTED)
async def submit_review(payload: CodeReviewRequest):
    # 1. Hash the input to check for exact duplicates later (Caching Strategy)
    code_hash = hashlib.sha256(payload.code.encode('utf-8')).hexdigest()
    
    # 2. In a real flow, we save to DB here as "PENDING" and get an ID.
    # review_id = await db.create_review(hash=code_hash, code=payload.code)
    
    # 3. Drop task into Redis queue via Celery
    task = trigger_review_task.delay(code=payload.code, lang=payload.language)
    
    # 4. Return immediately to the client
    return CodeReviewResponse(task_id=task.id, status="PENDING")

@app.get("/api/v1/reviews/{task_id}")
async def get_review_status(task_id: str):
    # Fetch the task directly from the redi/celery
    task = AsyncResult(task_id, app=celery_app)
    
    response = {
        "task_id" : task_id,
        "status"  : task.state
    }

    #if AI finishes, get the results

    if task.state == "SUCCESS":
        response["result"] = task.result
    elif task.state == "FAILURE":
        response["error"] = str(task.info) 
    
    return response

