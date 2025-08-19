#!/usr/bin/env python3
"""
Test script to demonstrate that files are now generated in the generated_files folder.
"""

import os
import sys
import asyncio
from pathlib import Path

# Add backend to path
sys.path.append('backend')

from langgraph_memory_enhanced_agent import LangGraphMemoryEnhancedAgentFactory

async def test_generated_files_location():
    """Test that files are generated in the generated_files folder"""
    
    print("🧪 Testing Generated Files Location")
    print("=" * 50)
    
    print("\n1️⃣ Creating LangGraph memory-enhanced agent...")
    try:
        agent = await LangGraphMemoryEnhancedAgentFactory.create_with_initialized_memory()
        print("✅ Agent created successfully")
    except Exception as e:
        print(f"❌ Agent creation failed: {e}")
        return
    
    print("\n2️⃣ Checking generated_files folder...")
    generated_files_dir = Path("generated_files")
    if generated_files_dir.exists():
        print(f"✅ Generated files directory exists: {generated_files_dir.absolute()}")
        
        # List current contents
        contents = list(generated_files_dir.iterdir())
        if contents:
            print(f"📁 Current contents ({len(contents)} items):")
            for item in contents:
                print(f"   - {item.name}")
        else:
            print("📁 Directory is empty (ready for new files)")
    else:
        print(f"❌ Generated files directory not found")
        return
    
    print("\n3️⃣ Testing file generation with a simple request...")
    test_prompt = """
    Create a simple Python file called 'hello_world.py' that:
    1. Defines a function called greet() that takes a name parameter
    2. The function should return a greeting message
    3. Include a main section that calls the function with 'World' as the argument
    4. Print the result
    
    Make sure the file is well-commented and follows Python best practices.
    """
    
    try:
        print("🤖 Sending request to agent...")
        result = await agent.execute_with_memory(test_prompt, "test_generated_files_session")
        
        if result.get("success"):
            print("✅ Agent execution completed successfully")
            print(f"📝 Result: {result.get('result', 'No result')[:200]}...")
        else:
            print(f"❌ Agent execution failed: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Test execution failed: {e}")
    
    print("\n4️⃣ Checking for generated files...")
    contents_after = list(generated_files_dir.iterdir())
    if len(contents_after) > len(contents):
        new_files = [f for f in contents_after if f not in contents]
        print(f"🎉 New files generated ({len(new_files)} files):")
        for file in new_files:
            print(f"   ✅ {file.name}")
            if file.is_file() and file.suffix == '.py':
                try:
                    content = file.read_text()
                    print(f"      📄 Content preview: {content[:100]}...")
                except Exception as e:
                    print(f"      ❌ Could not read file: {e}")
    else:
        print("📝 No new files detected (this might be due to execution issues)")
    
    print(f"\n📁 Final generated_files directory contents:")
    final_contents = list(generated_files_dir.iterdir())
    if final_contents:
        for item in final_contents:
            size = item.stat().st_size if item.is_file() else "dir"
            print(f"   📄 {item.name} ({size} bytes)")
    else:
        print("   (empty)")
    
    print("\n🎉 Generated files location test completed!")
    print("=" * 50)

if __name__ == "__main__":
    asyncio.run(test_generated_files_location())
