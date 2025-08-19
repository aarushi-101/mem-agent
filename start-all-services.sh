#!/bin/bash

# Comprehensive Startup Script for LangGraph Claude Code SDK
# This script starts backend and frontend services

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
BACKEND_PORT=8001
FRONTEND_PORT=3000
BACKEND_DIR="backend"
FRONTEND_DIR="frontend"
VENV_DIR="venv_memory"

# PID files for cleanup
BACKEND_PID_FILE="backend.pid"
FRONTEND_PID_FILE="frontend.pid"

echo -e "${CYAN}=== LangGraph Claude Code SDK - Complete Startup ===${NC}"
echo

# Function to forcefully cleanup all related processes and ports
force_cleanup() {
    echo -e "${BLUE}=== Force Cleanup - Stopping All Related Services ===${NC}"
    
    # Kill all related processes by name
    echo "Killing all related processes..."
    pkill -f "memory_enhanced_main.py" 2>/dev/null || true
    pkill -f "uvicorn.*memory_enhanced_main" 2>/dev/null || true
    pkill -f "react-scripts start" 2>/dev/null || true
    pkill -f "npm start" 2>/dev/null || true
    pkill -f "node.*react-scripts" 2>/dev/null || true
    pkill -f "start-all-services" 2>/dev/null || true
    pkill -f "start-langgraph" 2>/dev/null || true
    pkill -f "proxy-server.js" 2>/dev/null || true
    pkill -f "node proxy-server.js" 2>/dev/null || true
    
    # Kill processes on specific ports
    echo "Freeing up ports..."
    for port in 8001 3000 4000; do
        if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
            echo "Killing processes on port $port..."
            lsof -ti:$port | xargs kill -9 2>/dev/null || true
        fi
    done
    
    # Clean up any remaining PID files
    echo "Cleaning up PID files..."
    rm -f backend.pid frontend.pid proxy.pid 2>/dev/null || true
    
    # Wait for processes to fully terminate
    sleep 3
    
    echo -e "${GREEN}✓${NC} Force cleanup completed"
    echo
}

# Run force cleanup at startup
force_cleanup

# Function to check if a port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1; then
        return 0  # Port is in use
    else
        return 1  # Port is free
    fi
}

# Function to wait for service to be ready
wait_for_service() {
    local url=$1
    local service_name=$2
    local max_attempts=30
    local attempt=1
    
    echo -e "${YELLOW}Waiting for $service_name to be ready...${NC}"
    
    while [ $attempt -le $max_attempts ]; do
        if curl -s $url > /dev/null 2>&1; then
            echo -e "${GREEN}✓${NC} $service_name is ready!"
            return 0
        fi
        
        echo "Attempt $attempt/$max_attempts - waiting for $service_name..."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    echo -e "${RED}✗${NC} $service_name failed to start within expected time"
    return 1
}

# Function to cleanup processes on exit
cleanup() {
    echo -e "\n${YELLOW}Cleaning up processes...${NC}"
    
    # Kill backend
    if [ -f "$BACKEND_PID_FILE" ]; then
        BACKEND_PID=$(cat "$BACKEND_PID_FILE")
        if kill -0 "$BACKEND_PID" 2>/dev/null; then
            echo "Stopping backend (PID: $BACKEND_PID)..."
            kill "$BACKEND_PID" 2>/dev/null || true
        fi
        rm -f "$BACKEND_PID_FILE"
    fi
    
    # Kill frontend
    if [ -f "$FRONTEND_PID_FILE" ]; then
        FRONTEND_PID=$(cat "$FRONTEND_PID_FILE")
        if kill -0 "$FRONTEND_PID" 2>/dev/null; then
            echo "Stopping frontend (PID: $FRONTEND_PID)..."
            kill "$FRONTEND_PID" 2>/dev/null || true
        fi
        rm -f "$FRONTEND_PID_FILE"
    fi
    
    # Also kill any remaining processes on our ports
    pkill -f "uvicorn.*memory_enhanced_main" 2>/dev/null || true
    pkill -f "react-scripts start" 2>/dev/null || true
    
    echo -e "${GREEN}Cleanup completed${NC}"
}

# Set up signal handlers
trap cleanup EXIT INT TERM

echo -e "${BLUE}=== Checking Prerequisites ===${NC}"

# Check Python
if command -v python3 > /dev/null 2>&1; then
    python_version=$(python3 --version 2>&1)
    echo -e "${GREEN}✓${NC} Python found: $python_version"
else
    echo -e "${RED}✗${NC} Python3 not found. Please install Python 3.8+"
    exit 1
fi

# Check Node.js
if command -v node > /dev/null 2>&1; then
    node_version=$(node --version)
    echo -e "${GREEN}✓${NC} Node.js found: $node_version"
else
    echo -e "${RED}✗${NC} Node.js not found. Please install Node.js 16+"
    exit 1
fi

# Check npm
if command -v npm > /dev/null 2>&1; then
    npm_version=$(npm --version)
    echo -e "${GREEN}✓${NC} npm found: $npm_version"
else
    echo -e "${RED}✗${NC} npm not found. Please install npm"
    exit 1
fi

echo

# Check port availability
echo -e "${BLUE}=== Checking Port Availability ===${NC}"

if check_port $BACKEND_PORT; then
    echo -e "${YELLOW}!${NC} Port $BACKEND_PORT is already in use (Backend port)"
    echo "Please stop the service using this port or change the configuration"
    exit 1
else
    echo -e "${GREEN}✓${NC} Port $BACKEND_PORT is available for Backend"
fi

if check_port $FRONTEND_PORT; then
    echo -e "${YELLOW}!${NC} Port $FRONTEND_PORT is already in use (Frontend port)"
    echo "Please stop the service using this port or change the configuration"
    exit 1
else
    echo -e "${GREEN}✓${NC} Port $FRONTEND_PORT is available for Frontend"
fi

echo

# Setup Python virtual environment and install dependencies
echo -e "${BLUE}=== Setting up Backend Environment ===${NC}"

if [ ! -d "$VENV_DIR" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv "$VENV_DIR"
fi

echo "Activating virtual environment..."
source "$VENV_DIR/bin/activate"

echo "Installing/updating Python dependencies..."
cd "$BACKEND_DIR"
pip install -r requirements_memory.txt > /dev/null 2>&1
echo -e "${GREEN}✓${NC} Backend dependencies installed"
cd ..

echo

# Setup frontend dependencies
echo -e "${BLUE}=== Setting up Frontend Environment ===${NC}"

cd "$FRONTEND_DIR"
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install > /dev/null 2>&1
    echo -e "${GREEN}✓${NC} Frontend dependencies installed"
else
    echo -e "${GREEN}✓${NC} Frontend dependencies already installed"
fi
cd ..

echo

# Start Backend
echo -e "${BLUE}=== Starting Backend Server ===${NC}"

cd "$BACKEND_DIR"
echo "Starting Python FastAPI backend on port $BACKEND_PORT..."

# Activate virtual environment and start backend
source "../$VENV_DIR/bin/activate"
nohup python3 memory_enhanced_main.py > ../backend.log 2>&1 &
BACKEND_PID=$!
echo "$BACKEND_PID" > "../$BACKEND_PID_FILE"
cd ..

echo -e "${CYAN}Backend PID: $BACKEND_PID${NC}"

# Wait for backend to be ready
if wait_for_service "http://localhost:$BACKEND_PORT/health" "Backend Server"; then
    echo -e "${GREEN}✓${NC} Backend server is running on http://localhost:$BACKEND_PORT"
else
    echo -e "${RED}✗${NC} Failed to start backend server"
    exit 1
fi

echo

# Start Frontend
echo -e "${BLUE}=== Starting Frontend Server ===${NC}"

cd "$FRONTEND_DIR"
echo "Starting React frontend on port $FRONTEND_PORT..."

# Set environment variables for frontend
export HOST=0.0.0.0
export DANGEROUSLY_DISABLE_HOST_CHECK=true
export PORT=$FRONTEND_PORT

# Create local frontend configuration
cat > .env.local << EOF
REACT_APP_API_URL=http://localhost:$BACKEND_PORT
REACT_APP_WS_URL=ws://localhost:$BACKEND_PORT
EOF

nohup npm start > ../frontend.log 2>&1 &
FRONTEND_PID=$!
echo "$FRONTEND_PID" > "../$FRONTEND_PID_FILE"
cd ..

echo -e "${CYAN}Frontend PID: $FRONTEND_PID${NC}"

# Wait for frontend to be ready
if wait_for_service "http://localhost:$FRONTEND_PORT" "Frontend Server"; then
    echo -e "${GREEN}✓${NC} Frontend server is running on http://localhost:$FRONTEND_PORT"
else
    echo -e "${RED}✗${NC} Failed to start frontend server"
    exit 1
fi

echo

# Display final status
echo -e "${GREEN}=== 🎉 All Services Started Successfully! ===${NC}"
echo
echo -e "${CYAN}📊 Service Status:${NC}"
echo -e "${GREEN}✓${NC} Backend Server: http://localhost:$BACKEND_PORT"
echo -e "${GREEN}✓${NC} Frontend Server: http://localhost:$FRONTEND_PORT"

echo
echo -e "${CYAN}📋 Process Information:${NC}"
echo "• Backend PID: $BACKEND_PID"
echo "• Frontend PID: $FRONTEND_PID"

echo
echo -e "${CYAN}📄 Log Files:${NC}"
echo "• Backend logs: backend.log"
echo "• Frontend logs: frontend.log"

echo
echo -e "${CYAN}🔧 API Endpoints:${NC}"
echo "• Health Check: http://localhost:$BACKEND_PORT/health"
echo "• Chat API: http://localhost:$BACKEND_PORT/chat"
echo "• WebSocket: ws://localhost:$BACKEND_PORT/ws/{session_id}"
echo "• Memory Stats: http://localhost:$BACKEND_PORT/memory/stats"

echo
echo -e "${YELLOW}📝 Usage Instructions:${NC}"
echo "1. Open http://localhost:$FRONTEND_PORT in your browser to access the application"
echo "2. The application includes file upload, chat, and memory features"
echo "3. All conversations are enhanced with LangGraph and memory capabilities"

echo
echo -e "${RED}⚠️  To stop all services, press Ctrl+C or close this terminal${NC}"

# Keep the script running and monitor services
echo
echo -e "${BLUE}=== Monitoring Services (Press Ctrl+C to stop) ===${NC}"

while true; do
    # Check if services are still running
    if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
        echo -e "${RED}❌ Backend process died unexpectedly${NC}"
        break
    fi
    
    if ! kill -0 "$FRONTEND_PID" 2>/dev/null; then
        echo -e "${RED}❌ Frontend process died unexpectedly${NC}"
        break
    fi
    
    sleep 10
done

echo -e "${YELLOW}Services monitoring ended${NC}"
