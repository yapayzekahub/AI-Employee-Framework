import datetime
import uuid
import json
from sqlalchemy import Column, String, Text, Integer, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from memory.database import Base, engine

# Check for pgvector availability dynamically based on database dialect
is_postgresql = engine.dialect.name == "postgresql"

if is_postgresql:
    try:
        from pgvector.sqlalchemy import Vector
        EmbeddingType = Vector(1536)  # Default embedding size (e.g. OpenAI text-embedding-3-small)
    except ImportError:
        EmbeddingType = JSON
else:
    EmbeddingType = JSON

class AgentModel(Base):
    __tablename__ = "agents"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    version = Column(String, default="0.1.0")
    status = Column(String, default="active")
    provider = Column(String, nullable=False)
    model = Column(String, nullable=False)
    configuration = Column(JSON, nullable=True)  # Full agent.yaml equivalent config
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    conversations = relationship("ConversationModel", back_populates="agent", cascade="all, delete-orphan")

class ConversationModel(Base):
    __tablename__ = "conversations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String, ForeignKey("agents.id"), nullable=False)
    user_id = Column(String, index=True, nullable=False)
    channel = Column(String, default="api")
    status = Column(String, default="active")
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    agent = relationship("AgentModel", back_populates="conversations")
    messages = relationship("MessageModel", back_populates="conversation", cascade="all, delete-orphan")

class MessageModel(Base):
    __tablename__ = "messages"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String, ForeignKey("conversations.id"), nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    token_count = Column(Integer, default=0)
    metadata_json = Column(JSON, name="metadata", nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    conversation = relationship("ConversationModel", back_populates="messages")

class ToolExecutionModel(Base):
    __tablename__ = "tool_executions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String, ForeignKey("conversations.id"), nullable=False)
    agent_id = Column(String, ForeignKey("agents.id"), nullable=False)
    tool_name = Column(String, nullable=False)
    arguments = Column(JSON, nullable=False)
    result = Column(Text, nullable=True)
    status = Column(String, default="pending")  # pending, success, failed, approval_required
    duration = Column(Float, nullable=True)  # in seconds
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class MemoryModel(Base):
    __tablename__ = "memories"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String, ForeignKey("agents.id"), nullable=False)
    user_id = Column(String, index=True, nullable=False)
    memory_type = Column(String, default="semantic")  # short_term, long_term, semantic
    content = Column(Text, nullable=False)
    embedding = Column(EmbeddingType, nullable=True)
    importance = Column(Float, default=1.0)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class ApprovalModel(Base):
    __tablename__ = "approvals"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String, ForeignKey("agents.id"), nullable=False)
    tool_execution_id = Column(String, ForeignKey("tool_executions.id"), nullable=False)
    risk_level = Column(String, default="low")  # low, medium, high
    status = Column(String, default="pending")  # pending, approved, rejected
    requested_by = Column(String, default="system")
    reviewed_by = Column(String, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
