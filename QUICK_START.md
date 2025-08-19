# LangGraph Claude Code SDK - Quick Start Guide

## Essential Files

### Core Scripts
- **`start-all-services.sh`** - Main startup script (recommended)
- **`check-config.sh`** - Check system status

### Configuration
- **`.env`** - Main configuration file
- **`frontend/.env.local`** - Auto-generated frontend config

### Core Application
- **`backend/`** - LangGraph memory-enhanced agent backend
- **`frontend/`** - React frontend interface

## Quick Start

### 1. Start Services
```bash
./start-all-services.sh
```

### 2. Check Status
```bash
./check-config.sh
```

### 3. Access Application
Open your browser and navigate to:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8001

## Key Features

- **LangGraph Integration**: Advanced conversation flow management
- **Memory System**: Persistent conversation memory with mem0
- **File Upload**: Support for various file types
- **Real-time Chat**: WebSocket-based communication
- **Local Development**: Optimized for local development and testing

## Architecture

```
Frontend (port 3000) ←→ Backend Server (port 8001)
├── /api/* → REST API endpoints
├── /ws/* → WebSocket connections
└── Memory & Vector Storage
```

## Workflow

1. Run `./start-all-services.sh` to start all services
2. Access the application at http://localhost:3000
3. Use the chat interface to interact with the LangGraph agent
4. Upload files for enhanced context processing

## Troubleshooting

- **Services not starting**: Check `./check-config.sh` for status
- **Port conflicts**: The scripts automatically handle port cleanup
- **Memory issues**: Check backend logs in `backend.log`

## Files Structure

```
project-root/
├── .env                     # Main configuration
├── start-all-services.sh    # Primary startup script
├── check-config.sh          # Status checker
├── backend/                 # LangGraph backend
├── frontend/                # React frontend
└── test files               # Various test scripts
```

## API Endpoints

- **Health Check**: http://localhost:8001/health
- **Chat API**: http://localhost:8001/chat
- **Memory Stats**: http://localhost:8001/memory/stats
- **WebSocket**: ws://localhost:8001/ws/{session_id}

This setup provides a streamlined experience for running the LangGraph Claude Code SDK with memory capabilities in a local development environment.
