import json
import datetime
import numpy as np
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from memory.models import ConversationModel, MessageModel, MemoryModel, ToolExecutionModel, ApprovalModel, AgentModel

def get_cosine_similarity(v1: List[float], v2: List[float]) -> float:
    dot = np.dot(v1, v2)
    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0
    return float(dot / (norm1 * norm2))

class MemoryService:
    def __init__(self, db: Session):
        self.db = db

    # --- Short-term memory (Conversation & Messages) ---

    def create_conversation(self, agent_id: str, user_id: str, channel: str = "api") -> ConversationModel:
        conv = ConversationModel(agent_id=agent_id, user_id=user_id, channel=channel)
        self.db.add(conv)
        self.db.commit()
        self.db.refresh(conv)
        return conv

    def get_conversation(self, conversation_id: str) -> Optional[ConversationModel]:
        return self.db.query(ConversationModel).filter(ConversationModel.id == conversation_id).first()

    def get_short_term_messages(self, conversation_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        messages = (
            self.db.query(MessageModel)
            .filter(MessageModel.conversation_id == conversation_id)
            .order_by(MessageModel.created_at.asc())
            .all()
        )
        # Limit to the last N messages
        recent_messages = messages[-limit:] if len(messages) > limit else messages
        return [
            {
                "role": m.role,
                "content": m.content,
                "token_count": m.token_count,
                "metadata": m.metadata_json,
                "created_at": m.created_at.isoformat()
            }
            for m in recent_messages
        ]

    def add_message(self, conversation_id: str, role: str, content: str, token_count: int = 0, metadata: Dict[str, Any] = None) -> MessageModel:
        msg = MessageModel(
            conversation_id=conversation_id,
            role=role,
            content=content,
            token_count=token_count,
            metadata_json=metadata
        )
        self.db.add(msg)
        
        # Also update the updated_at on the conversation
        conv = self.db.query(ConversationModel).filter(ConversationModel.id == conversation_id).first()
        if conv:
            conv.updated_at = datetime.datetime.utcnow()
            
        self.db.commit()
        self.db.refresh(msg)
        return msg

    # --- Long-term & Semantic memory ---

    def add_semantic_memory(self, agent_id: str, user_id: str, content: str, embedding: List[float], importance: float = 1.0) -> MemoryModel:
        mem = MemoryModel(
            agent_id=agent_id,
            user_id=user_id,
            memory_type="semantic",
            content=content,
            embedding=embedding if isinstance(embedding, list) else list(embedding),
            importance=importance
        )
        self.db.add(mem)
        self.db.commit()
        self.db.refresh(mem)
        return mem

    def search_semantic_memories(self, agent_id: str, user_id: str, query_embedding: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        # Fetch candidate memories for this agent and user
        memories = (
            self.db.query(MemoryModel)
            .filter(MemoryModel.agent_id == agent_id, MemoryModel.user_id == user_id, MemoryModel.memory_type == "semantic")
            .all()
        )

        results = []
        for m in memories:
            emb = m.embedding
            if not emb:
                continue
            if isinstance(emb, str):
                try:
                    emb = json.loads(emb)
                except Exception:
                    continue
            
            similarity = get_cosine_similarity(query_embedding, emb)
            results.append({
                "content": m.content,
                "importance": m.importance,
                "similarity": similarity,
                "created_at": m.created_at.isoformat()
            })

        # Sort by similarity descending
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:limit]

    # --- Tool Executions ---

    def create_tool_execution(self, conversation_id: str, agent_id: str, tool_name: str, arguments: Dict[str, Any], status: str = "pending") -> ToolExecutionModel:
        exe = ToolExecutionModel(
            conversation_id=conversation_id,
            agent_id=agent_id,
            tool_name=tool_name,
            arguments=arguments,
            status=status
        )
        self.db.add(exe)
        self.db.commit()
        self.db.refresh(exe)
        return exe

    def update_tool_execution(self, execution_id: str, status: str, result: str = None, duration: float = None) -> Optional[ToolExecutionModel]:
        exe = self.db.query(ToolExecutionModel).filter(ToolExecutionModel.id == execution_id).first()
        if exe:
            exe.status = status
            if result is not None:
                exe.result = result
            if duration is not None:
                exe.duration = duration
            self.db.commit()
            self.db.refresh(exe)
        return exe

    # --- Approvals ---

    def create_approval_request(self, agent_id: str, tool_execution_id: str, risk_level: str = "low") -> ApprovalModel:
        appr = ApprovalModel(
            agent_id=agent_id,
            tool_execution_id=tool_execution_id,
            risk_level=risk_level,
            status="pending"
        )
        self.db.add(appr)
        
        # Update tool execution to indicate it is waiting for approval
        self.update_tool_execution(tool_execution_id, status="approval_required")
        
        self.db.commit()
        self.db.refresh(appr)
        return appr
