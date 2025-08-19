"""
LangGraph Memory-Enhanced Claude Agent
Integrates LangGraph workflow with memory system for enhanced context and future extensibility.
"""

import asyncio
import logging
from typing import TypedDict, List, Optional, Any, Dict, AsyncGenerator
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from claude_code_sdk import query, ClaudeCodeOptions, Message
from pathlib import Path

# Import memory components
from memory_layer.mem0_manager import Mem0Manager
from memory_layer.simplified_mem0_integration_service import SimplifiedMem0IntegrationService
from vector.vector_service import VectorService

logger = logging.getLogger(__name__)


class MemoryEnhancedAgentState(TypedDict):
    """State for the memory-enhanced LangGraph workflow"""
    messages: List[BaseMessage]
    task: str
    session_id: str
    
    # Memory-related state
    memory_context: List[Dict[str, Any]]
    enhanced_context: List[Dict[str, Any]]
    memory_retrieval_count: int
    
    # Claude execution state
    claude_code_result: Optional[str]
    claude_code_metadata: Optional[Dict[str, Any]]
    
    # Workflow control
    error: Optional[str]
    execution_complete: bool


class LangGraphMemoryEnhancedAgent:
    """
    LangGraph-based memory-enhanced Claude agent with modular workflow design.
    Designed for future extensibility with additional specialized agents.
    """
    
    def __init__(self, 
                 memory_manager: Mem0Manager = None,
                 vector_service: VectorService = None,
                 enhanced_integration_service: SimplifiedMem0IntegrationService = None,
                 permission_mode: str = "acceptEdits"):
        """
        Initialize the LangGraph memory-enhanced agent.
        
        Args:
            memory_manager: mem0 memory manager
            vector_service: Vector similarity service
            enhanced_integration_service: Enhanced memory integration service
            permission_mode: Claude Code SDK permission mode
        """
        self.memory_manager = memory_manager
        self.vector_service = vector_service
        self.enhanced_integration = enhanced_integration_service
        self.permission_mode = permission_mode
        
        # Build the LangGraph workflow
        self.workflow = self._build_workflow()
        
    def _build_workflow(self) -> StateGraph:
        """
        Build the LangGraph workflow with memory enhancement nodes.
        This modular design allows for easy addition of new agent nodes.
        """
        workflow = StateGraph(MemoryEnhancedAgentState)
        
        # Add workflow nodes
        workflow.add_node("memory_retrieval", self._memory_retrieval_node)
        workflow.add_node("context_enhancement", self._context_enhancement_node)
        workflow.add_node("claude_execution", self._claude_execution_node)
        workflow.add_node("memory_storage", self._memory_storage_node)
        
        # Define workflow edges
        workflow.set_entry_point("memory_retrieval")
        workflow.add_edge("memory_retrieval", "context_enhancement")
        workflow.add_edge("context_enhancement", "claude_execution")
        workflow.add_edge("claude_execution", "memory_storage")
        workflow.add_edge("memory_storage", END)
        
        # Add conditional edges for error handling
        workflow.add_conditional_edges(
            "memory_retrieval",
            self._should_continue_after_memory,
            {
                "continue": "context_enhancement",
                "skip_to_claude": "claude_execution",
                "error": END
            }
        )
        
        workflow.add_conditional_edges(
            "context_enhancement",
            self._should_continue_after_context,
            {
                "continue": "claude_execution",
                "error": END
            }
        )
        
        workflow.add_conditional_edges(
            "claude_execution",
            self._should_continue_after_claude,
            {
                "continue": "memory_storage",
                "error": END
            }
        )
        
        return workflow.compile()
    
    async def _memory_retrieval_node(self, state: MemoryEnhancedAgentState) -> MemoryEnhancedAgentState:
        """
        Node 1: Retrieve relevant context from memory systems.
        This node can be extended to include additional memory sources.
        """
        logger.info("🧠 Memory Retrieval Node: Starting context retrieval")
        
        try:
            memory_context = []
            retrieval_count = 0
            
            if self.enhanced_integration:
                # Get enhanced context from memory integration service
                context_items = await self.enhanced_integration.get_enhanced_context(
                    state["task"], max_items=5
                )
                
                memory_context = [
                    f"Memory: {item.get('content', '')[:100]}..." 
                    for item in context_items[:3]
                ]
                retrieval_count = len(context_items)
                
                logger.info(f"📊 Retrieved {retrieval_count} memory items")
                
                return {
                    **state,
                    "memory_context": memory_context,
                    "enhanced_context": context_items,
                    "memory_retrieval_count": retrieval_count
                }
            else:
                logger.warning("⚠️ Memory integration service not available")
                return {
                    **state,
                    "memory_context": [],
                    "enhanced_context": [],
                    "memory_retrieval_count": 0
                }
                
        except Exception as e:
            logger.error(f"❌ Memory retrieval error: {e}")
            return {
                **state,
                "memory_context": [],
                "enhanced_context": [],
                "memory_retrieval_count": 0,
                "error": f"Memory retrieval failed: {str(e)}"
            }
    
    async def _context_enhancement_node(self, state: MemoryEnhancedAgentState) -> MemoryEnhancedAgentState:
        """
        Node 2: Enhance the task prompt with retrieved memory context.
        This node can be extended to include additional context processing.
        """
        logger.info("🔧 Context Enhancement Node: Enhancing prompt with memory")
        
        try:
            enhanced_task = state["task"]
            context_items = state.get("enhanced_context", [])
            
            if context_items:
                # Build enhanced prompt with memory context
                context_text = "\n".join([
                    f"Context {i+1}: {item.get('content', '')}" 
                    for i, item in enumerate(context_items[:3])
                ])
                
                enhanced_task = f"## Previous Context:\n{context_text}\n\n## Current Task:\n{state['task']}"
                
                logger.info(f"✅ Enhanced prompt with {len(context_items)} context items")
            else:
                logger.info("📝 No context enhancement needed")
            
            return {
                **state,
                "task": enhanced_task
            }
            
        except Exception as e:
            logger.error(f"❌ Context enhancement error: {e}")
            return {
                **state,
                "error": f"Context enhancement failed: {str(e)}"
            }
    
    async def _claude_execution_node(self, state: MemoryEnhancedAgentState) -> MemoryEnhancedAgentState:
        """
        Node 3: Execute the task using Claude Code SDK.
        This node handles the core agent execution.
        """
        logger.info("🤖 Claude Execution Node: Executing task with Claude")
        
        try:
            # Create generated_files directory if it doesn't exist
            generated_files_dir = Path.cwd().parent / "generated_files"
            generated_files_dir.mkdir(exist_ok=True)
            
            # Configure Claude Code options to use generated_files directory
            options = ClaudeCodeOptions(
                permission_mode=self.permission_mode,
                cwd=generated_files_dir,
                allowed_tools=["read_file", "list_files", "write_to_file", "replace_in_file", "execute_command"]
            )
            
            result_data = {
                "result": None,
                "metadata": {},
                "error": None
            }
            
            # Execute with Claude Code SDK
            async for message in query(prompt=state["task"], options=options):
                if hasattr(message, 'subtype') and message.subtype == 'success':
                    result_data["result"] = getattr(message, 'result', None)
                    result_data["metadata"] = {
                        "total_cost_usd": getattr(message, 'total_cost_usd', 0),
                        "duration_ms": getattr(message, 'duration_ms', 0),
                        "num_turns": getattr(message, 'num_turns', 0),
                        "session_id": getattr(message, 'session_id', None)
                    }
            
            if result_data["error"]:
                return {
                    **state,
                    "error": f"Claude execution failed: {result_data['error']}"
                }
            
            logger.info("✅ Claude execution completed successfully")
            
            return {
                **state,
                "messages": state["messages"] + [AIMessage(content=result_data["result"] or "Task completed")],
                "claude_code_result": result_data["result"],
                "claude_code_metadata": result_data["metadata"],
                "execution_complete": True
            }
            
        except Exception as e:
            logger.error(f"❌ Claude execution error: {e}")
            return {
                **state,
                "error": f"Claude execution failed: {str(e)}"
            }
    
    async def _memory_storage_node(self, state: MemoryEnhancedAgentState) -> MemoryEnhancedAgentState:
        """
        Node 4: Store the conversation and results in memory for future use.
        This node can be extended to include additional storage mechanisms.
        """
        logger.info("💾 Memory Storage Node: Storing conversation in memory")
        
        try:
            if state.get("claude_code_result") and self.memory_manager:
                # Extract original task (before context enhancement)
                original_messages = state.get("messages", [])
                original_task = original_messages[0].content if original_messages else state["task"]
                
                # Store conversation in memory
                self.memory_manager.add_conversation(
                    user_message=original_task,
                    assistant_response=state["claude_code_result"],
                    session_id=state["session_id"],
                    context_used=state.get("enhanced_context", [])
                )
                
                logger.info("✅ Conversation stored in memory")
            else:
                logger.info("📝 No memory storage needed or memory manager unavailable")
            
            return state
            
        except Exception as e:
            logger.error(f"❌ Memory storage error: {e}")
            # Don't fail the entire workflow for storage errors
            return state
    
    # Conditional edge functions
    def _should_continue_after_memory(self, state: MemoryEnhancedAgentState) -> str:
        """Determine next step after memory retrieval"""
        if state.get("error"):
            return "error"
        elif state.get("memory_retrieval_count", 0) > 0:
            return "continue"
        else:
            return "skip_to_claude"
    
    def _should_continue_after_context(self, state: MemoryEnhancedAgentState) -> str:
        """Determine next step after context enhancement"""
        return "error" if state.get("error") else "continue"
    
    def _should_continue_after_claude(self, state: MemoryEnhancedAgentState) -> str:
        """Determine next step after Claude execution"""
        return "error" if state.get("error") else "continue"
    
    # Public interface methods
    async def execute_with_memory(self, prompt: str, session_id: str) -> Dict[str, Any]:
        """
        Execute task with memory enhancement using LangGraph workflow.
        
        Args:
            prompt: User task prompt
            session_id: Session identifier
            
        Returns:
            Dictionary with execution results and metadata
        """
        logger.info(f"🚀 Starting LangGraph memory-enhanced execution for session: {session_id}")
        
        # Initialize workflow state
        initial_state: MemoryEnhancedAgentState = {
            "messages": [HumanMessage(content=prompt)],
            "task": prompt,
            "session_id": session_id,
            "memory_context": [],
            "enhanced_context": [],
            "memory_retrieval_count": 0,
            "claude_code_result": None,
            "claude_code_metadata": None,
            "error": None,
            "execution_complete": False
        }
        
        try:
            # Execute the LangGraph workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            # Format response
            return {
                "result": final_state.get("claude_code_result"),
                "metadata": final_state.get("claude_code_metadata", {}),
                "memory_context": final_state.get("memory_context", []),
                "memory_retrieval_count": final_state.get("memory_retrieval_count", 0),
                "error": final_state.get("error"),
                "success": final_state.get("error") is None
            }
            
        except Exception as e:
            logger.error(f"❌ LangGraph workflow execution failed: {e}")
            return {
                "result": None,
                "metadata": {},
                "memory_context": [],
                "memory_retrieval_count": 0,
                "error": str(e),
                "success": False
            }
    
    async def execute_streaming_with_memory(self, prompt: str, session_id: str) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Execute task with memory enhancement and streaming output.
        
        Args:
            prompt: User task prompt
            session_id: Session identifier
            
        Yields:
            Stream of execution updates and results
        """
        logger.info(f"🌊 Starting LangGraph streaming execution for session: {session_id}")
        
        try:
            # Yield initial status
            yield {
                "type": "status",
                "message": "Starting memory-enhanced execution with LangGraph workflow",
                "session_id": session_id
            }
            
            # Step 1: Memory Retrieval
            yield {
                "type": "workflow_step",
                "step": "memory_retrieval",
                "message": "🧠 Retrieving relevant context from memory"
            }
            
            memory_context = []
            enhanced_context = []
            retrieval_count = 0
            
            if self.enhanced_integration:
                try:
                    context_items = await self.enhanced_integration.get_enhanced_context(
                        prompt, max_items=5
                    )
                    memory_context = [
                        f"Memory: {item.get('content', '')[:100]}..." 
                        for item in context_items[:3]
                    ]
                    enhanced_context = context_items
                    retrieval_count = len(context_items)
                    
                    yield {
                        "type": "memory_context",
                        "message": f"Retrieved {retrieval_count} relevant memories",
                        "context_count": retrieval_count,
                        "memory_context": memory_context
                    }
                except Exception as e:
                    logger.warning(f"Memory context retrieval failed: {e}")
            
            # Step 2: Context Enhancement
            yield {
                "type": "workflow_step",
                "step": "context_enhancement",
                "message": "🔧 Enhancing prompt with memory context"
            }
            
            enhanced_prompt = prompt
            if enhanced_context:
                context_text = "\n".join([
                    f"Context {i+1}: {item.get('content', '')}" 
                    for i, item in enumerate(enhanced_context[:3])
                ])
                enhanced_prompt = f"## Previous Context:\n{context_text}\n\n## Current Task:\n{prompt}"
            
            # Step 3: Claude Execution with Streaming
            yield {
                "type": "workflow_step",
                "step": "claude_execution",
                "message": "🤖 Executing task with Claude Code SDK"
            }
            
            # Create generated_files directory if it doesn't exist
            generated_files_dir = Path.cwd().parent / "generated_files"
            generated_files_dir.mkdir(exist_ok=True)
            
            options = ClaudeCodeOptions(
                permission_mode=self.permission_mode,
                cwd=generated_files_dir
            )
            
            final_result = None
            final_metadata = None
            
            async for message in query(prompt=enhanced_prompt, options=options):
                # Handle tool usage messages
                message_type = type(message).__name__
                
                if message_type == 'AssistantMessage' and hasattr(message, 'content'):
                    for item in message.content:
                        if hasattr(item, 'name') and hasattr(item, 'input'):
                            yield {
                                "type": "tool_use",
                                "tool_name": item.name,
                                "tool_input": item.input
                            }
                
                # Handle final result
                elif hasattr(message, 'subtype') and message.subtype == 'success':
                    final_result = getattr(message, 'result', None)
                    final_metadata = {
                        "total_cost_usd": getattr(message, 'total_cost_usd', 0),
                        "duration_ms": getattr(message, 'duration_ms', 0),
                        "num_turns": getattr(message, 'num_turns', 0),
                        "session_id": getattr(message, 'session_id', None)
                    }
                    
                    yield {
                        "type": "success",
                        "result": final_result,
                        "metadata": final_metadata,
                        "memory_context": memory_context,
                        "memory_retrieval_count": retrieval_count
                    }
            
            # Step 4: Memory Storage
            yield {
                "type": "workflow_step",
                "step": "memory_storage",
                "message": "💾 Storing conversation in memory"
            }
            
            if final_result and self.memory_manager:
                try:
                    self.memory_manager.add_conversation(
                        user_message=prompt,
                        assistant_response=final_result,
                        session_id=session_id,
                        context_used=enhanced_context
                    )
                    
                    yield {
                        "type": "memory_stored",
                        "message": "✅ Conversation stored in memory for future context"
                    }
                except Exception as e:
                    logger.warning(f"Memory storage failed: {e}")
            
        except Exception as e:
            logger.error(f"❌ LangGraph streaming execution failed: {e}")
            yield {
                "type": "error",
                "message": f"Execution error: {str(e)}",
                "error": str(e)
            }


class LangGraphMemoryEnhancedAgentFactory:
    """
    Factory class for creating LangGraph memory-enhanced agents.
    Provides easy initialization and configuration management.
    """
    
    @staticmethod
    def create_agent(memory_manager: Mem0Manager = None,
                    vector_service: VectorService = None,
                    enhanced_integration_service: SimplifiedMem0IntegrationService = None,
                    permission_mode: str = "acceptEdits") -> LangGraphMemoryEnhancedAgent:
        """
        Create a configured LangGraph memory-enhanced agent.
        
        Args:
            memory_manager: mem0 memory manager
            vector_service: Vector similarity service
            enhanced_integration_service: Enhanced memory integration service
            permission_mode: Claude Code SDK permission mode
            
        Returns:
            Configured LangGraph memory-enhanced agent
        """
        return LangGraphMemoryEnhancedAgent(
            memory_manager=memory_manager,
            vector_service=vector_service,
            enhanced_integration_service=enhanced_integration_service,
            permission_mode=permission_mode
        )
    
    @staticmethod
    async def create_with_initialized_memory(permission_mode: str = "acceptEdits") -> LangGraphMemoryEnhancedAgent:
        """
        Create agent with fully initialized memory components.
        
        Args:
            permission_mode: Claude Code SDK permission mode
            
        Returns:
            Agent with initialized memory components
        """
        # Initialize memory components
        memory_manager = Mem0Manager()
        
        vector_service = VectorService()
        await vector_service.initialize()
        
        enhanced_integration_service = SimplifiedMem0IntegrationService(
            memory_manager=memory_manager,
            vector_service=vector_service
        )
        
        return LangGraphMemoryEnhancedAgent(
            memory_manager=memory_manager,
            vector_service=vector_service,
            enhanced_integration_service=enhanced_integration_service,
            permission_mode=permission_mode
        )


# Future extensibility example: Additional agent nodes can be easily added
class FutureAgentExtensions:
    """
    Example class showing how additional specialized agents can be integrated
    into the LangGraph workflow for future enhancements.
    """
    
    async def code_review_agent_node(self, state: MemoryEnhancedAgentState) -> MemoryEnhancedAgentState:
        """Example: Code review specialized agent node"""
        # This could be added to the workflow for code review tasks
        pass
    
    async def documentation_agent_node(self, state: MemoryEnhancedAgentState) -> MemoryEnhancedAgentState:
        """Example: Documentation generation specialized agent node"""
        # This could be added to the workflow for documentation tasks
        pass
    
    async def testing_agent_node(self, state: MemoryEnhancedAgentState) -> MemoryEnhancedAgentState:
        """Example: Test generation specialized agent node"""
        # This could be added to the workflow for test generation tasks
        pass
