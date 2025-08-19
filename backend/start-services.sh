#!/bin/bash

# Name Match Capability - Service Startup Script
# This script starts both the mock and original services in the correct order

echo "=== Name Match Capability - Service Startup ==="
echo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check if a port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null; then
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
    
    echo "Waiting for $service_name to be ready..."
    
    while [ $attempt -le $max_attempts ]; do
        if curl -s $url > /dev/null 2>&1; then
            echo -e "${GREEN}✓${NC} $service_name is ready!"
            return 0
        fi
        
        echo "Attempt $attempt/$max_attempts - waiting for $service_name..."
        sleep 5
        attempt=$((attempt + 1))
    done
    
    echo -e "${RED}✗${NC} $service_name failed to start within expected time"
    return 1
}

# Check prerequisites
echo "=== Checking Prerequisites ==="

# Check Java
if command -v java > /dev/null 2>&1; then
    java_version=$(java -version 2>&1 | head -1 | cut -d'"' -f2)
    echo -e "${GREEN}✓${NC} Java found: $java_version"
else
    echo -e "${RED}✗${NC} Java not found. Please install Java 21"
    exit 1
fi

# Check Maven
if command -v mvn > /dev/null 2>&1; then
    mvn_version=$(mvn -version | head -1 | cut -d' ' -f3)
    echo -e "${GREEN}✓${NC} Maven found: $mvn_version"
else
    echo -e "${RED}✗${NC} Maven not found. Please install Maven 3.8+"
    exit 1
fi

echo

# Check ports
echo "=== Checking Port Availability ==="

if check_port 8083; then
    echo -e "${YELLOW}!${NC} Port 8083 is already in use (Mock Service port)"
    echo "Please stop the service using this port or change the configuration"
    exit 1
else
    echo -e "${GREEN}✓${NC} Port 8083 is available for Mock Service"
fi

if check_port 8080; then
    echo -e "${YELLOW}!${NC} Port 8080 is already in use (Original Service port)"
    echo "Please stop the service using this port or change the configuration"
    exit 1
else
    echo -e "${GREEN}✓${NC} Port 8080 is available for Original Service"
fi

echo

# Build services
echo "=== Building Services ==="

echo -e "${BLUE}Building Mock Service...${NC}"
cd mock-code
if mvn clean install -q; then
    echo -e "${GREEN}✓${NC} Mock Service build successful"
else
    echo -e "${RED}✗${NC} Mock Service build failed"
    exit 1
fi
cd ..

echo -e "${BLUE}Building Original Service...${NC}"
cd original-code
if mvn clean install -q; then
    echo -e "${GREEN}✓${NC} Original Service build successful"
else
    echo -e "${RED}✗${NC} Original Service build failed"
    exit 1
fi
cd ..

echo

# Start services
echo "=== Starting Services ==="

echo -e "${BLUE}Starting Mock Service (Port 8083)...${NC}"
cd mock-code
nohup mvn spring-boot:run > ../mock-service.log 2>&1 &
MOCK_PID=$!
cd ..
echo "Mock Service PID: $MOCK_PID"

# Wait for mock service to be ready
if wait_for_service "http://localhost:8083/api/name-match/internal/v1/name-match/mock/health" "Mock Service"; then
    echo
    echo -e "${BLUE}Starting Original Service (Port 8080)...${NC}"
    cd original-code
    nohup mvn spring-boot:run > ../original-service.log 2>&1 &
    ORIGINAL_PID=$!
    cd ..
    echo "Original Service PID: $ORIGINAL_PID"
    
    # Wait for original service to be ready
    if wait_for_service "http://localhost:8080/api/name-match/v1/name-match/original/health" "Original Service"; then
        echo
        echo "=== Services Started Successfully ==="
        echo -e "${GREEN}✓${NC} Mock Service running on http://localhost:8083"
        echo -e "${GREEN}✓${NC} Original Service running on http://localhost:8080"
        echo
        echo "=== API Documentation ==="
        echo "• Mock Service Swagger UI: http://localhost:8083/swagger-ui.html"
        echo "• Original Service Swagger UI: http://localhost:8080/swagger-ui.html"
        echo
        echo "=== Process IDs ==="
        echo "• Mock Service PID: $MOCK_PID"
        echo "• Original Service PID: $ORIGINAL_PID"
        echo
        echo "=== Log Files ==="
        echo "• Mock Service logs: mock-service.log"
        echo "• Original Service logs: original-service.log"
        echo
        echo "=== Sample API Test ==="
        echo "curl -X POST http://localhost:8080/api/name-match/v1/name-match/check \\"
        echo "  -H \"Content-Type: application/json\" \\"
        echo "  -d '{\"sourceName\":\"John Doe\",\"targetName\":\"John Doe\",\"clientId\":\"test\"}'"
        echo
        echo -e "${YELLOW}To stop services, run: ./stop-services.sh${NC}"
        
        # Save PIDs for stopping later
        echo "$MOCK_PID" > mock-service.pid
        echo "$ORIGINAL_PID" > original-service.pid
        
    else
        echo -e "${RED}✗${NC} Failed to start Original Service"
        kill $MOCK_PID 2>/dev/null
        exit 1
    fi
else
    echo -e "${RED}✗${NC} Failed to start Mock Service"
    kill $MOCK_PID 2>/dev/null
    exit 1
fi