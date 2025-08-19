from fastapi import FastAPI, UploadFile, File, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import asyncio
import json
import os
import uuid
import shutil
from pathlib import Path
import logging
from datetime import datetime
import time
from dotenv import load_dotenv

# Import LangGraph memory-enhanced agent
from langgraph_memory_enhanced_agent import (
    LangGraphMemoryEnhancedAgent, 
    LangGraphMemoryEnhancedAgentFactory
)

# Import memory components
from memory_layer.mem0_manager import Mem0Manager
from memory_layer.simplified_mem0_integration_service import SimplifiedMem0IntegrationService
from vector.vector_service import VectorService
from vector.document_processor import DocumentProcessor

# Try to import dynamic context service, but make it optional
try:
    from services.dynamic_context_service import DynamicContextService
    DYNAMIC_CONTEXT_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Dynamic context service not available: {e}")
    DynamicContextService = None
    DYNAMIC_CONTEXT_AVAILABLE = False

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Memory-Enhanced Claude Code Agent Server", version="2.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

active_connections: Dict[str, WebSocket] = {}

# Initialize memory components
memory_manager = None
vector_service = None
document_processor = None
dynamic_context_service = None
enhanced_integration_service = None

# Pydantic models
class ChatMessage(BaseModel):
    message: str
    session_id: str
    uploaded_files: Optional[List[str]] = []

class ChatResponse(BaseModel):
    success: bool
    message: str
    session_id: str
    metadata: Optional[Dict[str, Any]] = None
    memory_context: Optional[List[str]] = []

class FileUploadResponse(BaseModel):
    success: bool
    filename: str
    file_path: str
    file_type: str
    size: int

class MemorySearchRequest(BaseModel):
    query: str
    limit: Optional[int] = 5

class MemorySearchResponse(BaseModel):
    results: List[Dict[str, Any]]
    count: int

class MemoryStatsResponse(BaseModel):
    total_memories: int
    by_type: Dict[str, int]
    memory_system: str
    status: str

# Global LangGraph memory-enhanced agent
langgraph_agent = None

async def get_langgraph_agent() -> LangGraphMemoryEnhancedAgent:
    """Get or create the LangGraph memory-enhanced agent"""
    global langgraph_agent
    
    if langgraph_agent is None:
        langgraph_agent = LangGraphMemoryEnhancedAgentFactory.create_agent(
            memory_manager=memory_manager,
            vector_service=vector_service,
            enhanced_integration_service=enhanced_integration_service,
            permission_mode="acceptEdits"
        )
        logger.info("🚀 LangGraph memory-enhanced agent initialized")
    
    return langgraph_agent

# Initialize memory components
async def initialize_memory_components():
    """Initialize memory system components"""
    global memory_manager, vector_service, document_processor, dynamic_context_service, enhanced_integration_service
    
    try:
        logger.info("🧠 Initializing memory components...")
        
        # Initialize memory manager
        memory_manager = Mem0Manager()
        logger.info("✅ Memory manager initialized")
        
        # Initialize vector service
        vector_service = VectorService()
        await vector_service.initialize()
        logger.info("✅ Vector service initialized")
        
        # Initialize document processor
        document_processor = DocumentProcessor()
        logger.info("✅ Document processor initialized")
        
        # Initialize dynamic context service (optional)
        if DYNAMIC_CONTEXT_AVAILABLE and DynamicContextService:
            dynamic_context_service = DynamicContextService(
                document_processor=document_processor,
                vector_service=vector_service,
                memory_manager=memory_manager
            )
            logger.info("✅ Dynamic context service initialized")
        else:
            dynamic_context_service = None
            logger.info("⚠️ Dynamic context service skipped (dependencies missing)")
        
        # Initialize enhanced integration service (simplified without graph)
        enhanced_integration_service = SimplifiedMem0IntegrationService(
            memory_manager=memory_manager,
            vector_service=vector_service
        )
        logger.info("✅ Enhanced integration service initialized")
        
        logger.info("🎉 Memory system ready!")
        
    except Exception as e:
        logger.error(f"❌ Memory initialization failed: {e}")
        logger.info("📝 Continuing without memory enhancement...")

# Utility functions (keeping existing ones)
def get_file_type(filename: str) -> str:
    """Determine file type based on extension"""
    ext = Path(filename).suffix.lower()
    if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.ico']:
        return 'image'
    elif ext in ['.zip', '.tar', '.gz', '.rar', '.7z']:
        return 'archive'
    elif ext in ['.exe', '.bin', '.dmg']:
        return 'binary'
    else:
        return 'text'

def create_session_directory(session_id: str) -> Path:
    """Create a unique directory for each session"""
    session_dir = UPLOAD_DIR / session_id
    session_dir.mkdir(exist_ok=True)
    return session_dir

async def process_uploaded_files(session_id: str) -> str:
    """Process uploaded files and create a context prompt"""
    session_dir = UPLOAD_DIR / session_id
    if not session_dir.exists():
        return ""

    context_parts = []
    context_parts.append("## Uploaded Files Context:")

    for file_path in session_dir.rglob("*"):
        if file_path.is_file():
            relative_path = file_path.relative_to(session_dir)
            file_type = get_file_type(file_path.name)

            if file_type == 'text':
                try:
                    content = file_path.read_text(encoding='utf-8')
                    context_parts.append(f"\n### File: {relative_path}")
                    context_parts.append(f"```\n{content}\n```")
                    
                    # Store in memory if available
                    if dynamic_context_service:
                        try:
                            await dynamic_context_service.process_dynamic_content('upload', {
                                'identifier': str(relative_path),
                                'files': [{'filename': file_path.name, 'content': content}]
                            })
                        except Exception as e:
                            logger.warning(f"Failed to store file in memory: {e}")
                            
                except Exception as e:
                    context_parts.append(f"\n### File: {relative_path} (Error reading: {str(e)})")
            elif file_type == 'image':
                context_parts.append(f"\n### Image: {relative_path}")
                context_parts.append(f"Image file uploaded: {file_path}")
            else:
                context_parts.append(f"\n### File: {relative_path} (Type: {file_type})")

    return "\n".join(context_parts)

async def send_file_list_update(websocket: WebSocket, session_id: str):
    """Send updated file list to client"""
    try:
        session_dir = UPLOAD_DIR / session_id
        if session_dir.exists():
            files = []
            for file_path in session_dir.rglob("*"):
                if file_path.is_file():
                    files.append({
                        "name": file_path.name,
                        "path": str(file_path.relative_to(session_dir)),
                        "size": file_path.stat().st_size,
                        "type": get_file_type(file_path.name),
                        "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                    })

            await websocket.send_text(json.dumps({
                "type": "files_updated",
                "files": files,
                "timestamp": datetime.now().isoformat()
            }))
    except Exception as e:
        logger.error(f"Error sending file updates: {str(e)}")

async def monitor_files_during_execution(websocket: WebSocket, session_id: str, initial_files: set):
    """Monitor for new files created during execution and send updates"""
    session_dir = UPLOAD_DIR / session_id
    if not session_dir.exists():
        return

    try:
        while True:
            await asyncio.sleep(0.5)

            current_files = set()
            if session_dir.exists():
                for file_path in session_dir.rglob("*"):
                    if file_path.is_file():
                        current_files.add(str(file_path.relative_to(session_dir)))

            new_files = current_files - initial_files
            if new_files:
                await send_file_list_update(websocket, session_id)
                initial_files.update(new_files)

    except asyncio.CancelledError:
        pass
    except Exception as e:
        logger.error(f"Error monitoring files: {str(e)}")

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    await initialize_memory_components()

# API Routes
@app.get("/")
async def root():
    return {
        "message": "Memory-Enhanced Claude Code Agent Server is running", 
        "status": "healthy",
        "memory_enabled": memory_manager is not None
    }

@app.get("/health")
async def health_check():
    """Health check endpoint for startup verification"""
    return {
        "status": "healthy",
        "service": "LangGraph Memory Enhanced Agent",
        "version": "2.0.0",
        "langgraph": "enabled",
        "memory": {
            "manager": memory_manager is not None,
            "vector_service": vector_service is not None,
            "integration_service": enhanced_integration_service is not None
        },
        "timestamp": datetime.now().isoformat(),
        "uptime": "running"
    }

@app.post("/upload", response_model=List[FileUploadResponse])
async def upload_files(
    session_id: str,
    files: List[UploadFile] = File(...)
):
    """Upload multiple files for a session"""
    try:
        session_dir = create_session_directory(session_id)
        uploaded_files = []

        for file in files:
            if not file.filename:
                continue

            unique_filename = f"{uuid.uuid4().hex}_{file.filename}"
            file_path = session_dir / unique_filename

            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            file_info = FileUploadResponse(
                success=True,
                filename=file.filename,
                file_path=str(file_path.relative_to(UPLOAD_DIR)),
                file_type=get_file_type(file.filename),
                size=file_path.stat().st_size
            )
            uploaded_files.append(file_info)

        logger.info(f"Uploaded {len(uploaded_files)} files for session {session_id}")
        return uploaded_files

    except Exception as e:
        logger.error(f"Error uploading files: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error uploading files: {str(e)}")

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatMessage):
    """Process chat message with LangGraph memory enhancement"""
    try:
        # Get LangGraph memory-enhanced agent
        agent = await get_langgraph_agent()

        # Process uploaded files context
        file_context = await process_uploaded_files(request.session_id)

        # Combine user message with file context
        full_prompt = request.message
        if file_context:
            full_prompt = f"{file_context}\n\n## User Request:\n{request.message}"

        # Execute with LangGraph memory enhancement
        result = await agent.execute_with_memory(full_prompt, request.session_id)

        return ChatResponse(
            success=result.get("success", False),
            message=result.get("result", "Task completed") if result.get("success") else result.get("error", "Unknown error"),
            session_id=request.session_id,
            metadata=result.get("metadata", {}),
            memory_context=result.get("memory_context", [])
        )

    except Exception as e:
        logger.error(f"Error processing chat: {str(e)}")
        return ChatResponse(
            success=False,
            message=f"Error: {str(e)}",
            session_id=request.session_id,
            memory_context=[]
        )

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time streaming chat with memory"""
    await websocket.accept()
    active_connections[session_id] = websocket

    try:
        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)
            user_message = message_data.get("message", "")

            if not user_message:
                continue

            await websocket.send_text(json.dumps({
                "type": "status",
                "message": "Processing your request with memory enhancement...",
                "timestamp": datetime.now().isoformat()
            }))

            try:
                # Get LangGraph memory-enhanced agent
                agent = await get_langgraph_agent()

                # Process uploaded files context
                file_context = await process_uploaded_files(session_id)

                # Combine user message with file context
                full_prompt = user_message
                if file_context:
                    full_prompt = f"{file_context}\n\n## User Request:\n{user_message}"

                # Get initial file snapshot
                session_dir = UPLOAD_DIR / session_id
                initial_files = set()
                if session_dir.exists():
                    for file_path in session_dir.rglob("*"):
                        if file_path.is_file():
                            initial_files.add(str(file_path.relative_to(session_dir)))

                # Start file monitoring task
                monitor_task = asyncio.create_task(
                    monitor_files_during_execution(websocket, session_id, initial_files)
                )

                try:
                    # Stream responses with LangGraph memory enhancement
                    async for stream_data in agent.execute_streaming_with_memory(full_prompt, session_id):
                        # Handle workflow step messages
                        if stream_data.get('type') == 'workflow_step':
                            await websocket.send_text(json.dumps({
                                **stream_data,
                                "timestamp": datetime.now().isoformat()
                            }))
                            continue

                        # Handle memory context messages
                        if stream_data.get('type') == 'memory_context':
                            await websocket.send_text(json.dumps({
                                **stream_data,
                                "timestamp": datetime.now().isoformat()
                            }))
                            continue

                        # Handle memory stored messages
                        if stream_data.get('type') == 'memory_stored':
                            await websocket.send_text(json.dumps({
                                **stream_data,
                                "timestamp": datetime.now().isoformat()
                            }))
                            continue

                        # Handle tool usage messages
                        if stream_data.get('type') == 'tool_use':
                            tool_name = stream_data.get('tool_name', '')
                            tool_input = stream_data.get('tool_input', {})

                            # Send tool usage notifications
                            if tool_name == 'write_to_file':
                                filename = tool_input.get('path', 'file')
                                await websocket.send_text(json.dumps({
                                    "type": "file_generation",
                                    "message": f"🔨 Generating {filename}",
                                    "filename": filename,
                                    "timestamp": datetime.now().isoformat()
                                }))
                            elif tool_name == 'replace_in_file':
                                filename = tool_input.get('path', 'file')
                                await websocket.send_text(json.dumps({
                                    "type": "file_generation",
                                    "message": f"✏️ Updating {filename}",
                                    "filename": filename,
                                    "timestamp": datetime.now().isoformat()
                                }))
                            # Add other tool handling as needed

                        await websocket.send_text(json.dumps({
                            **stream_data,
                            "timestamp": datetime.now().isoformat()
                        }))
                finally:
                    monitor_task.cancel()
                    try:
                        await monitor_task
                    except asyncio.CancelledError:
                        pass

                await send_file_list_update(websocket, session_id)

            except Exception as e:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": f"Error processing request: {str(e)}",
                    "timestamp": datetime.now().isoformat()
                }))

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for session {session_id}")
        if session_id in active_connections:
            del active_connections[session_id]
    except Exception as e:
        logger.error(f"WebSocket error for session {session_id}: {str(e)}")
        if session_id in active_connections:
            del active_connections[session_id]

# Memory-specific endpoints
@app.get("/memory/stats", response_model=MemoryStatsResponse)
async def get_memory_stats():
    """Get memory system statistics"""
    if not memory_manager:
        raise HTTPException(status_code=503, detail="Memory system not available")
    
    try:
        stats = memory_manager.get_memory_stats()
        return MemoryStatsResponse(
            total_memories=stats.get("total_memories", 0),
            by_type=stats.get("by_type", {}),
            memory_system=stats.get("memory_system", "unknown"),
            status=stats.get("status", "unknown")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/memory/search", response_model=MemorySearchResponse)
async def search_memory(request: MemorySearchRequest):
    """Search memory for relevant content"""
    if not memory_manager:
        raise HTTPException(status_code=503, detail="Memory system not available")
    
    try:
        results = memory_manager.get_relevant_context(request.query, limit=request.limit)
        return MemorySearchResponse(
            results=results,
            count=len(results)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/memory/clear")
async def clear_memory(memory_type: Optional[str] = None):
    """Clear memory items"""
    if not memory_manager:
        raise HTTPException(status_code=503, detail="Memory system not available")
    
    try:
        success = memory_manager.clear_memory(memory_type)
        if success:
            return {"success": True, "message": f"Cleared {memory_type or 'all'} memories"}
        else:
            raise HTTPException(status_code=500, detail="Failed to clear memory")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/memory/health")
async def memory_health():
    """Check memory system health"""
    return {
        "memory_manager": memory_manager is not None,
        "vector_service": vector_service is not None,
        "dynamic_context": dynamic_context_service is not None,
        "enhanced_integration": enhanced_integration_service is not None,
        "status": "healthy" if memory_manager else "disabled"
    }

# Keep existing file management endpoints
@app.get("/sessions/{session_id}/files")
async def list_session_files(session_id: str):
    """List uploaded files for a session"""
    try:
        session_dir = UPLOAD_DIR / session_id
        if not session_dir.exists():
            return {"files": []}

        files = []
        for file_path in session_dir.rglob("*"):
            if file_path.is_file():
                files.append({
                    "name": file_path.name,
                    "path": str(file_path.relative_to(session_dir)),
                    "size": file_path.stat().st_size,
                    "type": get_file_type(file_path.name),
                    "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                })

        return {"files": files}

    except Exception as e:
        logger.error(f"Error listing session files: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing files: {str(e)}")

@app.get("/sessions/{session_id}/files/{file_path:path}")
async def get_file_content(session_id: str, file_path: str):
    """Get content of a specific file"""
    try:
        session_dir = UPLOAD_DIR / session_id
        full_file_path = session_dir / file_path

        if not str(full_file_path).startswith(str(session_dir)):
            raise HTTPException(status_code=403, detail="Access denied")

        if not full_file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")

        file_type = get_file_type(full_file_path.name)

        if file_type == 'text':
            try:
                content = full_file_path.read_text(encoding='utf-8')
                return {
                    "success": True,
                    "content": content,
                    "type": "text",
                    "filename": full_file_path.name
                }
            except UnicodeDecodeError:
                return {
                    "success": False,
                    "error": "File contains binary data and cannot be displayed as text",
                    "type": "binary",
                    "filename": full_file_path.name
                }
        else:
            return {
                "success": False,
                "error": f"File type '{file_type}' is not supported for viewing",
                "type": file_type,
                "filename": full_file_path.name
            }

    except Exception as e:
        logger.error(f"Error reading file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error reading file: {str(e)}")

@app.delete("/sessions/{session_id}")
async def clear_session(session_id: str):
    """Clear all files for a session"""
    try:
        session_dir = UPLOAD_DIR / session_id
        if session_dir.exists():
            shutil.rmtree(session_dir)

        return {"success": True, "message": f"Session {session_id} cleared"}

    except Exception as e:
        logger.error(f"Error clearing session: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error clearing session: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("memory_enhanced_main:app", host="0.0.0.0", port=8001, reload=False)
