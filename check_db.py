from src.db.database import SessionLocal
from src.db.models import AgentExecution

db = SessionLocal()
# Get all AI executions from the database
executions = db.query(AgentExecution).all()

for exec in executions:
    print(f"\n=== AI Agent: {exec.agent_type} ===")
    print(exec.output_payload)

db.close()