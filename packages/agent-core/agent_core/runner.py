import time
import json
from typing import Dict, Any, List, Optional
from agent_core.config import AgentConfig
from agent_core.prompt import PromptBuilder
from llm_providers import LLMProvider
from memory import MemoryService
from guardrails import InputGuardrail, OutputGuardrail
from approvals import ApprovalManager, ApprovalRequiredException
from tools import get_tool, list_registered_tools

class AgentRunner:
    def __init__(
        self,
        config: AgentConfig,
        provider: LLMProvider,
        memory_service: MemoryService,
        approval_manager: ApprovalManager,
        instructions: str = ""
    ):
        self.config = config
        self.provider = provider
        self.memory_service = memory_service
        self.approval_manager = approval_manager
        self.prompt_builder = PromptBuilder(
            agent_name=config.agent.name,
            system_instructions=instructions or config.agent.description or "",
            language=config.agent.language
        )
        
        # Initialize guardrails
        self.input_guardrail = InputGuardrail(
            pii_protection=config.guardrails.pii_protection,
            injection_detection=config.guardrails.prompt_injection_detection
        )
        self.output_guardrail = OutputGuardrail(
            validation_enabled=config.guardrails.output_validation
        )

    async def run(self, conversation_id: str, user_message: str) -> Dict[str, Any]:
        """
        Main execution runner loop.
        """
        # 1. Input Guardrail Check
        sanitized_message = self.input_guardrail.validate_input(user_message)
        
        # Ensure conversation exists
        conv = self.memory_service.get_conversation(conversation_id)
        if not conv:
            raise ValueError(f"Conversation {conversation_id} does not exist.")

        # Save user message to database history
        self.memory_service.add_message(conversation_id, "user", sanitized_message)

        # 2. Gather context and assemble prompt
        # Resolve active tools for this agent
        all_tools = list_registered_tools()
        active_tools = [t for t in all_tools if t["name"] in self.config.tools]
        
        system_prompt = self.prompt_builder.build_system_prompt(
            tools=active_tools,
            approval_rules=self.config.approval.required_for
        )

        # Retrieve short term memory
        max_msg = self.config.memory.short_term.max_messages
        messages = [{"role": "system", "content": system_prompt}]
        history = self.memory_service.get_short_term_messages(conversation_id, limit=max_msg)
        
        # Retrieve long term semantic memory if active
        if self.config.memory.long_term.enabled:
            try:
                # Generate query embedding
                query_vector = await self.provider.embed([sanitized_message])
                if query_vector:
                    semantic_memories = self.memory_service.search_semantic_memories(
                        agent_id=self.config.agent.id,
                        user_id=conv.user_id,
                        query_embedding=query_vector[0],
                        limit=self.config.memory.long_term.retrieval_limit
                    )
                    if semantic_memories:
                        memory_context = "\n".join(
                            [f"- {m['content']} (similarity: {m['similarity']:.2f})" for m in semantic_memories]
                        )
                        messages.append({
                            "role": "system",
                            "content": f"Relevant background context retrieved from long-term memory:\n{memory_context}"
                        })
            except Exception as e:
                # Fallback in case embeddings aren't supported by provider
                print(f"Long-term memory retrieval skipped: {e}")

        # Add history to prompt (excluding the last user message just written, to avoid duplication in history retrieval)
        for h in history[:-1]:
            messages.append({"role": h["role"], "content": h["content"]})
            
        # Append the current sanitized user message
        messages.append({"role": "user", "content": sanitized_message})

        # 3. LLM Request Loop (Supporting up to 5 tool-use cycles)
        max_cycles = 5
        assistant_reply = ""
        tool_status = "none"

        for cycle in range(max_cycles):
            # Call the LLM provider
            response = await self.provider.chat(
                messages=messages,
                tools=active_tools,
                temperature=self.config.provider.temperature,
                max_tokens=self.config.provider.max_tokens
            )

            assistant_reply = response.get("content", "")
            tool_calls = response.get("tool_calls", [])

            # If no tools called, we're done
            if not tool_calls:
                break

            # Handle tool calls
            for tc in tool_calls:
                tool_name = tc["name"]
                args = tc["arguments"]
                
                # Fetch tool
                try:
                    tool = get_tool(tool_name)
                except KeyError:
                    # Tool not registered
                    tool_result = f"Error: Tool '{tool_name}' not found."
                    messages.append({"role": "assistant", "content": f"I tried to use tool '{tool_name}' but it is not available."})
                    messages.append({"role": "user", "content": tool_result})
                    continue

                # Create the tool execution record
                exec_record = self.memory_service.create_tool_execution(
                    conversation_id=conversation_id,
                    agent_id=self.config.agent.id,
                    tool_name=tool_name,
                    arguments=args
                )

                # Check if approval is needed
                requires_appr = self.approval_manager.requires_approval(
                    tool_name=tool_name,
                    required_tools=self.config.approval.required_for,
                    tool_requires_approval_flag=tool.requires_approval
                )

                if requires_appr:
                    # Create approval request in the database
                    appr_req = self.approval_manager.request_approval(
                        agent_id=self.config.agent.id,
                        tool_execution_id=exec_record.id,
                        risk_level="high" if tool.permission_level in ("financial", "delete") else "medium"
                    )
                    
                    # Return block response detailing pending approval
                    response_text = f"Action '{tool_name}' requires approval. I have queued it with request ID {appr_req.id}. Please approve it in the Web Dashboard."
                    self.memory_service.add_message(conversation_id, "assistant", response_text)
                    return {
                        "content": response_text,
                        "status": "pending_approval",
                        "approval_id": appr_req.id,
                        "tool_execution_id": exec_record.id,
                        "tool_name": tool_name,
                        "arguments": args
                    }

                # Otherwise, execute the tool immediately
                start_time = time.time()
                try:
                    # Run input checks
                    validated_args = tool.validate_arguments(args)
                    result_data = await tool.execute(**validated_args)
                    duration = time.time() - start_time
                    result_str = json.dumps(result_data)
                    self.memory_service.update_tool_execution(exec_record.id, "success", result_str, duration)
                except Exception as err:
                    duration = time.time() - start_time
                    result_str = f"Error: {str(err)}"
                    self.memory_service.update_tool_execution(exec_record.id, "failed", result_str, duration)

                # Add reasoning & results to LLM messages context
                messages.append({
                    "role": "assistant", 
                    "content": assistant_reply or f"Executing tool {tool_name}..."
                })
                messages.append({
                    "role": "user", 
                    "content": f"Tool '{tool_name}' execution result: {result_str}"
                })

        # 4. Output Guardrail Check
        final_reply = self.output_guardrail.clean_output(assistant_reply)

        # Save assistant response to memory
        self.memory_service.add_message(conversation_id, "assistant", final_reply)

        return {
            "content": final_reply,
            "status": "completed"
        }
