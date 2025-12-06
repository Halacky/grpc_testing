.PHONY: help install proto model server client docker-build docker-run docker-stop clean test

# Variables
IMAGE_NAME = grpc-ml-service
CONTAINER_NAME = grpc-ml-container
PORT = 50051

help: ## Show help
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt

proto: ## Generate Python code from proto files
	python -m grpc_tools.protoc \
		-I./protos \
		--python_out=./protos \
		--grpc_python_out=./protos \
		./protos/model.proto
	@echo "Proto files successfully generated!"

model: ## Create and train ML model
	python create_model.py

server: proto ## Start gRPC server
	python -m server.server

client: ## Start client for testing
	python -m client.client

docker-build: ## Build Docker image
	docker build -t $(IMAGE_NAME) .

docker-run: ## Run Docker container
	docker run -d \
		--name $(CONTAINER_NAME) \
		-p $(PORT):$(PORT) \
		$(IMAGE_NAME)
	@echo "Container running on port $(PORT)"

docker-logs: ## Show container logs
	docker logs -f $(CONTAINER_NAME)

docker-stop: ## Stop and remove container
	docker stop $(CONTAINER_NAME) || true
	docker rm $(CONTAINER_NAME) || true

docker-shell: ## Enter container shell
	docker exec -it $(CONTAINER_NAME) /bin/bash

test-health: ## Test Health endpoint (requires grpcurl)
	grpcurl -plaintext localhost:$(PORT) mlservice.v1.PredictionService.Health

test-predict: ## Test Predict endpoint (requires grpcurl)
	grpcurl -plaintext \
		-d '{"features": [5.1, 3.5, 1.4, 0.2]}' \
		localhost:$(PORT) \
		mlservice.v1.PredictionService.Predict

clean: ## Clean temporary files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	rm -rf build/ dist/ *.egg-info
	@echo "Temporary files removed!"

clean-proto: ## Remove generated proto files
	rm -f protos/*_pb2.py protos/*_pb2_grpc.py
	rm -rf protos/__pycache__

rebuild: clean-proto proto ## Regenerate proto files

all: install proto model ## Full installation

docker-all: docker-stop docker-build docker-run ## Full Docker cycle (stop, build, run)

setup: ## Initial project setup
	@echo "=== Project Setup ==="
	@echo "1. Installing dependencies..."
	make install
	@echo "2. Generating proto files..."
	make proto
	@echo "3. Creating model..."
	make model
	@echo "=== Setup complete ==="
	@echo ""
	@echo "To start server: make server"
	@echo "To run tests: make client"