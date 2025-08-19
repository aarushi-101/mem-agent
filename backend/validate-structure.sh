#!/bin/bash

echo "=== Name Match Capability - Structure Validation ==="
echo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check if file exists
check_file() {
    if [ -f "$1" ]; then
        echo -e "${GREEN}✓${NC} $1"
        return 0
    else
        echo -e "${RED}✗${NC} $1 (missing)"
        return 1
    fi
}

# Function to check if directory exists
check_dir() {
    if [ -d "$1" ]; then
        echo -e "${GREEN}✓${NC} $1/"
        return 0
    else
        echo -e "${RED}✗${NC} $1/ (missing)"
        return 1
    fi
}

echo "Checking project structure..."
echo

# Check main directories
echo "=== Main Project Structure ==="
check_dir "original-code"
check_dir "mock-code"
echo

# Check Original Service
echo "=== Original Service Structure ==="
check_file "original-code/pom.xml"
check_file "original-code/src/main/resources/application.yml"
check_file "original-code/src/main/resources/db/migration/V1__Create_name_match_tables.sql"
check_dir "original-code/src/main/java/com/nameMatch/original"
check_dir "original-code/src/test/java/com/nameMatch/original"
check_file "original-code/swagger/name-match-original-openapi.yaml"
echo

# Check Original Service Java Classes
echo "=== Original Service Java Classes ==="
check_file "original-code/src/main/java/com/nameMatch/original/NameMatchOriginalApplication.java"
check_file "original-code/src/main/java/com/nameMatch/original/controller/NameMatchController.java"
check_file "original-code/src/main/java/com/nameMatch/original/controller/HealthController.java"
check_file "original-code/src/main/java/com/nameMatch/original/service/NameMatchService.java"
check_file "original-code/src/main/java/com/nameMatch/original/service/ExternalNameMatchService.java"
check_file "original-code/src/main/java/com/nameMatch/original/entity/ClientConfiguration.java"
check_file "original-code/src/main/java/com/nameMatch/original/entity/NameMatchRequest.java"
check_file "original-code/src/main/java/com/nameMatch/original/repository/ClientConfigurationRepository.java"
check_file "original-code/src/main/java/com/nameMatch/original/repository/NameMatchRequestRepository.java"
echo

# Check Mock Service
echo "=== Mock Service Structure ==="
check_file "mock-code/pom.xml"
check_file "mock-code/src/main/resources/application.yml"
check_dir "mock-code/src/main/java/com/nameMatch/mock"
check_dir "mock-code/src/test/java/com/nameMatch/mock"
check_file "mock-code/swagger/name-match-mock-openapi.yaml"
echo

# Check Mock Service Java Classes
echo "=== Mock Service Java Classes ==="
check_file "mock-code/src/main/java/com/nameMatch/mock/NameMatchMockApplication.java"
check_file "mock-code/src/main/java/com/nameMatch/mock/controller/NameMatchMockController.java"
check_file "mock-code/src/main/java/com/nameMatch/mock/controller/HealthController.java"
check_file "mock-code/src/main/java/com/nameMatch/mock/service/NameMatchMockService.java"
echo

# Check Test Files
echo "=== Test Files ==="
check_file "original-code/src/test/java/com/nameMatch/original/service/NameMatchServiceTest.java"
check_file "original-code/src/test/java/com/nameMatch/original/controller/NameMatchControllerTest.java"
check_file "original-code/src/test/resources/application-test.yml"
check_file "mock-code/src/test/java/com/nameMatch/mock/service/NameMatchMockServiceTest.java"
check_file "mock-code/src/test/java/com/nameMatch/mock/controller/NameMatchMockControllerTest.java"
echo

# Check Documentation
echo "=== Documentation ==="
check_file "README.md"
echo

# Summary
echo "=== Validation Summary ==="
echo -e "${YELLOW}Project structure validation complete!${NC}"
echo
echo "Next steps:"
echo "1. Install Java 21 and Maven 3.8+"
echo "2. Set up PostgreSQL database"
echo "3. Configure environment variables"
echo "4. Run 'mvn clean install' in both service directories"
echo "5. Start services using 'mvn spring-boot:run'"
echo
echo "For detailed setup instructions, see README.md"