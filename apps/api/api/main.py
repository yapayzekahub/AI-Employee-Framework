import os
import time
import json
import logging
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

# Import framework packages
from memory import engine, Base, SessionLocal, get_db, AgentModel, ConversationModel, MessageModel, ToolExecutionModel, ApprovalModel, MemoryService
from agent_core import AgentConfig, AgentRunner
from llm_providers import get_provider
from approvals import ApprovalManager
from tools import list_registered_tools

# Configure Logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ai-employee-api")

# Initialize DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI Employee OS API", version="0.1.0")

# Enable CORS for Next.js Dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Seed template agents in database at startup
def seed_default_agents():
    db = SessionLocal()
    try:
        support_agent = db.query(AgentModel).filter(AgentModel.slug == "customer-support").first()
        if not support_agent:
            agent = AgentModel(
                id="customer-support",
                name="Pelin",
                slug="customer-support",
                description="Customer support and product assistant",
                version="0.1.0",
                status="active",
                provider="openai",
                model="gpt-4o",
                configuration={
                    "agent": {
                        "id": "customer-support",
                        "name": "Pelin",
                        "version": "0.1.0",
                        "description": "Customer support and product assistant",
                        "language": "tr"
                    },
                    "provider": {
                        "name": "openai",
                        "model": "gpt-4o",
                        "temperature": 0.3,
                        "max_tokens": 2000
                    },
                    "memory": {
                        "short_term": {"enabled": True, "max_messages": 20},
                        "long_term": {"enabled": True, "provider": "sqlite", "retrieval_limit": 5}
                    },
                    "tools": ["product_search", "customer_lookup", "create_order"],
                    "approval": {
                        "required_for": ["create_order"]
                    },
                    "guardrails": {
                        "pii_protection": True,
                        "prompt_injection_detection": True,
                        "output_validation": True
                    }
                }
            )
            db.add(agent)
            
        sales_agent = db.query(AgentModel).filter(AgentModel.slug == "sales-agent").first()
        if not sales_agent:
            agent2 = AgentModel(
                id="sales-agent",
                name="Selim",
                slug="sales-agent",
                description="Sales and product advisor assistant",
                version="0.1.0",
                status="active",
                provider="openai",
                model="gpt-4o",
                configuration={
                    "agent": {
                        "id": "sales-agent",
                        "name": "Selim",
                        "version": "0.1.0",
                        "description": "Sales and product advisor assistant",
                        "language": "tr"
                    },
                    "provider": {
                        "name": "openai",
                        "model": "gpt-4o",
                        "temperature": 0.5,
                        "max_tokens": 2000
                    },
                    "memory": {
                        "short_term": {"enabled": True, "max_messages": 20},
                        "long_term": {"enabled": True, "provider": "sqlite", "retrieval_limit": 5}
                    },
                    "tools": ["product_search", "customer_lookup"],
                    "approval": {
                        "required_for": []
                    },
                    "guardrails": {
                        "pii_protection": True,
                        "prompt_injection_detection": True,
                        "output_validation": True
                    }
                }
            )
            db.add(agent2)
            
        db.commit()
    except Exception as e:
        logger.error(f"Error seeding agents: {e}")
    finally:
        db.close()

seed_default_agents()

# --- Request / Response Schemas ---

class AgentRunRequest(BaseModel):
    message: str
    user_id: str = "anonymous"
    channel: str = "api"

# --- Endpoints ---

@app.get("/api/v1/health")
def health_check():
    return {"status": "ok", "timestamp": time.time()}

@app.get("/api/v1/agents")
def get_agents(db: Session = Depends(get_db)):
    agents = db.query(AgentModel).all()
    return [
        {
            "id": a.id,
            "name": a.name,
            "slug": a.slug,
            "description": a.description,
            "version": a.version,
            "status": a.status,
            "provider": a.provider,
            "model": a.model,
            "configuration": a.configuration
        }
        for a in agents
    ]

@app.post("/api/v1/agents/{agent_id}/run")
async def run_agent(agent_id: str, request: AgentRunRequest, db: Session = Depends(get_db)):
    # 1. Resolve agent from DB
    agent_record = db.query(AgentModel).filter((AgentModel.id == agent_id) | (AgentModel.slug == agent_id)).first()
    if not agent_record:
        raise HTTPException(status_code=404, detail="Agent not found")

    # 2. Parse configuration
    config = AgentConfig(**agent_record.configuration)

    # 3. Wire execution components
    provider = get_provider(config.provider.name, model=config.provider.model)
    memory_service = MemoryService(db)
    approval_manager = ApprovalManager(memory_service)

    # 4. Resolve or create active conversation for the user
    conv = db.query(ConversationModel).filter(
        ConversationModel.agent_id == agent_record.id,
        ConversationModel.user_id == request.user_id,
        ConversationModel.status == "active"
    ).order_by(ConversationModel.created_at.desc()).first()

    if not conv:
        conv = memory_service.create_conversation(agent_record.id, request.user_id, request.channel)

    # 5. Initialize loop runner
    runner = AgentRunner(
        config=config,
        provider=provider,
        memory_service=memory_service,
        approval_manager=approval_manager,
        instructions=agent_record.description or ""
    )

    try:
        response = await runner.run(conv.id, request.message)
        return {
            "conversation_id": conv.id,
            "response": response["content"],
            "status": response.get("status", "completed"),
            "approval_id": response.get("approval_id"),
            "tool_execution_id": response.get("tool_execution_id")
        }
    except Exception as e:
        logger.error(f"Error in runner: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/conversations/{conversation_id}")
def get_conversation_history(conversation_id: str, db: Session = Depends(get_db)):
    conv = db.query(ConversationModel).filter(ConversationModel.id == conversation_id).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = db.query(MessageModel).filter(MessageModel.conversation_id == conversation_id).order_by(MessageModel.created_at.asc()).all()
    tool_runs = db.query(ToolExecutionModel).filter(ToolExecutionModel.conversation_id == conversation_id).order_by(ToolExecutionModel.created_at.asc()).all()

    return {
        "conversation": {
            "id": conv.id,
            "agent_id": conv.agent_id,
            "user_id": conv.user_id,
            "channel": conv.channel,
            "status": conv.status,
            "summary": conv.summary,
            "created_at": conv.created_at.isoformat()
        },
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "token_count": m.token_count,
                "metadata": m.metadata_json,
                "created_at": m.created_at.isoformat()
            }
            for m in messages
        ],
        "tool_runs": [
            {
                "id": t.id,
                "tool_name": t.tool_name,
                "arguments": t.arguments,
                "result": t.result,
                "status": t.status,
                "duration": t.duration,
                "created_at": t.created_at.isoformat()
            }
            for t in tool_runs
        ]
    }

@app.get("/api/v1/approvals")
def list_approvals(db: Session = Depends(get_db)):
    approvals = db.query(ApprovalModel).filter(ApprovalModel.status == "pending").all()
    results = []
    for app in approvals:
        tool_run = db.query(ToolExecutionModel).filter(ToolExecutionModel.id == app.tool_execution_id).first()
        results.append({
            "id": app.id,
            "agent_id": app.agent_id,
            "tool_execution_id": app.tool_execution_id,
            "risk_level": app.risk_level,
            "status": app.status,
            "created_at": app.created_at.isoformat(),
            "tool_name": tool_run.tool_name if tool_run else "unknown",
            "arguments": tool_run.arguments if tool_run else {}
        })
    return results

@app.post("/api/v1/approvals/{approval_id}/approve")
def approve_request(approval_id: str, db: Session = Depends(get_db)):
    memory_service = MemoryService(db)
    approval_manager = ApprovalManager(memory_service)
    try:
        success = approval_manager.process_approval(approval_id, "approved")
        return {"success": success, "status": "approved"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/api/v1/approvals/{approval_id}/reject")
def reject_request(approval_id: str, db: Session = Depends(get_db)):
    memory_service = MemoryService(db)
    approval_manager = ApprovalManager(memory_service)
    try:
        success = approval_manager.process_approval(approval_id, "rejected")
        return {"success": success, "status": "rejected"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
