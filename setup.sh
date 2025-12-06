#!/bin/bash
# Quick project installation

set -e

echo "================================================"
echo "  Installing ml_grpc_service"
echo "================================================"
echo ""

# 1. Install dependencies
echo "📦 Step 1/4: Installing dependencies..."
pip install -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# 2. Generate proto files
echo "🔧 Step 2/4: Generating proto files..."

# Create __init__.py in protos before generation
touch protos/__init__.py

cd protos
python -m grpc_tools.protoc \
    --proto_path=. \
    --python_out=. \
    --grpc_python_out=. \
    model.proto 2>&1 | grep -v "UserWarning"
cd ..


echo "✅ Proto files generated"
echo ""

echo "Codegen fix import ..."
python fix_protos_imports.py
echo "✅ Codegen fixed"
echo ""

# 3. Create model
echo "🤖 Step 3/4: Creating ML model..."
python create_model.py
echo "✅ Model created"
echo ""

# 4. Create __init__.py files
echo "📝 Step 4/4: Creating __init__.py files..."
touch server/__init__.py
touch client/__init__.py
echo "✅ Files created"
echo ""

echo "================================================"
echo "  ✅ Installation complete!"
echo "================================================"
echo ""
echo "To start the server:"
echo "  python -m server.server"
echo ""
echo "For testing (in another terminal):"
echo "  python -m client.client"
echo ""