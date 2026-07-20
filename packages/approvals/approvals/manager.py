from typing import List, Dict, Any
from memory.service import MemoryService
from memory.models import ApprovalModel, ToolExecutionModel

class ApprovalRequiredException(Exception):
    def __init__(self, approval_id: str, tool_name: str, arguments: Dict[str, Any]):
        self.approval_id = approval_id
        self.tool_name = tool_name
        self.arguments = arguments
        super().__init__(f"Tool execution '{tool_name}' requires human approval. Request ID: {approval_id}")

class ApprovalManager:
    def __init__(self, memory_service: MemoryService):
        self.memory_service = memory_service

    def requires_approval(self, tool_name: str, required_tools: List[str], tool_requires_approval_flag: bool) -> bool:
        """
        Determines if a tool execution requires human approval.
        Check against the agent config list and the tool class flag.
        """
        if tool_name in required_tools:
            return True
        return tool_requires_approval_flag

    def request_approval(self, agent_id: str, tool_execution_id: str, risk_level: str = "medium") -> ApprovalModel:
        """
        Creates an approval request in the database and marks the execution as pending approval.
        """
        return self.memory_service.create_approval_request(
            agent_id=agent_id,
            tool_execution_id=tool_execution_id,
            risk_level=risk_level
        )

    def get_pending_approvals(self, agent_id: str = None) -> List[ApprovalModel]:
        db = self.memory_service.db
        query = db.query(ApprovalModel).filter(ApprovalModel.status == "pending")
        if agent_id:
            query = query.filter(ApprovalModel.agent_id == agent_id)
        return query.all()

    def process_approval(self, approval_id: str, decision: str, reviewer: str = "admin") -> bool:
        """
        Processes approval decision: 'approved' or 'rejected'.
        Updates the tool execution status to reflect this choice.
        """
        db = self.memory_service.db
        approval = db.query(ApprovalModel).filter(ApprovalModel.id == approval_id).first()
        if not approval:
            raise ValueError(f"Approval request {approval_id} not found.")

        if decision not in ("approved", "rejected"):
            raise ValueError("Decision must be 'approved' or 'rejected'.")

        import datetime
        approval.status = decision
        approval.reviewed_by = reviewer
        approval.reviewed_at = datetime.datetime.utcnow()

        # Update the related tool execution status
        execution = db.query(ToolExecutionModel).filter(ToolExecutionModel.id == approval.tool_execution_id).first()
        if execution:
            execution.status = "pending" if decision == "approved" else "rejected"

        db.commit()
        return True
