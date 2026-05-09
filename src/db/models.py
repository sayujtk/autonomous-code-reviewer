import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, Float
from sqlalchemy.dialects.postgresql import UUID, JSONB, ENUM
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class ReviewSession(Base):
    __tablename__ = 'review_sessions'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    input_hash = Column(String(64), index=True, nullable=False) # SHA256 of code
    status = Column(String(20), default="PENDING") # PENDING, PROCESSING, COMPLETED, FAILED
    raw_code = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    executions = relationship("AgentExecution", back_populates="session")

class AgentExecution(Base):
    __tablename__ = 'agent_executions'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey('review_sessions.id'))
    agent_type = Column(String(50)) # e.g., 'BUG', 'COMPLEXITY'
    model_used = Column(String(50))
    latency_ms = Column(Integer)
    output_payload = Column(JSONB) # Stores the structured JSON from the AI
    
    session = relationship("ReviewSession", back_populates="executions")