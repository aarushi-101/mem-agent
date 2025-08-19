#!/bin/bash

# Quick script to check current configuration status

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== LangGraph Claude Code SDK - Configuration Status ===${NC}"
echo

# Check main .env file
if [ -f ".env" ]; then
    echo -e "${GREEN}✓${NC} Main .env file found"
    
    if grep -q "BACKEND_PORT" .env; then
        BACKEND_PORT=$(grep "BACKEND_PORT" .env | cut -d'=' -f2)
        echo -e "${GREEN}✓${NC} Backend port configured: ${YELLOW}$BACKEND_PORT${NC}"
    fi
    
    if grep -q "FRONTEND_PORT" .env; then
        FRONTEND_PORT=$(grep "FRONTEND_PORT" .env | cut -d'=' -f2)
        echo -e "${GREEN}✓${NC} Frontend port configured: ${YELLOW}$FRONTEND_PORT${NC}"
    fi
else
    echo -e "${RED}✗${NC} Main .env file not found"
fi

echo

# Check frontend configuration
if [ -f "frontend/.env.local" ]; then
    echo -e "${GREEN}✓${NC} Frontend .env.local file found"
    
    if grep -q "REACT_APP_API_URL" frontend/.env.local; then
        API_URL=$(grep "REACT_APP_API_URL" frontend/.env.local | cut -d'=' -f2)
        echo -e "${GREEN}✓${NC} API URL: ${YELLOW}$API_URL${NC}"
    fi
    
    if grep -q "REACT_APP_WS_URL" frontend/.env.local; then
        WS_URL=$(grep "REACT_APP_WS_URL" frontend/.env.local | cut -d'=' -f2)
        echo -e "${GREEN}✓${NC} WebSocket URL: ${YELLOW}$WS_URL${NC}"
    fi
    
    echo
    echo -e "${BLUE}Frontend configuration last updated:${NC}"
    if grep -q "Generated on:" frontend/.env.local; then
        grep "Generated on:" frontend/.env.local | sed 's/# //'
    else
        echo "Unknown"
    fi
else
    echo -e "${RED}✗${NC} Frontend .env.local file not found"
fi

echo

# Check if services are running
echo -e "${BLUE}=== Service Status ===${NC}"

# Check backend
if curl -s http://localhost:${BACKEND_PORT:-8001}/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Backend server is running (port ${BACKEND_PORT:-8001})"
else
    echo -e "${RED}✗${NC} Backend server is not running"
fi

# Check frontend
if curl -s http://localhost:${FRONTEND_PORT:-3000} > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Frontend server is running (port ${FRONTEND_PORT:-3000})"
else
    echo -e "${RED}✗${NC} Frontend server is not running"
fi

# Check proxy
if curl -s http://localhost:4000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC} Proxy server is running (port 4000)"
else
    echo -e "${RED}✗${NC} Proxy server is not running"
fi

echo

# Quick actions
echo -e "${BLUE}=== Quick Actions ===${NC}"
echo -e "${YELLOW}Start backend:${NC} cd backend && python memory_enhanced_main.py"
echo -e "${YELLOW}Start frontend:${NC} cd frontend && npm start"
echo -e "${YELLOW}Check this status:${NC} ./check-config.sh"
