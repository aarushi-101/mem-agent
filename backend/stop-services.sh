#!/bin/bash

# Name Match Capability - Service Stop Script
# This script stops both the mock and original services

echo "=== Name Match Capability - Service Shutdown ==="
echo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to stop service by PID
stop_service() {
    local pid_file=$1
    local service_name=$2
    
    if [ -f "$pid_file" ]; then
        local pid=$(cat $pid_file)
        if kill -0 $pid 2>/dev/null; then
            echo "Stopping $service_name (PID: $pid)..."
            kill $pid
            
            # Wait for graceful shutdown
            sleep 5
            
            # Force kill if still running
            if kill -0 $pid 2>/dev/null; then
                echo "Force stopping $service_name..."
                kill -9 $pid
            fi
            
            echo -e "${GREEN}✓${NC} $service_name stopped"
        else
            echo -e "${YELLOW}!${NC} $service_name was not running"
        fi
        
        rm -f $pid_file
    else
        echo -e "${YELLOW}!${NC} No PID file found for $service_name"
    fi
}

# Stop services
echo "=== Stopping Services ==="

stop_service "original-service.pid" "Original Service"
stop_service "mock-service.pid" "Mock Service"

# Also kill any remaining Java processes on these ports
echo
echo "=== Cleaning up any remaining processes ==="

# Check for processes on port 8080
if lsof -Pi :8080 -sTCP:LISTEN -t >/dev/null; then
    echo "Found processes on port 8080, stopping..."
    lsof -ti:8080 | xargs kill -9 2>/dev/null
    echo -e "${GREEN}✓${NC} Port 8080 cleaned up"
fi

# Check for processes on port 8083
if lsof -Pi :8083 -sTCP:LISTEN -t >/dev/null; then
    echo "Found processes on port 8083, stopping..."
    lsof -ti:8083 | xargs kill -9 2>/dev/null
    echo -e "${GREEN}✓${NC} Port 8083 cleaned up"
fi

# Clean up log files
echo
echo "=== Cleaning up log files ==="
if [ -f "mock-service.log" ]; then
    echo "Archiving mock-service.log to mock-service-$(date +%Y%m%d-%H%M%S).log"
    mv mock-service.log "mock-service-$(date +%Y%m%d-%H%M%S).log"
fi

if [ -f "original-service.log" ]; then
    echo "Archiving original-service.log to original-service-$(date +%Y%m%d-%H%M%S).log"
    mv original-service.log "original-service-$(date +%Y%m%d-%H%M%S).log"
fi

echo
echo -e "${GREEN}✓${NC} All services stopped and cleaned up"
echo
echo "Services can be restarted using: ./start-services.sh"