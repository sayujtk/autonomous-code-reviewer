import os
from dotenv import load_dotenv
load_dotenv()

from celery import Celery
from src.agents.graph import app_graph
from src.db.database import SessionLocal, init_db
from src.db.models import ReviewSession, AgentExecution

init_db()

redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
celery_app = Celery("code_reviewer", broker=redis_url, backend=redis_url)

@celery_app.task(bind=True, name="trigger_review_task")
def trigger_review_task(self, code: str, lang: str):
    db = SessionLocal()
    try:
        initial_state = {"code_input": code, "language": lang}
        print(f"Starting review for task {self.request.id}...")
        
        result_state = app_graph.invoke(initial_state)
        
        bug_data = result_state.get("bug_report").model_dump() if result_state.get("bug_report") else {}
        complexity_data = result_state.get("complexity_report").model_dump() if result_state.get("complexity_report") else {}
        
        new_session = ReviewSession(input_hash="temp_hash", status="COMPLETED", raw_code=code)
        db.add(new_session)
        db.flush() 

        bug_exec = AgentExecution(session_id=new_session.id, agent_type="BUG", model_used="llama-3.3-70b-versatile", output_payload=bug_data)
        comp_exec = AgentExecution(session_id=new_session.id, agent_type="COMPLEXITY", model_used="llama-3.3-70b-versatile", output_payload=complexity_data)
        
        db.add_all([bug_exec, comp_exec])
        db.commit()
        
        print(f"Task {self.request.id} completed and saved to DB.")
        return {"status": "success", "session_id": str(new_session.id)}

    except Exception as e:
        db.rollback()
        print(f"Task Failed: {str(e)}")
        return {"status": "failed", "error": str(e)}
    finally:
        db.close()