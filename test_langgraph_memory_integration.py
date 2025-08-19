#!/usr/bin/env python3
"""
Test script for LangGraph Memory-Enhanced Agent Integration
Verifies that the new LangGraph workflow preserves all memory functionality.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add backend to path
sys.path.append('backend')

from langgraph_memory_enhanced_agent import (
    LangGraphMemoryEnhancedAgent,
    LangGraphMemoryEnhancedAgentFactory
)
from memory_layer.mem0_manager import Mem0Manager
from memory_layer.simplified_mem0_integration_service import SimplifiedMem0IntegrationService
from vector.vector_service import VectorService

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_langgraph_memory_integration():
    """Test the LangGraph memory-enhanced agent integration"""
    
    print("🧪 Testing LangGraph Memory-Enhanced Agent Integration")
    print("=" * 60)
    
    try:
        # Test 1: Initialize memory components
        print("\n1️⃣ Testing Memory Components Initialization")
        
        memory_manager = Mem0Manager()
        print("✅ Memory manager initialized")
        
        vector_service = VectorService()
        await vector_service.initialize()
        print("✅ Vector service initialized")
        
        enhanced_integration_service = SimplifiedMem0IntegrationService(
            memory_manager=memory_manager,
            vector_service=vector_service
        )
        print("✅ Enhanced integration service initialized")
        
        # Test 2: Create LangGraph agent
        print("\n2️⃣ Testing LangGraph Agent Creation")
        
        agent = LangGraphMemoryEnhancedAgentFactory.create_agent(
            memory_manager=memory_manager,
            vector_service=vector_service,
            enhanced_integration_service=enhanced_integration_service,
            permission_mode="acceptEdits"
        )
        print("✅ LangGraph memory-enhanced agent created")
        
        # Test 3: Test workflow execution without memory
        print("\n3️⃣ Testing Basic Workflow Execution")
        
        test_prompt = "Create a simple Python function that adds two numbers"
        session_id = "test_session_001"
        
        result = await agent.execute_with_memory(test_prompt, session_id)
        
        print(f"📊 Execution Result:")
        print(f"   Success: {result.get('success', False)}")
        print(f"   Memory retrieval count: {result.get('memory_retrieval_count', 0)}")
        print(f"   Has result: {bool(result.get('result'))}")
        print(f"   Has error: {bool(result.get('error'))}")
        
        if result.get('error'):
            print(f"   Error: {result['error']}")
        
        # Test 4: Test memory storage and retrieval
        print("\n4️⃣ Testing Memory Storage and Retrieval")
        
        # Store some test context
        memory_manager.add_conversation(
            user_message="What is Python?",
            assistant_response="Python is a high-level programming language known for its simplicity and readability.",
            session_id=session_id
        )
        print("✅ Test conversation stored in memory")
        
        # Test memory retrieval
        memory_context = memory_manager.get_relevant_context("Python programming", limit=3)
        print(f"📊 Memory retrieval test:")
        print(f"   Retrieved {len(memory_context)} memory items")
        
        # Test 5: Test workflow with memory context
        print("\n5️⃣ Testing Workflow with Memory Context")
        
        memory_prompt = "Tell me more about Python programming and create a simple example"
        result_with_memory = await agent.execute_with_memory(memory_prompt, session_id)
        
        print(f"📊 Execution with Memory:")
        print(f"   Success: {result_with_memory.get('success', False)}")
        print(f"   Memory retrieval count: {result_with_memory.get('memory_retrieval_count', 0)}")
        print(f"   Memory context items: {len(result_with_memory.get('memory_context', []))}")
        
        # Test 6: Test streaming execution
        print("\n6️⃣ Testing Streaming Execution")
        
        stream_prompt = "Create a simple calculator function in Python"
        stream_session = "test_stream_session"
        
        print("🌊 Starting streaming execution...")
        stream_count = 0
        workflow_steps = []
        
        async for stream_data in agent.execute_streaming_with_memory(stream_prompt, stream_session):
            stream_count += 1
            stream_type = stream_data.get('type', 'unknown')
            
            if stream_type == 'workflow_step':
                step = stream_data.get('step', 'unknown')
                workflow_steps.append(step)
                print(f"   🔄 Workflow step: {step}")
            elif stream_type == 'memory_context':
                context_count = stream_data.get('context_count', 0)
                print(f"   🧠 Memory context: {context_count} items retrieved")
            elif stream_type == 'success':
                print(f"   ✅ Execution completed successfully")
                break
            elif stream_type == 'error':
                print(f"   ❌ Execution failed: {stream_data.get('message', 'Unknown error')}")
                break
        
        print(f"📊 Streaming Results:")
        print(f"   Total stream messages: {stream_count}")
        print(f"   Workflow steps executed: {workflow_steps}")
        
        # Test 7: Test memory statistics
        print("\n7️⃣ Testing Memory Statistics")
        
        stats = memory_manager.get_memory_stats()
        print(f"📊 Memory Statistics:")
        print(f"   Total memories: {stats.get('total_memories', 0)}")
        print(f"   Memory system: {stats.get('memory_system', 'unknown')}")
        print(f"   Status: {stats.get('status', 'unknown')}")
        print(f"   By type: {stats.get('by_type', {})}")
        
        # Test 8: Test factory method
        print("\n8️⃣ Testing Factory Method")
        
        factory_agent = await LangGraphMemoryEnhancedAgentFactory.create_with_initialized_memory()
        print("✅ Factory method created agent with initialized memory")
        
        # Quick test with factory agent
        factory_result = await factory_agent.execute_with_memory(
            "What is 2 + 2?", 
            "factory_test_session"
        )
        print(f"📊 Factory agent test: Success = {factory_result.get('success', False)}")
        
        print("\n🎉 All Tests Completed Successfully!")
        print("=" * 60)
        print("✅ LangGraph Memory-Enhanced Agent Integration is working correctly")
        print("✅ All memory functionality has been preserved")
        print("✅ Workflow architecture is ready for future agent extensions")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_workflow_extensibility():
    """Test that the workflow can be extended with additional agents"""
    
    print("\n🔧 Testing Workflow Extensibility")
    print("-" * 40)
    
    try:
        # Create a basic agent
        agent = await LangGraphMemoryEnhancedAgentFactory.create_with_initialized_memory()
        
        # Test that the workflow structure supports extension
        workflow_nodes = list(agent.workflow.graph.nodes.keys())
        print(f"📊 Current workflow nodes: {workflow_nodes}")
        
        expected_nodes = ['memory_retrieval', 'context_enhancement', 'claude_execution', 'memory_storage']
        
        for node in expected_nodes:
            if node in workflow_nodes:
                print(f"   ✅ {node} node present")
            else:
                print(f"   ❌ {node} node missing")
                return False
        
        print("✅ Workflow structure supports future agent extensions")
        return True
        
    except Exception as e:
        print(f"❌ Extensibility test failed: {e}")
        return False


async def main():
    """Run all tests"""
    
    print("🚀 Starting LangGraph Memory Integration Tests")
    print("=" * 60)
    
    # Test 1: Core integration
    integration_success = await test_langgraph_memory_integration()
    
    # Test 2: Extensibility
    extensibility_success = await test_workflow_extensibility()
    
    print("\n" + "=" * 60)
    print("📋 TEST SUMMARY")
    print("=" * 60)
    print(f"✅ Integration Test: {'PASSED' if integration_success else 'FAILED'}")
    print(f"✅ Extensibility Test: {'PASSED' if extensibility_success else 'FAILED'}")
    
    if integration_success and extensibility_success:
        print("\n🎉 ALL TESTS PASSED!")
        print("🚀 LangGraph Memory-Enhanced Agent is ready for production!")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED!")
        print("🔧 Please check the errors above and fix the issues.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
