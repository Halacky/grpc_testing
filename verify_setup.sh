#!/bin/bash

# Script for verifying project setup
# Usage: bash verify_setup.sh

set -e

echo "================================================"
echo "  gRPC ML Service Setup Verification"
echo "================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check function
check() {
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓${NC} $1"
    else
        echo -e "${RED}✗${NC} $1"
        exit 1
    fi
}

# 1. Check project structure
echo "1. Checking project structure..."
test -f "protos/model.proto" && check "protos/model.proto exists"
test -f "server/server.py" && check "server/server.py exists"
test -f "client/client.py" && check "client/client.py exists"
test -f "requirements.txt" && check "requirements.txt exists"
test -f "Dockerfile" && check "Dockerfile exists"
echo ""

# 2. Check Python
echo "2. Checking Python..."
python3 --version > /dev/null 2>&1 && check "Python 3 installed"
echo ""

# 3. Check dependencies
echo "3. Checking Python dependencies..."
python3 -c "import grpc" 2>/dev/null && check "grpcio installed" || echo -e "${YELLOW}⚠${NC} grpcio not installed (run: pip install -r requirements.txt)"
python3 -c "import grpc_tools" 2>/dev/null && check "grpcio-tools installed" || echo -e "${YELLOW}⚠${NC} grpcio-tools not installed"
python3 -c "import sklearn" 2>/dev/null && check "scikit-learn installed" || echo -e "${YELLOW}⚠${NC} scikit-learn not installed"
echo ""

# 4. Check generated proto files
echo "4. Checking generated proto files..."
if test -f "protos/model_pb2.py"; then
    check "model_pb2.py generated"
else
    echo -e "${YELLOW}⚠${NC} model_pb2.py not found (run: make proto)"
fi

if test -f "protos/model_pb2_grpc.py"; then
    check "model_pb2_grpc.py generated"
else
    echo -e "${YELLOW}⚠${NC} model_pb2_grpc.py not found (run: make proto)"
fi
echo ""

# 5. Check model
echo "5. Checking ML model..."
if test -f "models/model.pkl"; then
    check "model.pkl exists"
    file_size=$(stat -f%z "models/model.pkl" 2>/dev/null || stat -c%s "models/model.pkl" 2>/dev/null)
    if [ $file_size -gt 0 ]; then
        check "model.pkl not empty (size: $file_size bytes)"
    fi
else
    echo -e "${YELLOW}⚠${NC} model.pkl not found (run: python create_model.py)"
fi
echo ""

# 6. Check Docker
echo "6. Checking Docker..."
if command -v docker &> /dev/null; then
    check "Docker installed"
    docker --version
else
    echo -e "${YELLOW}⚠${NC} Docker not installed"
fi
echo ""

# 7. Check grpcurl (optional)
echo "7. Checking grpcurl (optional)..."
if command -v grpcurl &> /dev/null; then
    check "grpcurl installed"
else
    echo -e "${YELLOW}⚠${NC} grpcurl not installed (optional)"
fi
echo ""

# 8. Check ports
echo "8. Checking port 50051 availability..."
if lsof -Pi :50051 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo -e "${YELLOW}⚠${NC} Port 50051 is already in use"
    lsof -Pi :50051 -sTCP:LISTEN
else
    check "Port 50051 is available"
fi
echo ""

# Final report
echo "================================================"
echo "  Final Report"
echo "================================================"
echo ""
echo "Recommended next steps:"
echo ""
echo "1. If dependencies are not installed:"
echo "   pip install -r requirements.txt"
echo ""
echo "2. If proto files are not generated:"
echo "   make proto"
echo "   # or"
echo "   python -m grpc_tools.protoc -I./protos --python_out=./protos --grpc_python_out=./protos ./protos/model.proto"
echo ""
echo "3. If model is not created:"
echo "   python create_model.py"
echo ""
echo "4. Start server:"
echo "   python -m server.server"
echo "   # or"
echo "   make server"
echo ""
echo "5. Testing (in another terminal):"
echo "   python -m client.client"
echo "   # or"
echo "   make client"
echo ""
echo "6. Run in Docker:"
echo "   docker build -t grpc-ml-service ."
echo "   docker run -p 50051:50051 grpc-ml-service"
echo "   # or"
echo "   make docker-all"
echo ""
echo "================================================"