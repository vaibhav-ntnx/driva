#!/bin/bash
# Test Curl Commands for Recovery Points Read Operations
# Make sure the server is running: ./run_server.sh

echo "========================================================================"
echo "Recovery Points - Read Operations Test Commands"
echo "========================================================================"
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

BASE_URL="http://localhost:8000"

echo -e "${BLUE}1. Health Check${NC}"
echo "Command:"
echo "curl ${BASE_URL}/"
echo ""
curl -s ${BASE_URL}/ | python3 -m json.tool
echo ""
echo "------------------------------------------------------------------------"
echo ""

echo -e "${BLUE}2. Detailed Health Check${NC}"
echo "Command:"
echo "curl ${BASE_URL}/health"
echo ""
curl -s ${BASE_URL}/health | python3 -m json.tool
echo ""
echo "------------------------------------------------------------------------"
echo ""

echo -e "${BLUE}3. List All Snapshots (Natural Language)${NC}"
echo "Command:"
echo 'curl -X POST ${BASE_URL}/api/chat -H "Content-Type: application/json" -d '"'"'{"prompt": "List all snapshots"}'"'"''
echo ""
curl -X POST ${BASE_URL}/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "List all snapshots"}' | python3 -m json.tool
echo ""
echo "------------------------------------------------------------------------"
echo ""

echo -e "${BLUE}4. Show First 5 Recovery Points${NC}"
echo "Command:"
echo 'curl -X POST ${BASE_URL}/api/chat -H "Content-Type: application/json" -d '"'"'{"prompt": "Show me the first 5 recovery points"}'"'"''
echo ""
curl -X POST ${BASE_URL}/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Show me the first 5 recovery points"}' | python3 -m json.tool
echo ""
echo "------------------------------------------------------------------------"
echo ""

echo -e "${BLUE}5. List Recovery Points (Alternative Phrasing)${NC}"
echo "Command:"
echo 'curl -X POST ${BASE_URL}/api/chat -H "Content-Type: application/json" -d '"'"'{"prompt": "Get all backups"}'"'"''
echo ""
curl -X POST ${BASE_URL}/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Get all backups"}' | python3 -m json.tool
echo ""
echo "------------------------------------------------------------------------"
echo ""

echo -e "${BLUE}6. Show Top 10 Snapshots${NC}"
echo "Command:"
echo 'curl -X POST ${BASE_URL}/api/chat -H "Content-Type: application/json" -d '"'"'{"prompt": "Show me the top 10 snapshots"}'"'"''
echo ""
curl -X POST ${BASE_URL}/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Show me the top 10 snapshots"}' | python3 -m json.tool
echo ""
echo "------------------------------------------------------------------------"
echo ""

echo -e "${BLUE}7. Display Recovery Points${NC}"
echo "Command:"
echo 'curl -X POST ${BASE_URL}/api/chat -H "Content-Type: application/json" -d '"'"'{"prompt": "Display all recovery points"}'"'"''
echo ""
curl -X POST ${BASE_URL}/api/chat \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Display all recovery points"}' | python3 -m json.tool
echo ""
echo "------------------------------------------------------------------------"
echo ""

echo -e "${GREEN}Note: To get a specific recovery point, you need a valid ext_id from the list above.${NC}"
echo -e "${GREEN}Once you have an ext_id, use the commands in the next section.${NC}"
echo ""
echo "========================================================================"
echo "Test Complete!"
echo "========================================================================"

